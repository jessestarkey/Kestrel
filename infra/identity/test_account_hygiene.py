"""Prove account_hygiene.py decides as AMP Section 4 and hygiene.yaml say.

Each case builds a small directory around a fixed date, so no case depends on the demo
clock, and checks one decision.
Run from the repository root: python infra/identity/test_account_hygiene.py
"""
import datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import account_hygiene as h  # noqa: E402

NOW = dt.datetime(2030, 6, 1, 7, 0)
D = h.REG['dormancy']


def ago(days):
    return (NOW - dt.timedelta(days=days)).isoformat()


def person(sam, dod, idle=1, **over):
    a = {'sam': sam, 'upn': f'{sam}@kestrel.mil', 'dod_id': dod, 'enabled': True, 'kind': 'person', 'tier': 'user',
         'created': ago(400), 'last_sign_in': ago(idle), 'given': sam, 'surname': 'Notional', 'email': f'{sam}@notional.mil'}
    a.update(over)
    return a


def epoch(iso):
    return str(int(dt.datetime.fromisoformat(iso).replace(tzinfo=dt.timezone.utc).timestamp())) if iso else ''


def run(accounts, ids=None, built=0.5, **over):
    """Run the decider with the lookup shaped as Splunk's json_rows export returns it."""
    rows = [[str(a['sam']).lower(), epoch(a.get('last_sign_in')), 'directory', epoch(ago(built))] for a in accounts]
    accounts = [{k: v for k, v in a.items() if k != 'last_sign_in'} for a in accounts]
    lookup = {'fields': ['account', 'last_sign_in', 'via', 'built'], 'rows': rows}
    data = {'now': NOW.isoformat(), 'lookup': lookup, 'accounts': accounts,
            'extract_ids': ids if ids is not None else [a['dod_id'] for a in accounts if a.get('dod_id')],
            'service_accounts': ['gmsa-adfs'], 'cloud_only': []}
    data.update(over)
    return h.decide(data)


crowd = [person(f'p{i}', f'10000000{i:02d}') for i in range(60)]
bg = h.break_glass_names()
CASES = [
    ('an active account is left alone', lambda: run([person('a', '1000000001')]) == {'disable': [], 'remove': [], 'tier0': [], 'duplicates': [], 'halt': []}),
    ('dormant past the disable threshold is disabled',
     lambda: run(crowd + [person('a', '1000000001', D['disable_days'])])['disable'][0]['sam'] == 'a'),
    ('one day short of it is not', lambda: not run(crowd + [person('a', '1000000001', D['disable_days'] - 1)])['disable']),
    ('dormant past the removal threshold is removed', lambda: run(crowd + [person('a', '1000000001', D['remove_days'], enabled=False)])['remove'][0]['sam'] == 'a'),
    ('a new account counts from its creation', lambda: not run(crowd + [person('a', '1000000001', 1, created=ago(3), last_sign_in=None)])['disable']),
    ('a break-glass account is never decided on',
     lambda: not any(r['sam'].lower() in bg for k in ('disable', 'remove') for r in run(crowd + [person(sorted(bg)[0], None, 400)])[k])),
    ('a canary account is never decided on, though it has no owner and never signs in',
     lambda: not any(r['sam'] in h.canary_names() for k in ('disable', 'remove') for r in run(crowd + [person(n, None, 400, kind='service') for n in sorted(h.canary_names())])[k])),
    ('an account no extract holds is disabled as orphaned',
     lambda: 'orphaned' in run(crowd + [person('a', '1000000099')], ids=[c['dod_id'] for c in crowd])['disable'][0]['reason']),
    ('an account with no DoD ID number is disabled as orphaned', lambda: 'no DoD ID' in run(crowd + [person('a', None)])['disable'][0]['reason']),
    ('a service account the inventory does not hold is disabled',
     lambda: 'non-person' in run(crowd + [person('svc-x', None, kind='service')])['disable'][0]['reason']),
    ('a held service account is left alone', lambda: not run(crowd + [person('gmsa-adfs', None, kind='service')])['disable']),
    ('a Tier 0 account becomes a task', lambda: run(crowd + [person('t0-a', '1000000001', 50, tier0=True)])['tier0'] == [{'sam': 't0-a', 'reason': 'dormant 50 days', 'action': 'disable'}]),
    ('a stale lookup halts the run', lambda: (lambda r: r['halt'] and not r['disable'])(run(crowd + [person('a', '1000000001', 50)], built=2))),
    ('a mass disable halts the run', lambda: (lambda r: r['halt'] and not r['disable'])(run([person(f'x{i}', f'20000000{i:02d}', 60) for i in range(10)]))),
    ('two accounts on one anchor in one tier are a candidate',
     lambda: run([person('a', '1000000001'), person('b', '1000000001')])['duplicates'] == [{'rule': 'same-anchor', 'accounts': ['a', 'b']}]),
    ('a standard and an administrative account are not',
     lambda: not run([person('a', '1000000001'), person('t1-a', '1000000001', tier='tier1')])['duplicates']),
    ('a cloud-only shadow is a candidate',
     lambda: run([person('a', '1000000001')], cloud_only=[{'userPrincipalName': 'a@kestrel.onmicrosoft.us', 'mail': 'A@notional.mil'}])['duplicates'][0]['rule'] == 'cloud-shadow'),
    ('an unanchored match is a candidate',
     lambda: (lambda r: r['duplicates'][0]['rule'] == 'unanchored-match')(run([person('a', '1000000001'), person('a2', None, given='a', email='a@notional.mil')]))),
]
failed = [name for name, ok in CASES if not ok()]
for name, _ in CASES:
    print(('WRONG ' if name in failed else 'ok ') + name)
if failed:
    sys.exit(f'{len(failed)} of {len(CASES)} cases failed')
print(f'All {len(CASES)} cases behaved as expected')
