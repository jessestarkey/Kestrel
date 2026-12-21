"""Prove check_native.py rejects a native detection register that breaks its rules.

Each case edits a copy of native.yaml or the CMP and runs the check on the copies.
Suppression dates are built from the demo clock, so no case goes stale as it moves.
Run from the repository root: python infra/detection/test_check_native.py
"""
import datetime, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLOCK = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


FILES = {
    'native.yaml': read(os.path.join(HERE, 'native.yaml')),
    'cmp.md': read(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md')),
}


def suppression(days):
    return ('suppressions:\n  - id: SUP-901\n    service: defender-key-vault\n    alert_type: KV_ListGetAnomaly\n'
            '    entities: [the backup job identity]\n    reason: The nightly backup job lists every secret\n'
            '    approved_by: Security Team (ISSM)\n    change: CHG-9001\n'
            f'    expires: {(CLOCK + datetime.timedelta(days=days)).isoformat()}\n')


LISTED = ('None is in place today.', 'Suppression `SUP-901` dismisses one alert type.')
CASES = {
    # name: ([(file, old, new), ...], whether the check should accept it)
    'a plan for every subscription the hub lacks': ([('native.yaml', '    plan: KeyVaults\n', '    plan: Dns\n')], False),
    'a spoke-only plan with no reason': ([('native.yaml', '    why_spokes: The hub runs no cluster\n', '')], False),
    'code that does not turn the service on': ([('native.yaml', "text: 'resource_type = \"Containers\"'", "text: 'resource_type = \"Kubernetes\"'")], False),
    'a held service with no variable': ([('native.yaml', '      variable: ai_threat_protection\n', '      variable: ai_protection\n')], False),
    'alerts through a source that does not exist': ([('native.yaml', '    source: platform-alerts\n    detections: [Defender for Identity', '    source: graph-alerts\n    detections: [Defender for Identity')], False),
    'a detection that does not exist': ([('native.yaml', 'detections: [Container runtime threat]', 'detections: [Container escape]')], False),
    'a service that is on with nowhere for its alerts': ([('native.yaml', '    joins: defender-xdr\n', ''), ('native.yaml', 'detections: [Custom indicator matched on an endpoint]', 'detections: []')], False),
    'a threshold its detections do not apply': ([('native.yaml', '    raise_at: [Medium, High]\n\n  - id: defender-key-vault', '    raise_at: [High]\n\n  - id: defender-key-vault')], False),
    'raising every severity through a filtered detection': ([('native.yaml', '    detections: [Defender for Identity alert on a domain controller]\n    raise_at: [Medium, High]\n', '    detections: [Defender for Identity alert on a domain controller]\n    raise_at: all\n')], False),
    'a suppression within its limit and listed': ([('native.yaml', 'suppressions: []\n', suppression(90)), ('cmp.md', *LISTED)], True),
    'a suppression past its limit': ([('native.yaml', 'suppressions: []\n', suppression(400)), ('cmp.md', *LISTED)], False),
    'a suppression already expired': ([('native.yaml', 'suppressions: []\n', suppression(-1)), ('cmp.md', *LISTED)], False),
    'a suppression the CMP does not list': ([('native.yaml', 'suppressions: []\n', suppression(90))], False),
    'a suppression with no reason': ([('native.yaml', 'suppressions: []\n', suppression(90).replace('    reason: The nightly backup job lists every secret\n', '')), ('cmp.md', *LISTED)], False),
    'a CMP that states another limit': ([('cmp.md', 'A rule expires within 180 days', 'A rule expires within 365 days')], False),
    'no disposition target for a severity': ([('native.yaml', ', informational: 168 }', ' }')], False),
    'a quality report that does not exist': ([('native.yaml', '  report: Alert quality by rule\n', '  report: Alert noise\n')], False),
    'a rate above one': ([('native.yaml', '  duplicate_rate: 0.5\n', '  duplicate_rate: 5\n')], False),
}


def run(files):
    with tempfile.TemporaryDirectory() as tmp:
        for f, text in files.items():
            with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(text)
        return subprocess.run([sys.executable, os.path.join(HERE, 'check_native.py'), os.path.join(tmp, 'native.yaml'),
                               os.path.join(tmp, 'cmp.md')], capture_output=True, text=True, cwd=ROOT)


failed = []
for name, (edits, accept) in CASES.items():
    files = dict(FILES)
    for rel, old, new in edits:
        assert files[rel].count(old) == 1, f'{name}: the case no longer matches {rel}'
        files[rel] = files[rel].replace(old, new)
    r = run(files)
    ok = (r.returncode == 0) == accept
    print(f"{'ok' if ok else 'WRONG'}: {name} ({'accepted' if r.returncode == 0 else 'rejected'})")
    if not ok:
        failed.append(name + ': ' + r.stdout.strip())
r = run(FILES)
if r.returncode:
    failed.append('the sound copies: ' + r.stdout.strip())
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES)} cases decided as the rules require, and the sound copies accepted')
