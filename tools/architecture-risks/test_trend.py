"""Prove trend.py reports movement and raises each escalation trigger.

The cases build their own entries and acceptances, dated from the demo clock, so they do
not go stale as the clock moves.
Run from the repository root: python tools/architecture-risks/test_trend.py
"""
import datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import risks as R  # noqa: E402
import trend as T  # noqa: E402

NOW = R.clock()
APP = R.appetite()
D = dt.timedelta


def acc(aid, rating='Low', expires=NOW + D(200), ext=0, rows=(11, 12)):
    return {'id': aid, 'rating': rating, 'expires': expires, 'ccsd_rows': list(rows),
            'extensions': [{'expires': expires} for _ in range(ext)]}


def entry(eid, aid, opened=NOW - D(200), review=NOW + D(60), closed=None):
    return {'id': eid, 'threat_model': 'TM-001', 'finding': 'f@x', 'component': 'x', 'owner': 'Platform Team', 'rationale': 'r',
            'disposition': 'accepted', 'acceptance': aid, 'opened': opened, 'review_by': review, 'closed': closed}


def run(entries, accs, start=NOW - D(30), end=NOW):
    return T.movement(entries, {a['id']: a for a in accs}, APP, start, end, NOW)


def why(m):
    return {e['id']: ' '.join(w) for e, w in m['escalate']}


quiet = run([entry('A', 'a')], [acc('a')])
moved = run([entry('A', 'a', opened=NOW - D(10)), entry('B', 'b', closed={'date': NOW - D(5), 'reason': 'fixed'})], [acc('a'), acc('b')])
CASES = [
    ('a Low risk within tolerance raises nothing', why(quiet), {}),
    ('an entry opened in the quarter is counted', [e['id'] for e in moved['opened']], ['A']),
    ('an entry closed in the quarter is counted', [e['id'] for e in moved['closed']], ['B']),
    ('a closed entry is not open', [e['id'] for e in moved['open']], ['A']),
    ('a Moderate mission data risk is beyond tolerance', 'beyond' in why(run([entry('A', 'a')], [acc('a', 'Moderate')])).get('A', ''), True),
    ('a Low risk on a flight safety row is beyond tolerance', 'beyond' in why(run([entry('A', 'a')], [acc('a', rows=(6,))])).get('A', ''), True),
    ('a review date passed is aged and escalated', [e['id'] for e in run([entry('A', 'a', review=NOW - D(1))], [acc('a')])['aged']], ['A']),
    ('an acceptance expiring within 30 days escalates', 'expires' in why(run([entry('A', 'a')], [acc('a', expires=NOW + D(20))])).get('A', ''), True),
    ('a second extension escalates', 'extended' in why(run([entry('A', 'a')], [acc('a', ext=2)])).get('A', ''), True),
    ('a quarter runs to its last day', T.quarter('2028-Q4'), (dt.date(2028, 10, 1), dt.date(2028, 12, 31))),
    ('the feed carries every open entry to the program register', len(R.feed([entry('A', 'a'), entry('B', 'b', closed={'date': NOW, 'reason': 'x'})], {})), 1),
]
failed = [n for n, got, want in CASES if got != want]
for n, got, want in CASES:
    print(f"{'ok' if got == want else 'FAIL'}: {n}" + ('' if got == want else f' (got {got})'))
if failed:
    sys.exit(f'{len(failed)} cases failed')
print(f'{len(CASES)} cases passed')
