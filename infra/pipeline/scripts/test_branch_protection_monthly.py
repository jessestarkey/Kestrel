"""Prove the monthly branch protection report counts what the ASP needs. AP-4.1.3.

Thirty synthetic daily reports for September 2028, with two days missing, cover four
repositories: one that conforms throughout, one that drifted on the 3rd and is still
deviating, one that drifted twice and was restored, and one under an exception. Each
assertion names what the report must show.
Run from the repository root: python infra/pipeline/scripts/test_branch_protection_monthly.py
"""
import datetime as dt, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import branch_protection_monthly as m

EX = {'rules': ['signed-commits'], 'expires': '2028-10-28'}


def day(d):
    date = dt.date(2028, 9, d)
    projects = [
        {'project': 'kestrel/platform/templates', 'team': 'Platform Team', 'status': 'conforms', 'findings': [], 'exception': None, 'deviating_since': None},
        {'project': 'kestrel/mt1/planner', 'team': 'Mission Team 1', 'status': 'deviates' if d >= 3 else 'conforms',
         'findings': [{'rule': 'signed-commits'}] if d >= 3 else [], 'exception': None, 'deviating_since': '2028-09-03' if d >= 3 else None},
        {'project': 'kestrel/mt2/tracker', 'team': 'Mission Team 2', 'status': 'deviates' if d in (5, 6, 20) else 'conforms',
         'findings': [{'rule': 'no-force-push'}] if d in (5, 6, 20) else [], 'exception': None,
         'deviating_since': f'2028-09-{d:02d}' if d in (5, 6, 20) else None},
        {'project': 'kestrel/fleet/payload-vendor-a-sdk', 'team': 'Fleet Operations', 'status': 'exception',
         'findings': [{'rule': 'signed-commits'}], 'exception': EX, 'deviating_since': None},
    ]
    counts = {s: sum(1 for p in projects if p['status'] == s) for s in ('conforms', 'deviates', 'exception')}
    return {'scanned': date.isoformat(), 'standard': 1.0, 'counts': counts, 'projects': projects}


reports = [day(d) for d in range(1, 31) if d not in (14, 15)] + [day(1) | {'scanned': '2028-08-31'}]
s = m.summarize(reports, '2028-09')
by = {p['project']: p for p in s['projects']}
CHECKS = [
    ('the report is as of the last scan in the month', s['as_of'] == '2028-09-30'),
    ('a report from another month is left out', s['days_scanned'] == 28),
    ('the days with no scan are listed as a gap', s['days_missing'] == ['2028-09-14', '2028-09-15']),
    ('an open deviation carries its start and age', by['kestrel/mt1/planner']['deviating_since'] == '2028-09-03' and by['kestrel/mt1/planner']['age_days'] == 27),
    ('the oldest deviation is reported', s['oldest_deviation_days'] == 27),
    ('a repository that drifted and was restored still shows', 'kestrel/mt2/tracker' in s['repeat_deviators']
     and by['kestrel/mt2/tracker']['days_deviating'] == 3 and by['kestrel/mt2/tracker']['status'] == 'conforms'),
    ('an exception carries its expiry', by['kestrel/fleet/payload-vendor-a-sdk']['exception']['expires'] == '2028-10-28'),
    ('the counts are of the last scan', s['counts'] == {'conforms': 2, 'deviates': 1, 'exception': 1}),
    ('the trend has one row per scanned day', len(s['trend']) == 28 and s['trend'][0]['conforming_pct'] == 75.0 and s['trend'][-1]['conforming_pct'] == 50.0),
]
md = m.markdown(s)
CHECKS += [
    ('the Markdown names the gap', '2028-09-14, 2028-09-15' in md and 'not a pass' in md),
    ('the Markdown lists the deviation with its age', '| kestrel/mt1/planner | Mission Team 1 | signed-commits | 2028-09-03 | 27 | 26 |' in md),
    ('the Markdown lists the exception with its expiry', '| kestrel/fleet/payload-vendor-a-sdk | Fleet Operations | signed-commits | 2028-10-28 |' in md),
    ('the Markdown names the repeat deviator', '- kestrel/mt2/tracker, on 3 of 28 scans' in md),
]
try:
    m.summarize([day(1) | {'scanned': '2028-08-31'}], '2028-09')
    CHECKS.append(('a month with no scans is refused', False))
except ValueError:
    CHECKS.append(('a month with no scans is refused', True))

failed = [n for n, ok in CHECKS if not ok]
for n, ok in CHECKS:
    print(f"{'ok' if ok else 'FAILED'}: {n}")
if failed:
    sys.exit(f'{len(failed)} checks failed')
print(f'{len(CHECKS)} properties of the monthly report hold')
