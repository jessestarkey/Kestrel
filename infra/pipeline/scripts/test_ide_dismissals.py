"""Prove ide_dismissals.py refuses incomplete dismissals and reports rules many developers dismiss.

Run from the repository root: python infra/pipeline/scripts/test_ide_dismissals.py
"""
import datetime as dt, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ide_dismissals as D  # noqa: E402

GOOD = {'rule': 'python:S5332', 'file': 'app/client.py', 'disposition': 'false-positive',
        'reason': 'The URL is a loopback health probe inside the pod', 'by': 'dev1', 'date': '2028-10-02'}


def bad(**kw):
    return bool(D.entry_errors({**GOOD, **kw}))


tmp = tempfile.mkdtemp()
try:
    paths = []
    for i, devs in enumerate([['dev1', 'dev2'], ['dev3'], ['dev3']]):
        p = os.path.join(tmp, f'r{i}.yaml')
        with open(p, 'w', encoding='utf-8') as f:
            f.write('dismissals:\n' + ''.join(
                f"  - {{rule: 'go:S2077', file: a.go, disposition: not-applicable, reason: x x x x x, by: {d}, date: 2028-11-01}}\n" for d in devs))
        paths.append(p)
    out = os.path.join(tmp, 'old.yaml')
    with open(out, 'w', encoding='utf-8') as f:
        f.write("dismissals:\n  - {rule: 'go:S1', file: a.go, disposition: not-applicable, reason: x x x x x, by: dev9, date: 2027-01-01}\n")
    hot = D.report(dt.date(2028, 10, 1), dt.date(2028, 12, 31), paths + [out])
    hot_low = D.report(dt.date(2028, 10, 1), dt.date(2028, 12, 31), paths[:1])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

CASES = [
    ('a complete dismissal passes', D.entry_errors(GOOD), []),
    ('a made-up rule key fails', bad(rule='S5332'), True),
    ('no file fails', bad(file=''), True),
    ('fixed is not a dismissal', bad(disposition='fixed'), True),
    ('ignored is not a disposition', bad(disposition='ignored'), True),
    ('a one-word reason fails', bad(reason='noise'), True),
    ('no developer fails', bad(by=None), True),
    ('no date fails', bad(date='soon'), True),
    ('three developers on one rule reach the threshold', hot, {'go:S2077': ['dev1', 'dev2', 'dev3']}),
    ('two developers do not', hot_low, {}),
]
failed = [n for n, got, want in CASES if got != want]
for n, got, want in CASES:
    print(f"{'ok' if got == want else 'FAIL'}: {n}")
if failed:
    sys.exit(f'{len(failed)} cases failed')
print(f'{len(CASES)} cases passed')
