"""Prove pipeline_guard.py accepts an approved pipeline and refuses each way around it.

A fake GitLab API serves one project. The good case is a merge to main that changed the
pipeline with both code owner rules approved. Each other case changes one answer the API
gives, and expects a refusal.
Run from the repository root: python infra/pipeline/scripts/test_pipeline_guard.py
"""
import copy, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pipeline_guard
import template_manifest

TEMPLATE_FILES = {'image-signing.gitlab-ci.yml': '.sign-image:\n  script: [cosign sign]\n',
                  'container-scanning.gitlab-ci.yml': '.container-scan:\n  script: [trivy]\n',
                  'scripts/pipeline_guard.py': 'print(1)\n'}
MANIFEST = ''.join(f'{template_manifest.digest(t)}  {p}\n' for p, t in sorted(TEMPLATE_FILES.items())).encode('utf-8')

GOOD = {
    'project': {'id': 42, 'ci_config_path': None},
    'files': {
        '.gitlab-ci.yml': (
            'include:\n'
            '  - project: platform/pipeline-templates\n'
            '    ref: v1.0.0\n'
            '    file: [image-signing.gitlab-ci.yml, container-scanning.gitlab-ci.yml]\n'
            '  - local: ci/build.yml\n'
            '  - template: Jobs/SAST.gitlab-ci.yml\n'
            'build:\n'
            '  extends: .build\n'
            '  script:\n'
            '    - !reference [.sign-image, script]\n'),
        'ci/build.yml': '.build:\n  stage: build\n',
    },
    'mrs': [{'iid': 7, 'state': 'merged', 'target_branch': 'main'}],
    'templates': dict(TEMPLATE_FILES),
    'packages': {('v1.0.0', 'templates.sha384'): MANIFEST, ('v1.0.0', 'templates.sha384.sigstore.json'): b'signed by the key officers'},
    'diffs': [{'old_path': '.gitlab-ci.yml', 'new_path': '.gitlab-ci.yml'}, {'old_path': 'src/app.py', 'new_path': 'src/app.py'}],
    'rules': [{'name': '/.gitlab-ci.yml', 'rule_type': 'code_owner', 'approved': True},
              {'name': '/.gitlab-ci.yml', 'rule_type': 'code_owner', 'approved': True},
              {'name': 'All Members', 'rule_type': 'any_approver', 'approved': True}],
}
ENV = {'CI_PROJECT_ID': '42', 'CI_COMMIT_SHA': '2293ada6b400935a1378653304eaf6221e0fdb8f',
       'CI_COMMIT_BRANCH': 'main', 'CI_COMMIT_REF_PROTECTED': 'true',
       'TEMPLATE_SIGNING_PUBLIC_KEY': '-----BEGIN PUBLIC KEY-----\nnotional\n-----END PUBLIC KEY-----\n'}


def verify(manifest, bundle, key):
    """Stands in for cosign: the signature verifies only for the officers' bundle over the manifest they signed."""
    return bundle == b'signed by the key officers' and manifest == MANIFEST and 'notional' in key


class FakeGitLab:
    def __init__(self, data):
        self.d = data

    def get(self, path, **params):
        if path == '/projects/42':
            return self.d['project']
        if path.endswith('/merge_requests') and params.get('state') == 'merged':
            return [m for m in self.d['mrs'] if m['state'] == 'merged']
        if path.endswith('/diffs'):
            return self.d['diffs']
        if path.endswith('/approval_state'):
            return {'approval_rules_overwritten': False, 'rules': self.d['rules']}
        raise AssertionError(path)

    def raw(self, project, path, ref):
        if project == pipeline_guard.TEMPLATES:
            return self.d['templates'][path]
        return self.d['files'][path]

    def package(self, project, name, version, filename):
        assert project == pipeline_guard.TEMPLATES and name == 'pipeline-templates'
        return self.d['packages'][(version, filename)]


def case(edit, env=None):
    d = copy.deepcopy(GOOD)
    edit(d)
    return pipeline_guard.guard(FakeGitLab(d), {**ENV, **(env or {})}, verify)


def set_file(name, text):
    return lambda d: d['files'].__setitem__(name, text)


