"""Prove check_correlation.py rejects a correlation or indicator feed register that breaks
its rules. DE-1.3.1 to DE-1.3.6.

Each case edits a copy of correlation.yaml, ioc-feed.yaml, or a detection file under a
temporary directory outside the repository, and runs the check on the copies. Cases match
stable field text, never a placeholder.
Run from the repository root: python infra/detection/test_check_correlation.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_correlation.py')
DET = os.path.join(ROOT, 'infra', 'splunk', 'detections')


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


FILES = {'correlation.yaml': read(os.path.join(HERE, 'correlation.yaml')), 'ioc-feed.yaml': read(os.path.join(HERE, 'ioc-feed.yaml'))}
CASES = {
    'an entity with no lookup and no reason': ('correlation.yaml', '    why_none: An Azure resource ID', '    why_not: An Azure resource ID'),
    'a lookup nothing writes': ('correlation.yaml', '      - name: kestrel_es_directory_identities', '      - name: kestrel_es_people'),
    'an engine the SIP does not select': ('correlation.yaml', '  defender-xdr:\n', '  sentinel:\n'),
    'an engine detection that does not exist': ('correlation.yaml', '    detection: Findings from several security domains on one entity', '    detection: Several findings on one entity'),
    'Defender XDR receiving a product the baseline does not send': ('correlation.yaml', '    receives: [Defender for Endpoint, Defender for Identity, Entra ID Protection]', '    receives: [Defender for Endpoint, Defender for Identity]'),
    'enrichment allowed to give a verdict': ('correlation.yaml', '  context_not_verdict: true', '  context_not_verdict: false'),
    'a second rule store': ('correlation.yaml', '  store: infra/splunk/detections', '  store: infra/splunk/rules'),
    'a pipeline that does not exist': ('correlation.yaml', '  pipeline: infra/pipeline/templates/detection-content.gitlab-ci.yml', '  pipeline: infra/pipeline/templates/detections.gitlab-ci.yml'),
    'a backtest budget missing a severity': ('correlation.yaml', ', informational: 200 }', ' }'),
    'a custom rule that does not exist': ('correlation.yaml', '  - { rule: Password spray against the directory,', '  - { rule: Password spray against the forest,'),
    'a custom rule with no input': ('correlation.yaml', '  - { rule: Password spray against the directory, input: threat-model,', '  - { rule: Password spray against the directory, input: intuition,'),
    'an AI rule with no ATLAS technique': ('correlation.yaml', 'kind: behavioral, techniques: [AML.T0073] }', 'kind: behavioral, techniques: [T1078] }'),
    'an AI rule of no kind': ('correlation.yaml', 'input: threat-model, kind: behavioral, techniques: [AML.T0073] }', 'input: threat-model, techniques: [AML.T0073] }'),
    'an AI rule of an unknown kind': ('correlation.yaml', 'kind: behavioral, techniques: [AML.T0073] }', 'kind: heuristic, techniques: [AML.T0073] }'),
    'a design behavior with no AI rule': ('correlation.yaml', '    delegation that widens scope: Agent delegation chain wider than its session\'s person', '    delegation that widens scope: Password spray against the directory'),
    'an AI rule file that does not exist': ('correlation.yaml', '  files: [ai-agent-threats.yaml]', '  files: [ai-threats.yaml]'),
    'a lowest tier above admit_at': ('ioc-feed.yaml', '    min_confidence: 50', '    min_confidence: 60'),
    'a hand-off that drops the expiry': ('ioc-feed.yaml', '  keeps: [source, confidence, valid_until]', '  keeps: [source, confidence]'),
    'a SIEM that misses an admitted observable': ('ioc-feed.yaml', '      file: file_intel\n', ''),
    'a firewall list the rule base does not have': ('ioc-feed.yaml', '    list: kestrel-indicator-addresses', '    list: kestrel-bad-addresses'),
    'a list fetched from another address': ('ioc-feed.yaml', '    url: https://lists.kestrel.mil/edl/kestrel-indicators.txt', '    url: https://lists.kestrel.mil/edl/indicators.txt'),
    'a DNS zone the resolvers do not apply': ('ioc-feed.yaml', '    zone: cssp.rpz.kestrel.mil', '    zone: feed.rpz.kestrel.mil'),
    'no reserve for the Security Team register': ('ioc-feed.yaml', '    reserve_for_register: 5000', '    reserve_for_register: 0'),
    'a feed that may block a private range': ('ioc-feed.yaml', '  networks: [10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16]', '  networks: [10.0.0.0/8]'),
}
DET_CASES = {
    'the indicator match detection removed': ('correlation.yaml', '  - name: Threat intelligence indicator matched', '  - name: Threat intelligence hit'),
}


def run(tmp, files, det_dir):
    for n, t in files.items():
        open(os.path.join(tmp, n), 'w', encoding='utf-8').write(t)
    return subprocess.run([sys.executable, CHECK, os.path.join(tmp, 'correlation.yaml'), os.path.join(tmp, 'ioc-feed.yaml'), det_dir],
                          capture_output=True, text=True, cwd=ROOT)


failures = []
tmp = tempfile.mkdtemp()
try:
    det_dir = os.path.join(tmp, 'detections')
    shutil.copytree(DET, det_dir)
    if run(tmp, FILES, det_dir).returncode != 0:
        sys.exit('the unbroken registers fail the check')
    for name, (f, old, new) in CASES.items():
        assert FILES[f].count(old) == 1, f'{name}: the case no longer matches {f}'
        if run(tmp, dict(FILES, **{f: FILES[f].replace(old, new)}), det_dir).returncode == 0:
            failures.append(name)
    for name, (f, old, new) in DET_CASES.items():
        path = os.path.join(det_dir, f)
        orig = read(path)
        assert orig.count(old) == 1, f'{name}: the case no longer matches {f}'
        open(path, 'w', encoding='utf-8').write(orig.replace(old, new))
        if run(tmp, FILES, det_dir).returncode == 0:
            failures.append(name)
        open(path, 'w', encoding='utf-8').write(orig)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

if failures:
    sys.exit('check_correlation.py accepted: ' + '; '.join(failures))
print(f'check_correlation.py rejected all {len(CASES) + len(DET_CASES)} broken copies')
