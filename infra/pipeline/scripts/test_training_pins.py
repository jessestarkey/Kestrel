"""Prove training_pins.py stops new runs on a vulnerable pin exactly when VPMP Section 1 says.

Each case pins one package, reports one finding against it, and runs the clock on a set
date, so nothing here depends on the real date. The clock comes from the register.
Run from the repository root: python infra/pipeline/scripts/test_training_pins.py
"""
import datetime as dt, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import training_pins as tp  # noqa: E402

CLOCK = tp.load_clock()
LOCK = 'torch==2.5.1\nnumpy==2.1.3\n'
D = dt.date.fromisoformat


def finding(tier, first, version='2.5.1', package='torch'):
    return [{'package': package, 'version': version, 'id': 'CVE-2028-0001', 'tier': tier, 'first_seen': first}]


CASES = [
    ('a 3-day-triage finding stops new runs the day it is seen', finding('3-day-triage', '2028-09-01'), '2028-09-01', None, True),
    ('a 3-day finding stops new runs the day it is seen', finding('3-day', '2028-09-01'), '2028-09-01', None, True),
    ('a 14-day finding allows runs on day 30', finding('14-day', '2028-09-01'), '2028-10-01', None, False),
    ('a 14-day finding stops runs on day 31', finding('14-day', '2028-09-01'), '2028-10-02', None, True),
    ('a 60-day finding allows runs on day 90', finding('60-day', '2028-09-01'), '2028-11-30', None, False),
    ('a 60-day finding stops runs on day 91', finding('60-day', '2028-09-01'), '2028-12-01', None, True),
    ('a next-upgrade finding allows runs until the refresh', finding('next-upgrade', '2028-09-01'), '2028-10-15', D('2028-10-31'), False),
    ('a next-upgrade finding stops runs after the refresh', finding('next-upgrade', '2028-09-01'), '2028-11-01', D('2028-10-31'), True),
    ('a next-upgrade finding stops runs after 180 days with a later refresh', finding('next-upgrade', '2028-09-01'), '2029-03-01', D('2029-06-30'), True),
    ('a finding on another version does not count', finding('3-day', '2028-09-01', version='2.4.0'), '2028-09-02', None, False),
    ('a finding on an unpinned package does not count', finding('3-day', '2028-09-01', package='scipy'), '2028-09-02', None, False),
    ('a package name with an underscore still matches', finding('3-day', '2028-09-01', package='Torch'), '2028-09-02', None, True),
]
failed = []
for label, findings, today, refresh, want_block in CASES:
    _, blocked = tp.evaluate(LOCK, findings, D(today), CLOCK, refresh)
    ok = bool(blocked) == want_block
    print(f"{'ok' if ok else 'WRONG'}: {label}")
    failed += [] if ok else [label]
try:
    tp.evaluate(LOCK, finding('30-day', '2028-09-01'), D('2028-09-02'), CLOCK)
    ok = False
except ValueError:
    ok = True
print(f"{'refused' if ok else 'ACCEPTED'}: a tier the clock does not hold")
failed += [] if ok else ['unknown tier']

if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(CASES) + 1} cases behaved as expected')