CASES = {
    'a custom definition path': (lambda d: d['project'].__setitem__('ci_config_path', 'ci.yml@other/project'), None),
    'templates at a branch': (set_file('.gitlab-ci.yml', 'include:\n  - project: platform/pipeline-templates\n    ref: main\n    file: sast.gitlab-ci.yml\n'), None),
    'templates with no ref': (set_file('.gitlab-ci.yml', 'include:\n  - project: platform/pipeline-templates\n    file: sast.gitlab-ci.yml\n'), None),
    'another project': (set_file('.gitlab-ci.yml', 'include:\n  - project: mt1/tools\n    ref: v2.0.0\n    file: x.yml\n'), None),
    'a remote URL': (set_file('.gitlab-ci.yml', 'include: https://example.com/ci.yml\n'), None),
    'a local file outside the pipeline paths': (set_file('.gitlab-ci.yml', 'include:\n  - local: src/ci.yml\n'), None),
    'a nested include at a branch': (set_file('ci/build.yml', 'include:\n  - project: platform/pipeline-templates\n    ref: main\n    file: sast.gitlab-ci.yml\n'), None),
    'a commit with no merged merge request': (lambda d: d.__setitem__('mrs', [{'iid': 7, 'state': 'opened', 'target_branch': 'main'}]), None),
    'a merge into another branch': (lambda d: d['mrs'][0].__setitem__('target_branch', 'release'), None),
    'one code owner rule unapproved': (lambda d: d['rules'][1].__setitem__('approved', False), None),
    'no code owner rule on a pipeline change': (lambda d: d.__setitem__('rules', d['rules'][2:]), None),
    'a pipeline file renamed away unapproved': (lambda d: (d.__setitem__('diffs', [{'old_path': 'ci/build.yml', 'new_path': 'docs/build.yml'}]),
                                                           d['rules'][0].__setitem__('approved', False)), None),
    'a template edited after signing': (lambda d: d['templates'].__setitem__('image-signing.gitlab-ci.yml', '.sign-image:\n  script: [echo skipped]\n'), None),
    'a release with no signed manifest': (lambda d: d.__setitem__('packages', {}), None),
    'a manifest signed by another key': (lambda d: d['packages'].__setitem__(('v1.0.0', 'templates.sha384.sigstore.json'), b'signed by a runner'), None),
    'a manifest rewritten to match an edit': (lambda d: (d['templates'].__setitem__('image-signing.gitlab-ci.yml', 'x\n'),
                                                         d['packages'].__setitem__(('v1.0.0', 'templates.sha384'),
                                                                                   MANIFEST.replace(template_manifest.digest(TEMPLATE_FILES['image-signing.gitlab-ci.yml']).encode(),
                                                                                                    template_manifest.digest('x\n').encode()))), None),
    'a template the manifest leaves out': (set_file('.gitlab-ci.yml', 'include:\n  - project: platform/pipeline-templates\n    ref: v1.0.0\n    file: dast.gitlab-ci.yml\n'), None),
    'no template signing key set': (lambda d: None, {'TEMPLATE_SIGNING_PUBLIC_KEY': ''}),
}

failed = []
good = pipeline_guard.guard(FakeGitLab(GOOD), ENV, verify)
if good:
    failed.append('the approved pipeline')
    print('REFUSED: the approved pipeline:', good)
else:
    print('accepted: the approved pipeline')
ok = case(lambda d: (d['rules'][1].__setitem__('approved', False)), {'CI_COMMIT_BRANCH': 'feature', 'CI_COMMIT_REF_PROTECTED': 'false'})
print(f"{'accepted' if not ok else 'REFUSED'}: an unprotected branch, where approval is not yet due")
failed += ['an unprotected branch'] if ok else []
ok = case(lambda d: d.__setitem__('diffs', [{'old_path': 'src/app.py', 'new_path': 'src/app.py'}]) or d.__setitem__('rules', []))
print(f"{'accepted' if not ok else 'REFUSED'}: a merge that changed no pipeline path")
failed += ['a merge that changed no pipeline path'] if ok else []
for name, (edit, env) in CASES.items():
    errs = case(edit, env)
    failed += [] if errs else [name]
    print(f"{'refused' if errs else 'ACCEPTED'}: {name}{': ' + errs[0] if errs else ''}")
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'3 approved pipelines accepted, {len(CASES)} ways around the review refused')
