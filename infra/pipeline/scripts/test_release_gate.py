"""Prove the release gate blocks, refers, and passes what ASP Section 5 says it must.

Each case writes GitLab-format reports and release evidence into a temporary folder, with
a copy of the policy files and the risk acceptance register, and runs the gate on it.
The dates are fixed, so no case depends on today's date.
Run from the repository root: python infra/pipeline/scripts/test_release_gate.py
"""
import copy, json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
GATE = os.path.join(HERE, 'release_gate.py')
DIGEST = 'sha256:' + 'b' * 64
IMAGE = 'artifactory.kestrel.mil/mt1/portal@' + DIGEST
TODAY = '2028-04-01'
PROJECT, RELEASE = 'mt1/portal', 'v1.0.0'
COPY = ['infra/policy/release-risk/model.yaml', 'infra/policy/vulnerability-exceptions.yaml',
        'tools/risk/acceptances.py', 'tools/risk/acceptances.yaml']
ACCEPTANCE = {'id': 'ACC-2028-900', 'status': 'granted', 'granted_by': 'PMO ISSE', 'ccsd_rows': [10],
              'source': {'kind': 'Vulnerability', 'ref': f'{PROJECT}@{RELEASE}'},
              'decided': '2028-03-30', 'expires': '2029-03-29', 'extensions': []}


def report(scan_type, findings, analyzer='semgrep'):
    return {'version': '15.2.5', 'scan': {'type': scan_type, 'analyzer': {'id': analyzer}},
            'vulnerabilities': [{'id': f'u{i}', 'name': n, 'severity': s, 'identifiers': [{'type': t, 'value': n}],
                                 'location': {'file': f'src/f{i}.py', 'image': IMAGE.split('@')[0] if scan_type == 'container_scanning' else None}}
                                for i, (s, n, t) in enumerate(findings)]}


def mediums(n, scan='sast'):
    return report(scan, [('Medium', f'CWE-{100 + i}', 'cwe') for i in range(n)])


def run(reports, exposure='Internal users', evidence=None, dismissed=None, overrides=(), acceptances=(), exceptions=()):
    d = tempfile.mkdtemp()
    try:
        for p in COPY:
            os.makedirs(os.path.join(d, os.path.dirname(p)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, p), os.path.join(d, p))
        reg = yaml.safe_load(open(os.path.join(d, 'tools/risk/acceptances.yaml'), encoding='utf-8'))
        reg['acceptances'] = list(acceptances)
        yaml.safe_dump(reg, open(os.path.join(d, 'tools/risk/acceptances.yaml'), 'w', encoding='utf-8'))
        yaml.safe_dump({'overrides': list(overrides)}, open(os.path.join(d, 'infra/policy/release-risk/overrides.yaml'), 'w', encoding='utf-8'))
        yaml.safe_dump({'threshold': ['Critical', 'High'], 'accepted': list(exceptions)},
                       open(os.path.join(d, 'infra/policy/vulnerability-exceptions.yaml'), 'w', encoding='utf-8'))
        yaml.safe_dump({'record': 'Portal', 'answers': {'Users and exposure': exposure, 'Called by AI agents': 'No'}},
                       open(os.path.join(d, 'intake.yaml'), 'w', encoding='utf-8'))
        open(os.path.join(d, 'image-ref.txt'), 'w', encoding='utf-8').write(IMAGE + '\n')
        ev = {'signature.json': [{'critical': {'image': {'docker-manifest-digest': DIGEST}}}],
              'provenance-statement.json': {'subject': [{'digest': {'sha256': 'b' * 64}}]},
              'sbom-statement.json': {'subject': [{'digest': {'sha256': 'b' * 64}}]}}
        ev.update(evidence or {})
        for name, doc in ev.items():
            if doc is not None:
                json.dump(doc, open(os.path.join(d, name), 'w', encoding='utf-8'))
        paths = []
        for i, r in enumerate(reports):
            paths.append(os.path.join(d, f'report{i}.json'))
            json.dump(r, open(paths[-1], 'w', encoding='utf-8'))
        args = [sys.executable, GATE, '--project', PROJECT, '--release', RELEASE, '--intake', os.path.join(d, 'intake.yaml'),
                '--image-ref', os.path.join(d, 'image-ref.txt'), '--evidence-dir', d, '--today', TODAY, '--root', d,
                '--out', os.path.join(d, 'bundle', 'release-decision.json')]
        if dismissed is not None:
            json.dump(dismissed, open(os.path.join(d, 'dismissed.json'), 'w', encoding='utf-8'))
            args += ['--dismissed', os.path.join(d, 'dismissed.json')]
        r = subprocess.run(args + paths, capture_output=True, text=True)
        out = json.load(open(os.path.join(d, 'bundle', 'release-decision.json'), encoding='utf-8'))
        return r.returncode, out
    finally:
        shutil.rmtree(d, ignore_errors=True)


def keys(n):
    return [f'sast|CWE-{100 + i}|src/f{i}.py' for i in range(n)]


def override(findings, acc='ACC-2028-900', release=RELEASE):
    return {'id': 'OVR-2028-900', 'project': PROJECT, 'release': release, 'acceptance': acc, 'findings': findings}


expired = dict(ACCEPTANCE, decided='2027-03-01', expires='2028-02-28')
other = copy.deepcopy(ACCEPTANCE)
other['source']['ref'] = f'{PROJECT}@v0.9.0'
secret = report('secret_detection', [('Critical', 'Gitleaks AWS key', 'gitleaks_rule_id')], analyzer='secrets')

