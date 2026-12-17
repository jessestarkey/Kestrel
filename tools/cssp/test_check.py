"""Prove check.py rejects CSSP terms or directives that break one of its rules.

Each case edits a copy of the agreement record or the IRP page and runs the check on the
copies. The directive cases add one notional directive, since none has been received.
Run from the repository root: python tools/cssp/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
AGREEMENT = open(os.path.join(HERE, 'agreement.yaml'), encoding='utf-8').read()
IRP = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read()
ONE = ('directives: []\n', 'directives:\n  - id: CSSP-D-001\n    received: 2028-05-01\n    summary: Block an indicator set at both hubs\n'
       '    deadline: 2028-05-03\n    owner: Platform Team\n    status: closed\n    closed: 2028-05-02\n    evidence: The rule base change and its merge request\n')
CASES = {
    'a provider not in the register': ('agreement.yaml', '  provider: cssp\n', '  provider: cssp-old\n'),
    'no annual review': ('agreement.yaml', '  review: annual\n', '  review: on request\n'),
    'a function with no KESTREL part': ('agreement.yaml', '    kestrel: Confirms and declares incidents\n', ''),
    'no declaration function': ('agreement.yaml', '  - function: Incident declaration\n', '  - function: Escalation\n'),
    'an IRP table missing a function': ('Incident-Response-Plan.md', '| Incident declaration |', '| Declaration |'),
    'a receiver that differs from the feed': ('agreement.yaml', '  receiver: kestrel-intake.cssp.mil:9997\n', '  receiver: intake2.cssp.mil:9997\n'),
    'only some indexes sent': ('agreement.yaml', '  scope: every index\n', '  scope: security indexes\n'),
    'a stall alert that differs from the feed': ('agreement.yaml', '  stall_alert_minutes: 15\n', '  stall_alert_minutes: 60\n'),
    'a retention that differs from the feed': ('agreement.yaml', '  retention_days: 365\n', '  retention_days: 90\n'),
    'no fallback for reporting to the CSSP': ('agreement.yaml', '    fallback: Secure phone', '    backup: Secure phone'),
    'directives acknowledged in three days': ('agreement.yaml', '    acknowledge_within_hours: 24\n', '    acknowledge_within_hours: 72\n'),
    'an unmet directive kept from the AO': ('agreement.yaml', '    unmet: ISSM to the CSSP and the AO before the deadline\n', '    unmet: ISSM to the CSSP\n'),
    'a directive with no owner': ('agreement.yaml', ONE[0], ONE[1].replace('    owner: Platform Team\n', '')),
    'a directive owned by no KESTREL team': ('agreement.yaml', ONE[0], ONE[1].replace('owner: Platform Team', 'owner: The CSSP')),
    'a closed directive with no evidence': ('agreement.yaml', ONE[0], ONE[1].replace('    evidence: The rule base change and its merge request\n', '')),
    'a late directive never taken to the AO': ('agreement.yaml', ONE[0], ONE[1].replace('closed: 2028-05-02', 'closed: 2028-05-09')),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    for name, (rel, old, new) in CASES.items():
        files = {'agreement.yaml': AGREEMENT, 'Incident-Response-Plan.md': IRP}
        assert files[rel].count(old) == 1, f'{name}: the case no longer matches {rel}'
        files[rel] = files[rel].replace(old, new)
        for f, text in files.items():
            open(os.path.join(tmp, f), 'w', encoding='utf-8').write(text)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), os.path.join(tmp, 'agreement.yaml'),
                            os.path.join(tmp, 'Incident-Response-Plan.md')], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
# The notional directive itself passes, so each directive case fails for its own reason.
with tempfile.TemporaryDirectory() as tmp:
    open(os.path.join(tmp, 'agreement.yaml'), 'w', encoding='utf-8').write(AGREEMENT.replace(*ONE))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), os.path.join(tmp, 'agreement.yaml')], capture_output=True, text=True)
    if r.returncode:
        failed.append('a sound directive: ' + r.stdout.strip())
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES)} broken records rejected, and a sound directive accepted')
