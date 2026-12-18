"""Prove the orphaned resource job finds, routes, and retires orphans. DI-2.3.2.

Three weekly runs over notional resources, timed from the demo clock: the first finds
the orphans and opens their requests, the second, past the claim window, opens a
Decommissioning request for the one still unclaimed, and the third sees it gone.
Run from the repository root: python infra/inventory/test_orphans.py
"""
import datetime as dt, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import orphans as op  # noqa: E402
import yaml  # noqa: E402

reg = yaml.safe_load(open(os.path.join(HERE, 'orphans.yaml'), encoding='utf-8'))
clock = json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']
t0 = dt.datetime.fromisoformat(clock).replace(tzinfo=dt.timezone.utc)
iso = lambda t: t.strftime(op.ISO)
failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


S = '/subscriptions/00000000-0000-0000-0000-000000000009/resourcegroups/rg-mt2-devtest/providers/'
tags = {'owner_team': 'Mission Team 2', 'environment': 'devtest'}
discovered = [
    {'id': S + 'microsoft.storage/storageaccounts/stmt2scratch', 'name': 'stmt2scratch', 'type': 'microsoft.storage/storageaccounts', **tags},
    {'id': S + 'microsoft.compute/virtualmachines/vm-mt2-build', 'name': 'vm-mt2-build', 'type': 'microsoft.compute/virtualmachines', **tags},
    {'id': S + 'microsoft.sql/servers/sql-mt2-old', 'name': 'sql-mt2-old', 'type': 'microsoft.sql/servers', 'owner_team': 'Mission Team 3', 'environment': 'devtest'},
    {'id': S + 'microsoft.network/virtualnetworks/vnet-mt2-devtest', 'name': 'vnet-mt2-devtest', 'type': 'microsoft.network/virtualnetworks', **tags},
    {'id': S + 'microsoft.keyvault/vaults/kv-mt2-stray', 'name': 'kv-mt2-stray', 'type': 'microsoft.keyvault/vaults', **tags},
]
inventory = [dict({k.replace('_', '-'): v for k, v in r.items()}, status='in service') for r in discovered[:4]]
activity = [
    {'id': discovered[0]['id'], 'last_activity': iso(t0 - dt.timedelta(days=61))},
    {'id': discovered[1]['id'], 'last_activity': iso(t0 - dt.timedelta(days=2))},
    {'id': discovered[2]['id'], 'last_activity': iso(t0 - dt.timedelta(days=1))},
    {'id': discovered[4]['id'], 'last_activity': iso(t0 - dt.timedelta(days=1))},
]
lines, state, plan = op.run(reg, discovered, inventory, activity, [], {}, t0)
by = {l['name']: l for l in lines}
expect('a resource idle past the window is an orphan of its own team', by['stmt2scratch']['reasons'] == ['idle'] and by['stmt2scratch']['owner_team'] == 'Mission Team 2')
expect('a resource in use is not an orphan', 'vm-mt2-build' not in by)
expect('a team the tagging framework no longer lists makes an orphan, routed to the Platform Team', by['sql-mt2-old']['reasons'] == ['unowned'] and by['sql-mt2-old']['owner_team'] == 'Platform')
expect('a virtual network is never idle', 'vnet-mt2-devtest' not in by)
expect('a resource not yet recorded gets a week before it counts', 'kv-mt2-stray' not in by)
expect('each new orphan opens one Orphaned Resource request', sorted(p['asset'].rsplit('/', 1)[-1] for p in plan['open']) == ['sql-mt2-old', 'stmt2scratch'])
expect('the claim window is 14 days from first flagged', by['stmt2scratch']['claim_by'] == iso(t0 + dt.timedelta(days=reg['claim_days'])))
expect('no Decommissioning request inside the window', plan['decommission'] == [])

# A week later: the SQL server's team claims it, the storage account stays unclaimed.
t1 = t0 + dt.timedelta(days=7)
claims = [{'asset': discovered[2]['id'], 'team': 'Mission Team 2', 'reason': 'Holds the test data for the next increment', 'until': iso(t1 + dt.timedelta(days=90))}]
lines1, state1, plan1 = op.run(reg, discovered, inventory, activity, claims, state, t1)
by1 = {l['name']: l for l in lines1 if l['status'] != 'resolved'}
expect('an unrecorded resource after a week is an orphan', by1['kv-mt2-stray']['reasons'] == ['unrecorded'])
expect('a claim does not cover a team that no longer exists', by1['sql-mt2-old']['reasons'] == ['unowned'])
expect('an orphan already ticketed opens no second request', [p['asset'].rsplit('/', 1)[-1] for p in plan1['open']] == ['kv-mt2-stray'])

# Past the window: the storage account is still idle and unclaimed.
t2 = t0 + dt.timedelta(days=reg['claim_days'] + 1)
lines2, state2, plan2 = op.run(reg, discovered, inventory, activity, [], state1, t2)
by2 = {l['name']: l for l in lines2}
expect('an unclaimed orphan past its window is overdue', by2['stmt2scratch']['status'] == 'overdue')
expect('it gets one Decommissioning request', [p['asset'].rsplit('/', 1)[-1] for p in plan2['decommission']] == ['sql-mt2-old', 'stmt2scratch'])
lines3, state3, plan3 = op.run(reg, discovered, inventory, activity, [], state2, t2 + dt.timedelta(days=7))
expect('a Decommissioning request is opened only once', not any(p['asset'].endswith(('sql-mt2-old', 'stmt2scratch')) for p in plan3['decommission']))

# The storage account is retired and gone from discovery.
gone = [r for r in discovered if r['name'] != 'stmt2scratch']
inv_gone = [dict(r, status='retired') if r['name'] == 'stmt2scratch' else r for r in inventory]
lines4, state4, _ = op.run(reg, gone, inv_gone, activity, [], state3, t2 + dt.timedelta(days=14))
expect('a retired orphan is written once as resolved', any(l['status'] == 'resolved' and l['asset'].endswith('stmt2scratch') for l in lines4))
expect('and leaves the state', not any(k.endswith('stmt2scratch') for k in state4))
expect('a claim longer than the register allows is ignored',
       op.run(reg, discovered, inventory, activity, [dict(claims[0], asset=discovered[0]['id'], until=iso(t0 + dt.timedelta(days=400)))], {}, t0)[0][0]['status'] == 'open')

expect('claims are read from the service desk search response', op.claims_of({'issues': [{'fields': {'customfield_asset': '/x/a', 'customfield_owner_team': 'Data', 'customfield_claimed_until': '2099-01-01T00:00:00Z'}}, {'fields': {}}]})
       == [{'asset': '/x/a', 'team': 'Data', 'until': '2099-01-01T00:00:00Z'}])

if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print('every orphaned resource case held')
