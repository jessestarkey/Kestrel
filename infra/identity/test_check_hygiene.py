"""Prove check_hygiene.py rejects an account hygiene register that breaks a rule.

Each case edits a copy of hygiene.yaml and runs the check on the copy. Reconciliation
cases use dates fixed in 2030 and a review for every quarter, so none depends on the clock.
Run from the repository root: python infra/identity/test_check_hygiene.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_hygiene.py')
ORIG = open(os.path.join(HERE, 'hygiene.yaml'), encoding='utf-8', newline='').read().replace('\r\n', '\n')
GOOD_REC = ('reconciliations: []\n', 'reconciliations:\n  - { id: REC-2028-001, rule: same-anchor, accounts: [a, b], found: 2028-01-10, issue: KSD-1,'
            ' decision: merged, decided_by: IT Operations, closed: 2028-01-20 }\n')
GOOD_REVIEWS = ''.join(f'  - {{ quarter: {y}-Q{q}, date: {y}-{3 * q:02d}-28, by: IT Operations }}\n' for y in range(2028, 2036) for q in range(1, 5))
CASES = {
    'a disable threshold the AMP does not state': ('  disable_days: 35\n', '  disable_days: 30\n'),
    'removal before disabling': ('  remove_days: 90\n', '  remove_days: 20\n'),
    'a looser guard than the sync': ('  halt_share: 0.10\n', '  halt_share: 0.50\n'),
    'a report that does not exist': ('    report: Account last sign-in\n', '    report: Account last logon\n'),
    'a source that is not configured': ('    sources: [directory, azure-control-plane]\n', '    sources: [directory, ground-segment]\n'),
    'a job before the personnel sync': ('  schedule: "0 7 * * *"\n', '  schedule: "0 5 * * *"\n'),
    'a duplicate rule the decider does not raise': ('    - id: cloud-shadow\n', '    - id: guest-shadow\n'),
    'a candidate with an unknown decision': GOOD_REC[:1] + (GOOD_REC[1].replace('decision: merged', 'decision: ignored'),),
    'a candidate naming one account': GOOD_REC[:1] + (GOOD_REC[1].replace('accounts: [a, b]', 'accounts: [a]'),),
    'a decided candidate with no date': GOOD_REC[:1] + (GOOD_REC[1].replace(', closed: 2028-01-20', ''),),
    'a quarter with no review': GOOD_REC,
}

failed = []
tmp = tempfile.mkdtemp()
path = os.path.join(tmp, 'hygiene.yaml')
try:
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches hygiene.yaml'
        body = ORIG.replace(old, new)
        if old == GOOD_REC[0] and name != 'a quarter with no review':
            body = body.replace('reviews: []\n', 'reviews:\n' + GOOD_REVIEWS)
        open(path, 'w', encoding='utf-8').write(body)
        r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
        if r.returncode == 0:
            failed.append(name)
    for label, body in (('the unchanged copy', ORIG),
                        ('a decided candidate with every quarter reviewed', ORIG.replace(*GOOD_REC).replace('reviews: []\n', 'reviews:\n' + GOOD_REVIEWS))):
        open(path, 'w', encoding='utf-8').write(body)
        r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
        print(f"{'passes' if r.returncode == 0 else 'FAILS'}: {label}")
        if r.returncode:
            failed.append(label + ': ' + r.stdout.strip())
finally:
    if os.path.exists(path):
        os.remove(path)
    os.rmdir(tmp)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {", ".join(failed)}')
print(f'{len(CASES)} broken registers rejected, and two sound copies pass')
