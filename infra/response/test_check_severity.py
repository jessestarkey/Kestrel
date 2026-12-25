"""Prove severity.py scores as IRP Section 2 says, and check_severity.py rejects severity
models that break its rules. RS-2.5.1 and RS-2.5.2.

The scoring cases run severity.py directly. Each check case copies the model and the IRP
into a temporary folder outside the repository, edits one, and runs the check on the copies.
Run from the repository root: python infra/response/test_check_severity.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import severity as sev  # noqa: E402

CHECK = os.path.join(HERE, 'check_severity.py')
IRP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md')
M = sev.load()
failed = []

# The scoring itself.
SCORES = [
    ('confirmed compromise of a mission-critical asset', {'event': 'compromise', 'mission_criticality': 'mission-critical', 'confidence': 'confirmed'}, 1),
    ('the same, unconfirmed', {'event': 'compromise', 'mission_criticality': 'mission-critical'}, 2),
    ('an untagged asset counts as mission-essential', {'event': 'compromise', 'confidence': 'confirmed'}, 2),
    ('a blocked event across several teams', {'event': 'blocked', 'scope': 'several-teams', 'confidence': 'confirmed'}, 2),
    ('a policy violation, unconfirmed, stays at 4', {'event': 'policy-violation'}, 4),
    ('an onboard model stolen', {'event': 'blocked', 'ai_type': 'Model theft', 'onboard': True, 'confidence': 'confirmed'}, 1),
    ('a jailbreak inside need to know', {'event': 'blocked', 'ai_type': 'Jailbreak abuse', 'confidence': 'confirmed'}, 3),
    ('a deception trigger is confirmed by its nature', {'event': 'deception-trigger'}, 2),
]
for name, rec, want in SCORES:
    got = sev.score(rec, M)['severity']
    ok = got == want
    print(f"{'scored' if ok else 'WRONG'}: {name} ({got}, want {want})")
    if not ok:
        failed.append(name)
for name, rec in [('an unknown criticality', {'event': 'compromise', 'mission_criticality': 'vital'}),
                  ('an unknown AI type', {'event': 'blocked', 'ai_type': 'Robot uprising'}),
                  ('an unknown event', {'event': 'mishap'})]:
    try:
        sev.score(rec, M)
        failed.append(name)
        print(f'ACCEPTED: {name}')
    except ValueError:
        print(f'refused: {name}')
base = sev.score({'event': 'blocked', 'confidence': 'confirmed'}, M)
try:
    sev.override(base, 4, 'Any responder', 'looks benign', M)
    failed.append('an analyst lowering a severity')
    print('ACCEPTED: an analyst lowering a severity')
except PermissionError:
    print('refused: an analyst lowering a severity')
if sev.override(base, 4, 'The incident lead', 'false positive confirmed', M)['severity'] != 4:
    failed.append('the incident lead lowering a severity')
try:
    sev.override(base, 1, 'Any responder', '', M)
    failed.append('an override with no reason')
except ValueError:
    print('refused: an override with no reason')

CASES = {
    'a floor outside the tiers': ('model', '    blocked: 3\n', '    blocked: 5\n'),
    'a criticality rating the register lacks': ('model', '      administrative: 3\n', '      routine: 3\n'),
    'a model that disagrees with the IRP table': ('model', '      mission-essential: 2\n', '      mission-essential: 3\n'),
    'confidence that does not lower': ('model', '  unconfirmed: 1\n', '  unconfirmed: 0\n'),
    'an analyst allowed to lower': ('model', '  lower: The incident lead\n', '  lower: Any responder\n'),
    'an AI type the IRP lacks': ('model', '  - type: Lost aircraft\n', '  - type: Aircraft lost\n'),
    'an AI severity that differs from the IRP': ('model', '  - type: Prompt injection\n    detected_by: [Input Validation, Retrieval-Augmented Generation (RAG) and Vector Store Security]\n    runbook: AR-02\n    severity: 2\n', '  - type: Prompt injection\n    detected_by: [Input Validation, Retrieval-Augmented Generation (RAG) and Vector Store Security]\n    runbook: AR-02\n    severity: 3\n'),
    'a condition the IRP does not state': ('model', '    raised_if: { onboard: 1 }\n', ''),
    'the wrong runbook for a type': ('model', '    runbook: AR-06\n', '    runbook: AR-05\n'),
    'a detecting outcome the SADD lacks': ('model', 'detected_by: [Model Drift Detection and Alerting]', 'detected_by: [Drift Watching]'),
    'an IRP row the model cannot reach': ('irp', '| 3 | Confirmed compromise confined to mission-support or administrative assets.', '| 2 | Confirmed compromise confined to mission-support or administrative assets.'),
    'no override reason on the record': ('model', '  reason: Severity override reason\n', ''),
}
tmp = tempfile.mkdtemp()
try:
    paths = {'model': os.path.join(tmp, 'severity.yaml'), 'irp': os.path.join(tmp, 'irp.md')}

    def reset():
        shutil.copyfile(os.path.join(HERE, 'severity.yaml'), paths['model'])
        shutil.copyfile(IRP, paths['irp'])

    def run():
        return subprocess.run([sys.executable, CHECK, paths['model'], paths['irp']], capture_output=True, text=True)

    reset()
    r = run()
    if r.returncode:
        sys.exit('the unbroken files fail the check: ' + r.stdout)
    for name, (which, old, new) in CASES.items():
        reset()
        text = open(paths[which], encoding='utf-8', newline='').read().replace('\r\n', '\n')
        assert text.count(old) == 1, f'{name}: the case no longer matches {which}'
        open(paths[which], 'w', encoding='utf-8', newline='').write(text.replace(old, new))
        r = run()
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(SCORES)} scores right, and {len(CASES)} broken copies rejected')
