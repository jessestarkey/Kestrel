"""Prove personnel_sync.py makes each decision AMP Sections 1 and 4 require.

Each case builds a small notional extract and directory, runs the decider, and checks the
one decision the case is about.
Run from the repository root: python infra/identity/test_personnel_sync.py
"""
import copy, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from personnel_sync import decide

NOW = '2028-06-01T06:00:00'


def row(dod_id, **kw):
    r = {'dod_id': dod_id, 'surname': 'Notional', 'given': 'Person', 'team': 'Mission Team 1', 'affiliation': 'performer',
         'personnel_category': 'contractor', 'citizenship': 'USA', 'email': f'{dod_id}@performer.example',
         'state': 'active', 'separation_date': None}
    r.update(kw)
    return r


def account(dod_id, sam, **kw):
    a = {'sam': sam, 'dod_id': dod_id, 'enabled': True, 'tier0': False, 'source': 'performer', 'surname': 'Notional',
         'given': 'Person', 'team': 'Mission Team 1', 'affiliation': 'performer', 'personnel_category': 'contractor',
         'citizenship': 'USA', 'email': f'{dod_id}@performer.example'}
    a.update(kw)
    return a


# Twenty enabled performer accounts, all present in the extract, as the baseline.
IDS = [f'10000000{n:02d}' for n in range(20)]
BASE = {'now': NOW,
        'extracts': {'performer': {'kind': 'full', 'rows': [row(i) for i in IDS]}},
        'accounts': [account(i, f'p{n:02d}') for n, i in enumerate(IDS)]}


def run(change):
    data = copy.deepcopy(BASE)
    change(data)
    return decide(data)


def rows(d):
    return d['extracts']['performer']['rows']


failed = []
def expect(name, change, check):
    got = run(change)
    if check(got):
        print(f'ok {name}')
    else:
        failed.append(f'{name}: {got}')


expect('an unchanged directory changes nothing', lambda d: None,
       lambda o: not any(o.values()))
expect('a joiner is staged disabled with its marks', lambda d: rows(d).append(row('2000000001', surname='Vale', given='Ana')),
       lambda o: o['stage'] and o['stage'][0]['display_name'] == 'CTR Vale, Ana' and o['stage'][0]['affiliation'] == 'performer')
expect('a foreign national carries the code in the display name',
       lambda d: rows(d).append(row('2000000002', surname='Hale', given='Tom', citizenship='GBR')),
       lambda o: o['stage'] and o['stage'][0]['display_name'] == 'CTR GBR Hale, Tom')
expect('a separation disables at once', lambda d: rows(d)[0].update(state='separated', separation_date='2028-05-31'),
       lambda o: [x['sam'] for x in o['disable']] == ['p00'])
expect('a separation date already passed disables an active row', lambda d: rows(d)[1].update(separation_date='2028-05-30'),
       lambda o: [x['sam'] for x in o['disable']] == ['p01'])
expect('a future separation date waits', lambda d: rows(d)[1].update(separation_date='2028-07-01'),
       lambda o: not o['disable'])
expect('a departure also disables the Tier 0 account and flags it',
       lambda d: (d['accounts'].append(account(IDS[2], 't0-p02', tier0=True)), rows(d)[2].update(state='separated', separation_date='2028-05-31')),
       lambda o: {(x['sam'], x['tier0']) for x in o['disable']} == {('p02', False), ('t0-p02', True)})
expect('a person missing from the full extract is disabled', lambda d: rows(d).pop(3),
       lambda o: [x['sam'] for x in o['disable']] == ['p03'] and 'missing' in o['disable'][0]['reason'])
expect('a truncated extract halts instead of disabling', lambda d: d['extracts']['performer'].update(rows=rows(d)[:5]),
       lambda o: not o['disable'] and o['halt'] and o['halt'][0]['absent'] == 15)
expect('a halted source still acts on an explicit separation',
       lambda d: d['extracts']['performer'].update(rows=rows(d)[:4] + [row(IDS[4], state='separated', separation_date='2028-05-31')]),
       lambda o: o['halt'] and [x['sam'] for x in o['disable']] == ['p04'])
expect('an event extract never reads absence as departure',
       lambda d: d['extracts']['performer'].update(kind='event', rows=[row(IDS[5], state='separated', separation_date='2028-06-01')]),
       lambda o: [x['sam'] for x in o['disable']] == ['p05'])
expect('a name change updates and flags re-proofing', lambda d: rows(d)[6].update(surname='Renamed'),
       lambda o: o['update'] and o['reproof'] and 'surname' in o['reproof'][0]['reason'])
expect('a citizenship change flags re-proofing', lambda d: rows(d)[7].update(citizenship='CAN'),
       lambda o: o['reproof'] and o['update'][0]['set']['display_name'] == 'CTR CAN Notional, Person')
expect('a team change updates without re-proofing', lambda d: rows(d)[8].update(team='Data Team'),
       lambda o: o['update'] and o['update'][0]['set']['team'] == 'Data Team' and not o['reproof'])
expect('a return after more than twelve months flags re-proofing',
       lambda d: d['accounts'][9].update(enabled=False, disabled_on='2027-04-15'),
       lambda o: o['reproof'] and 'months' in o['reproof'][0]['reason'])
expect('a return within twelve months needs no re-proofing',
       lambda d: d['accounts'][9].update(enabled=False, disabled_on='2028-01-15'),
       lambda o: not o['reproof'])
expect('a malformed DoD ID is reported, not staged', lambda d: rows(d).append(row('12345')),
       lambda o: o['invalid'] and not o['stage'])
expect('a malformed row is not read as an absence', lambda d: rows(d)[10].update(team='Nowhere'),
       lambda o: o['invalid'] and not o['disable'])
expect('a feed sending another organization\'s people is refused', lambda d: rows(d).append(row('2000000003', affiliation='government')),
       lambda o: o['invalid'] and not o['stage'])
expect('an unknown category is refused', lambda d: rows(d).append(row('2000000004', personnel_category='intern')),
       lambda o: o['invalid'] and not o['stage'])
expect('an unregistered feed is refused', lambda d: d['extracts'].update(other={'kind': 'full', 'rows': []}),
       lambda o: o['invalid'] and o['invalid'][0]['source'] == 'other')

if failed:
    print('\n'.join(failed))
    sys.exit(1)
print('personnel_sync.py made every expected decision')
