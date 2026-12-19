"""Prove architecture_trend.py reports movement and raises each escalation trigger.

The cases build their own design risks and acceptances, dated from the demo clock, so they
do not go stale as the clock moves.
Run from the repository root: python tools/risk/test_architecture_trend.py
"""
import datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import architecture as R  # noqa: E402
import architecture_trend as T  # noqa: E402

NOW = R.clock()
APP = R.appetite()
D = dt.timedelta


def acc(aid, expires=NOW + D(200), ext=0):
    return {'id': aid, 'expires': expires, 'extensions': [{'expires': expires} for _ in range(ext)]}


def risk(rid, aid, rating='Low', rows=(11, 12), opened=NOW - D(200), review=NOW + D(60), closed=None):
    updates = [{'date': opened, 'status': 'accepted'}] + ([{'date': closed, 'status': 'closed'}] if closed else [])
    return {'id': rid, 'owner': 'Owen Pritchard', 'rating': rating, 'ccsd_rows': list(rows), 'acceptance': aid,
            'opened': opened, 'review_date': review, 'status': 'closed' if closed else 'accepted', 'updates': updates,
            'architecture': {'threat_model': 'TM-001', 'finding': 'f@x', 'component': 'x', 'disposition': 'accepted'}}


def run(risks, accs, start=NOW - D(30), end=NOW):
    return T.movement(risks, {a['id']: a for a in accs}, APP, start, end, NOW)


def why(m):
    return {e['id']: ' '.join(w) for e, w in m['escalate']}


quiet = run([risk('A', 'a')], [acc('a')])
moved = run([risk('A', 'a', opened=NOW - D(10)), risk('B', 'b', closed=NOW - D(5))], [acc('a'), acc('b')])
CASES = [
    ('a Low risk within tolerance raises nothing', why(quiet), {}),
    ('a risk opened in the quarter is counted', [e['id'] for e in moved['opened']], ['A']),
    ('a risk closed in the quarter is counted', [e['id'] for e in moved['closed']], ['B']),
    ('a closed risk is not open', [e['id'] for e in moved['open']], ['A']),
    ('a Moderate mission data risk is beyond tolerance', 'beyond' in why(run([risk('A', 'a', 'Moderate')], [acc('a')])).get('A', ''), True),
    ('a Low risk on a flight safety row is beyond tolerance', 'beyond' in why(run([risk('A', 'a', rows=(6,))], [acc('a')])).get('A', ''), True),
    ('a review date passed is aged and escalated', [e['id'] for e in run([risk('A', 'a', review=NOW - D(1))], [acc('a')])['aged']], ['A']),
    ('an acceptance expiring within 30 days escalates', 'expires' in why(run([risk('A', 'a')], [acc('a', expires=NOW + D(20))])).get('A', ''), True),
    ('a second extension escalates', 'extended' in why(run([risk('A', 'a')], [acc('a', ext=2)])).get('A', ''), True),
    ('a quarter runs to its last day', T.quarter('2028-Q4'), (dt.date(2028, 10, 1), dt.date(2028, 12, 31))),
    ('only entries with an architecture block are design risks', len(R.design_risks({'risks': [risk('A', 'a'), {'id': 'B'}]})), 1),
]
failed = [n for n, got, want in CASES if got != want]
for n, got, want in CASES:
    print(f"{'ok' if got == want else 'FAIL'}: {n}" + ('' if got == want else f' (got {got})'))
if failed:
    sys.exit(f'{len(failed)} cases failed')
print(f'{len(CASES)} cases passed')
