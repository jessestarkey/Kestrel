"""Prove the SBOM enrichment, the VEX writer, and the VEX check do what ASP Section 3 says.

The first part feeds sbom_enrichment.py and vex.py a small SBOM, Dependency-Track's
answers for it, and three determinations, and checks the records they write. The second
writes broken copies of the register and the SBOM template into a copy of the repository
and expects check.py to refuse each.
Run from the repository root: python infra/pipeline/vex/test_check.py
"""
import datetime as dt, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import sbom_enrichment, vex

D1 = 'sha256:' + 'a' * 64
D2 = 'sha256:' + 'b' * 64
IMAGE = 'artifactory.kestrel.mil/mt1/planner'
LIC = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'policy', 'dependencies', 'criteria.yaml'), encoding='utf-8'))['licenses']
SBOM = {'components': [{'name': 'requests', 'version': '2.32.3', 'purl': 'pkg:pypi/requests@2.32.3'},
                       {'name': 'jinja2', 'version': '3.1.4', 'purl': 'pkg:pypi/jinja2@3.1.4'},
                       {'name': 'libfoo', 'version': '1.0', 'purl': 'pkg:generic/libfoo@1.0'},
                       {'name': 'no-purl'}]}
COMPONENTS = [{'purl': 'pkg:pypi/requests@2.32.3', 'resolvedLicense': {'licenseId': 'Apache-2.0'}},
              {'purl': 'pkg:pypi/jinja2@3.1.4', 'license': 'GPL-3.0-only'},
              {'purl': 'pkg:generic/libfoo@1.0'}]
FINDINGS = [{'component': {'purl': 'pkg:pypi/jinja2@3.1.4'}, 'vulnerability': {'vulnId': 'CVE-2028-1111', 'source': 'NVD', 'severity': 'HIGH'},
             'analysis': {'state': 'NOT_AFFECTED', 'isSuppressed': True}},
            {'component': {'purl': 'pkg:pypi/jinja2@3.1.4'}, 'vulnerability': {'vulnId': 'GHSA-abcd-efgh-ijkl', 'source': 'GITHUB', 'severity': 'MEDIUM'},
             'analysis': {}},
            {'component': {'purl': 'pkg:pypi/requests@2.32.3'}, 'vulnerability': {'vulnId': 'CVE-2028-2222', 'source': 'OSV', 'severity': 'LOW'}}]
STATEMENTS = [
    {'id': 'VEX-0001', 'image': IMAGE, 'digest': D1, 'vulnerability': 'CVE-2028-1111', 'component': 'pkg:pypi/jinja2@3.1.4',
     'state': 'not_affected', 'justification': 'code_not_reachable', 'detail': 'The planner never renders a template from user input, so the sandbox escape cannot be reached.',
     'decided_by': 'Security Team', 'decided': dt.date(2028, 6, 1)},
    {'id': 'VEX-0002', 'image': IMAGE, 'digest': D1, 'vulnerability': 'CVE-2028-2222', 'component': 'pkg:pypi/requests@2.32.3',
     'state': 'exploitable', 'response': 'update', 'ticket': 'VULN-41', 'detail': 'The planner follows redirects to the weather service, so the header leak applies.',
     'decided_by': 'PMO ISSE', 'decided': dt.date(2028, 6, 1)},
    {'id': 'VEX-0003', 'image': IMAGE, 'digest': D2, 'vulnerability': 'GHSA-abcd-efgh-ijkl', 'component': 'pkg:pypi/jinja2@3.1.4',
     'state': 'false_positive', 'detail': 'The advisory names a fork of the package that shares its name but not its code.',
     'decided_by': 'Security Team', 'decided': dt.date(2028, 6, 1)},
]
checks = []

rec = sbom_enrichment.enrich(SBOM, COMPONENTS, FINDINGS, LIC, f'{IMAGE}@{D1}')
by = {c['purl']: c for c in rec['components']}
checks += [
    ('an accepted license is marked accepted', by['pkg:pypi/requests@2.32.3']['license_decision'] == 'accepted'),
    ('a GPL license goes to counsel', by['pkg:pypi/jinja2@3.1.4']['license_decision'] == 'counsel_review'),
    ('a component with no license is unknown', by['pkg:generic/libfoo@1.0']['license_decision'] == 'unknown'),
    ('every finding lands on its component', len(by['pkg:pypi/jinja2@3.1.4']['vulnerabilities']) == 2 and rec['summary']['vulnerabilities'] == 3),
    ('a finding with no analysis reads NOT_SET', by['pkg:pypi/requests@2.32.3']['vulnerabilities'][0]['analysis'] == 'NOT_SET'),
    ('the record is keyed to the digest', rec['digest'] == D1),
    ('nothing is uncorrelated', rec['not_correlated'] == []),
]
rec2 = sbom_enrichment.enrich(SBOM, COMPONENTS[:2], FINDINGS, LIC, f'{IMAGE}@{D1}')
checks.append(('a component Dependency-Track never saw is reported', rec2['not_correlated'] == ['pkg:generic/libfoo@1.0']))

