"""Prove the dashboard's figures follow the reconciler on the notional sample exports. DI-1.1.4.

Run from the repository root: python infra/inventory/test_dashboard.py
"""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dashboard import summarize  # noqa: E402

load = lambda n: json.load(open(os.path.join(HERE, 'fixtures', f'{n}.json'), encoding='utf-8'))
disc, inv, subs = load('discovered'), load('inventory'), load('subscriptions')
s = summarize(disc, inv, subs)
team = {t['team']: t for t in s['teams']}
checks = {
    'two of four discovered assets are recorded': (s['discovered'], s['recorded'], s['coverage_percent']) == (4, 2, 50.0),
    'one of four discovered assets is missing tags': s['tagged_percent'] == 75.0,
    'drift counts the new, changed, and retired assets': s['drift'] == {'new': 2, 'changed': 1, 'retired': 1},
    'the unmanaged storage account names its team and its six missing tags': [(u['name'], u['owner_team'], len(u['missing'])) for u in s['unmanaged']] == [('stmt1scratch', 'Mission Team 1', 6)],
    'the trial subscription is listed by name': s['unsanctioned'] == [{'id': '00000000-0000-0000-0000-0000000000ff', 'name': 'sandbox-trial'}],
    "Mission Team 1's coverage is its own": team['Mission Team 1']['discovered'] == 4 and team['Mission Team 1']['coverage_percent'] == 50.0,
}
# A fully reconciled estate reads as complete.
whole = [{**{k.replace('_', '-'): v for k, v in a.items()}, 'status': 'in service'} for a in disc if a['name'] != 'stmt1scratch']
clean = summarize([a for a in disc if a['name'] != 'stmt1scratch'], whole, subs[:1])
checks['a reconciled estate shows full coverage and no drift'] = (clean['coverage_percent'], clean['tagged_percent'], sum(clean['drift'].values()), clean['unsanctioned']) == (100.0, 100.0, 0, [])
# An empty discovery export reads as complete rather than dividing by zero.
checks['an empty export reads as complete'] = summarize([], [], [])['coverage_percent'] == 100.0
failed = [k for k, ok in checks.items() if not ok]
for k, ok in checks.items():
    print(f"{'pass' if ok else 'FAIL'}: {k}")
if failed:
    sys.exit(f'{len(failed)} dashboard cases failed')
print(f'{len(checks)} dashboard cases pass')