CASES = [
    ('a clean release proceeds', dict(reports=[report('sast', [])]), 0, 'proceed'),
    ('a High SAST finding blocks', dict(reports=[report('sast', [('High', 'CWE-89', 'cwe')])]), 1, 'block'),
    ('a High dependency finding blocks', dict(reports=[report('dependency_scanning', [('High', 'CVE-2027-1', 'cve')])]), 1, 'block'),
    ('two KICS Highs score 16 and proceed', dict(reports=[report('sast', [('Critical', 'k1', 'kics_id'), ('Critical', 'k2', 'kics_id')], analyzer='kics')]), 0, 'proceed'),
    ('three KICS Highs score 24 and are referred', dict(reports=[report('sast', [('Critical', f'k{i}', 'kics_id') for i in range(3)], analyzer='kics')]), 1, 'refer'),
    ('a KICS Info finding is not scored', dict(reports=[report('sast', [('Info', f'k{i}', 'kics_id') for i in range(30)], analyzer='kics')]), 0, 'proceed'),
    ('three API fuzzing findings score as High', dict(reports=[report('api_fuzzing', [('Unknown', f'f{i}', 'fuzz') for i in range(3)])]), 1, 'refer'),
    ('six Mediums score 18 and proceed', dict(reports=[mediums(6)]), 0, 'proceed'),
    ('seven Mediums score 21 and are referred', dict(reports=[mediums(7)]), 1, 'refer'),
    ('four Mediums double past the threshold for a partner-facing app', dict(reports=[mediums(4)], exposure='Mission partners'), 1, 'refer'),
    ('a dismissed finding is left out', dict(reports=[mediums(7)], dismissed=keys(7)[:1]), 0, 'proceed'),
    ('an accepted container CVE is left out', dict(reports=[report('container_scanning', [('Critical', 'CVE-2027-9', 'cve')])],
                                                     exceptions=[{'image': 'mt1/portal', 'cve': 'CVE-2027-9', 'expires': '2028-12-31'}]), 0, 'proceed'),
    ('an expired container acceptance blocks', dict(reports=[report('container_scanning', [('Critical', 'CVE-2027-9', 'cve')])],
                                                     exceptions=[{'image': 'mt1/portal', 'cve': 'CVE-2027-9', 'expires': '2028-03-01'}]), 1, 'block'),
    ('a secret blocks', dict(reports=[secret]), 1, 'block'),
    ('a missing SBOM statement blocks', dict(reports=[], evidence={'sbom-statement.json': None}), 1, 'block'),
    ('a signature for another image blocks', dict(reports=[], evidence={'signature.json': [{'critical': {'image': {'docker-manifest-digest': 'sha256:' + 'c' * 64}}}]}), 1, 'block'),
    ('a report the model does not know blocks', dict(reports=[report('coverage_fuzzing', [])]), 1, 'block'),
    ('a referred release proceeds under an in-force override', dict(reports=[mediums(7)], overrides=[override(keys(7))], acceptances=[ACCEPTANCE]), 0, 'proceed-under-override'),
    ('a blocking finding proceeds under an in-force override', dict(reports=[report('sast', [('High', 'CWE-100', 'cwe')])], overrides=[override(keys(1))], acceptances=[ACCEPTANCE]), 0, 'proceed-under-override'),
    ('an override with an expired acceptance does not apply', dict(reports=[mediums(7)], overrides=[override(keys(7))], acceptances=[expired]), 1, 'refer'),
    ('an override that misses a finding does not apply', dict(reports=[mediums(7)], overrides=[override(keys(6))], acceptances=[ACCEPTANCE]), 1, 'refer'),
    ('an override for another release does not apply', dict(reports=[mediums(7)], overrides=[override(keys(7))], acceptances=[other]), 1, 'refer'),
    ('a secret is never overridden', dict(reports=[secret], overrides=[override(['secrets|Gitleaks AWS key|src/f0.py'])], acceptances=[ACCEPTANCE]), 1, 'block'),
]

failed = []
for name, kw, code, decision in CASES:
    rc, out = run(**kw)
    if rc != code or out['decision'] != decision:
        failed.append(f'{name}: expected {code} {decision}, got {rc} {out["decision"]} (score {out["score"]})')
# The dismissed keys read from GitLab's API must match the keys the gate builds from reports.
sys.path.insert(0, HERE)
import release_gate, release_gate_inputs  # noqa: E402
nodes = [{'reportType': 'SAST', 'scanner': {'externalId': 'semgrep'}, 'identifiers': [{'externalType': 'cwe', 'externalId': 'CWE-100'}], 'location': {'file': 'src/f0.py'}},
         {'reportType': 'SAST', 'scanner': {'externalId': 'kics'}, 'identifiers': [{'externalType': 'kics_id', 'externalId': 'k1'}], 'location': {'file': 'src/f0.py'}},
         {'reportType': 'CONTAINER_SCANNING', 'identifiers': [{'externalType': 'cwe', 'externalId': 'CWE-1'}, {'externalType': 'cve', 'externalId': 'CVE-2027-9'}], 'location': {'image': 'artifactory.kestrel.mil/mt1/portal'}}]
built = [release_gate.key('sast', mediums(1)['vulnerabilities'][0]),
         release_gate.key('iac', report('sast', [('Critical', 'k1', 'kics_id')], analyzer='kics')['vulnerabilities'][0]),
         release_gate.key('container', {'identifiers': [{'type': 'cwe', 'value': 'CWE-1'}, {'type': 'cve', 'value': 'CVE-2027-9'}], 'location': {'image': 'artifactory.kestrel.mil/mt1/portal'}})]
if release_gate_inputs.keys(nodes) != sorted(built):
    failed.append(f'dismissed keys {release_gate_inputs.keys(nodes)} differ from the gate keys {sorted(built)}')
if failed:
    sys.exit('\n'.join(failed))
print(f'The release gate decides all {len(CASES)} cases as ASP Section 5 requires')