doc = vex.build(rec, STATEMENTS, '2028-07-11T00:00:00Z')
v = {x['id']: x['analysis'] for x in doc['vulnerabilities']}
checks += [
    ('the document is CycloneDX 1.6 for the image digest', doc['specVersion'] == '1.6' and doc['metadata']['component']['bom-ref'] == D1),
    ('not_affected carries its justification', v['CVE-2028-1111']['state'] == 'not_affected' and v['CVE-2028-1111']['justification'] == 'code_not_reachable'),
    ('exploitable carries its response', v['CVE-2028-2222']['state'] == 'exploitable' and v['CVE-2028-2222']['response'] == ['update']),
    ('a statement for another digest is not applied', v['GHSA-abcd-efgh-ijkl']['state'] == 'in_triage'),
    ('every matched vulnerability is listed', len(doc['vulnerabilities']) == 3),
]

# The check, against broken copies.
FILES = ['infra/pipeline/vex/check.py', 'infra/pipeline/vex/statements.yaml', 'infra/pipeline/templates/sbom.gitlab-ci.yml',
         'infra/kubernetes/dependency-track/settings.yaml', 'tools/github/wiki/Application-Security-Plan.md', 'tools/clock.json']
REG = 'infra/pipeline/vex/statements.yaml'
GOOD = yaml.safe_dump({'statements': STATEMENTS}, sort_keys=False, width=1000)


def run(edits):
    with tempfile.TemporaryDirectory() as d:
        for f in FILES:
            os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, f), os.path.join(d, f))
        texts = {REG: GOOD}
        for f, old, new in edits:
            t = texts.get(f) or open(os.path.join(d, f), encoding='utf-8').read()
            assert t.count(old) >= 1, f'the case no longer matches {f}: {old!r}'
            texts[f] = t.replace(old, new, 1)
        for f, t in texts.items():
            open(os.path.join(d, f), 'w', encoding='utf-8').write(t)
        return subprocess.run([sys.executable, os.path.join(d, FILES[0]), d], capture_output=True, text=True)


good = run([])
checks.append(('the check accepts three sound statements', good.returncode == 0))
if good.returncode:
    print(good.stdout)
CASES = {
    'not_affected with no justification': [(REG, 'justification: code_not_reachable', 'justification: it is fine')],
    'exploitable with no ticket': [(REG, 'ticket: VULN-41', 'ticket: later')],
    'a state CycloneDX does not have': [(REG, 'state: false_positive', 'state: ignored')],
    'a determination by the developer': [(REG, 'decided_by: PMO ISSE', 'decided_by: Mission Team 1')],
    'a statement keyed to a tag': [(REG, f'digest: {D2}', 'digest: latest')],
    'a decision dated after the clock': [(REG, 'decided: 2028-06-01', 'decided: 2099-01-01')],
    'a repeated ID': [(REG, 'id: VEX-0002', 'id: VEX-0001')],
    'two decisions on one finding': [(REG, f'digest: {D2}\n  vulnerability: GHSA-abcd-efgh-ijkl', f'digest: {D1}\n  vulnerability: CVE-2028-1111')],
    'no reasoning given': [(REG, 'The advisory names a fork of the package that shares its name but not its code.', 'n/a')],
    'carried from a statement for the same digest': [(REG, 'id: VEX-0002\n', 'id: VEX-0002\n  carried_from: VEX-0001\n')],
    'the VEX document never attested': [('infra/pipeline/templates/sbom.gitlab-ci.yml', '--type https://cyclonedx.org/vex', '--type custom')],
    'the VEX document never uploaded': [('infra/pipeline/templates/sbom.gitlab-ci.yml', '/api/v1/vex"', '/api/v1/bom"')],
    'candidates enriched as the release account': [('infra/pipeline/templates/sbom.gitlab-ci.yml', 'service_account=candidate-enrichment', 'service_account=release-pipeline')],
    'the ASP not naming the register': [('tools/github/wiki/Application-Security-Plan.md', 'infra/pipeline/vex/statements.yaml', 'the register')],
}
for name, edits in CASES.items():
    r = run(edits)
    checks.append((f'refuses {name}', r.returncode != 0))

failed = [n for n, ok in checks if not ok]
for n, ok in checks:
    print(f"{'ok' if ok else 'FAILED'}: {n}")
if failed:
    sys.exit(f'{len(failed)} checks failed')
print(f'{len(checks)} checks of the enrichment, the VEX writer, and the VEX check hold')
