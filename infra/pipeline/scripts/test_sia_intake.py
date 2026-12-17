"""Prove the Security Impact Analysis intake classifies changes, and its check rejects broken settings.

Part one classifies sample changes, and runs the intake against a fake GitLab API.
Part two writes edited copies of the classification and the template, and expects
check_sia.py to fail on each.
Run from the repository root: python infra/pipeline/scripts/test_sia_intake.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sia_intake as S

spec = S.load()
failed = []

# Part one: classification. Each case is (changed, added, elements, standing, triggers).
CASES = {
    'an application code change': (['services/portal/src/app.py'], [], [], 'application-release', []),
    'a dependency manifest': (['services/portal/package-lock.json'], [], ['controls'], None, []),
    'a pipeline definition': (['.gitlab-ci.yml'], [], ['controls'], None, []),
    'an agent instruction file': (['services/portal/AGENTS.md'], [], ['controls'], None, []),
    'the hub': (['infra/landing-zone/hub/main.tf'], [], ['boundary', 'controls'], None, []),
    'a new spoke': (['infra/landing-zone/spokes/mt3-prod.tfvars'], ['infra/landing-zone/spokes/mt3-prod.tfvars'],
                    ['boundary', 'controls'], None, ['new-spoke']),
    'an existing spoke edited': (['infra/landing-zone/spokes/mt1-prod.tfvars'], [], ['boundary', 'controls'], None, []),
    'a circuit': (['infra/network/hybrid-connectivity.yaml'], [], ['controls', 'interconnections'], None, ['new-interconnection']),
    'the CCSD': (['docs/02-ccsd.md'], [], ['categorization', 'information_types', 'privacy'], None, ['information-types']),
    'the retention schedule': (['tools/dmp/dmp.yaml'], [], ['privacy'], None, []),
    'an identity policy': (['infra/identity/authentication.yaml'], [], ['controls', 'privacy'], None, []),
}
for name, (changed, added, elements, standing, triggers) in CASES.items():
    r = S.classify(spec, changed, added)
    ok = (r['elements'], r['standing'], r['potentially_significant'], r['needs_record']) == \
         (elements, standing, triggers, standing is None)
    failed += [] if ok else [name]
    print(f"{'classified' if ok else 'MISCLASSIFIED'}: {name}")
r = S.classify(spec, ['infra/network/rulebase.yaml'])
if 'Check the rule base and segments' not in r['verify']:
    failed.append('verification of a rule base change')


class FakeGitLab:
    def __init__(self, paths, description, new=()):
        self.paths, self.description, self.new = paths, description, set(new)

    def get(self, path, **params):
        if path.endswith('/diffs'):
            return [{'old_path': p, 'new_path': p, 'new_file': p in self.new} for p in self.paths]
        return {'description': self.description}


ENV = {'CI_PROJECT_ID': '42', 'CI_MERGE_REQUEST_IID': '7'}
INTAKE = {
    'a standard release with no record': (['services/portal/src/app.py'], '', True),
    'a hub change citing its record': (['infra/landing-zone/hub/main.tf'], 'Adds a route.\n\nSIA: SIA-2027-0002', True),
    'a hub change with no record': (['infra/landing-zone/hub/main.tf'], 'Adds a route.', False),
    'a record ID malformed': (['infra/landing-zone/hub/main.tf'], 'SIA-27-2', False),
}
for name, (paths, desc, accept) in INTAKE.items():
    result, errors = S.intake(FakeGitLab(paths, desc), ENV, spec)
    ok = (not errors) == accept
    failed += [] if ok else [name]
    print(f"{('accepted' if not errors else 'refused') if ok else 'WRONG'}: {name}")

# Part two: broken settings.
CLS = open(os.path.join(HERE, 'sia_classification.yaml'), encoding='utf-8').read()
TPL = open(os.path.join(os.path.dirname(HERE), 'templates', 'sia-intake.gitlab-ci.yml'), encoding='utf-8').read()
BROKEN = {
    'a CODEOWNERS path left out': ('cls', '    - /infra/xray/\n    - /infra/splunk/\n', '    - /infra/splunk/\n'),
    'a path no code owner holds': ('cls', '    - pom.xml\n', '    - pom.xml\n    - Makefile\n'),
    'a moved directory': ('cls', '    - /infra/landing-zone/edge/\n', '    - /infra/landing-zone/dmz-edge/\n'),
    'an area with no verification': ('cls', '  /infra/xray/: [Check the dependency review criteria, Test the Xray dependency review policies]\n', ''),
    'a check the workflow does not run': ('cls', 'Check the circuits and routing,', 'Check the circuits,'),
    'the maintenance process left out': ('cls', '  - id: maintenance\n', '  - id: upkeep\n'),
    'a second class the job decides alone': ('cls', '    source: retraining\n', '    source: application-release\n'),
    'a trigger on no element': ('cls', 'signal: { element: information_types }', 'signal: { element: info_types }'),
    'a record ID pattern the records miss': ('cls', "record_id: 'SIA-\\d{4}-\\d{4}'", "record_id: 'SIA-\\d{6}'"),
    'the template at another release': ('tpl', 'SIA_REF: v1.0.0', 'SIA_REF: v0.9.0'),
    'the template in an unapproved image': ('tpl', 'sia-intake:\n  stage: .pre\n  image: artifactory.kestrel.mil/platform/build-base:2028.01.1', 'sia-intake:\n  stage: .pre\n  image: artifactory.kestrel.mil/platform/build-base:2027.11.5'),
    'the template off merge requests': ('tpl', 'sia-intake:\n  stage: .pre\n  image: artifactory.kestrel.mil/platform/build-base:2028.01.1\n  rules:\n    - if: $CI_PIPELINE_SOURCE == "merge_request_event"', 'sia-intake:\n  stage: .pre\n  image: artifactory.kestrel.mil/platform/build-base:2028.01.1\n  rules:\n    - if: $CI_COMMIT_BRANCH'),
    'the classification lost on failure': ('tpl', '    when: always\n    paths:\n      - sia-intake.json', '    when: on_success\n    paths:\n      - sia-intake.json'),
}
for name, (which, old, new) in BROKEN.items():
    texts = {'cls': CLS, 'tpl': TPL}
    assert texts[which].count(old) == 1, f'{name}: the case no longer matches its file'
    texts[which] = texts[which].replace(old, new)
    paths = []
    for text in texts.values():
        with tempfile.NamedTemporaryFile('w', delete=False, encoding='utf-8', dir=HERE, suffix='.tmp') as f:
            f.write(text)
        paths.append(f.name)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_sia.py'), *paths], capture_output=True, text=True)
    for x in paths:
        os.unlink(x)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")

if failed:
    sys.exit(f'{len(failed)} cases failed: {", ".join(failed)}')
print(f'{len(CASES)} changes classified, {len(INTAKE)} merge requests decided, and {len(BROKEN)} broken settings rejected')
