"""Test vendor_engagements.py: every reason ends an engagement, and an open, approved,
unexpired engagement is kept. ID-4.7.4.

Run from the repository root: python infra/identity/test_vendor_engagements.py
"""
import datetime as dt, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from vendor_engagements import ended

NOW = dt.datetime(2028, 3, 10, 12, 0)
OPEN = {'status_category': 'In Progress', 'window_end': '2028-03-12T18:00:00'}


def acct(**k):
    a = {'sam': 'kv-acme-1', 'case': 'VSA-2028-0001', 'expires': '2028-03-20T00:00:00'}
    a.update(k)
    return a


cases = [
    ('kept', [acct()], {'VSA-2028-0001': OPEN}, None, []),
    ('named by the service desk', [acct()], {'VSA-2028-0001': OPEN}, 'kv-acme-1', ['its case closed']),
    ('no case on the account', [acct(case=None)], {}, None, ['no open support case can be found for it']),
    ('case not found', [acct()], {}, None, ['no open support case can be found for it']),
    ('case closed', [acct()], {'VSA-2028-0001': {'status_category': 'Done', 'window_end': '2028-03-12T18:00:00'}}, None, ['its case is resolved or closed']),
    ('window ended', [acct()], {'VSA-2028-0001': {'status_category': 'In Progress', 'window_end': '2028-03-10T11:59:00'}}, None, ['its approved window has ended']),
    ('no window', [acct()], {'VSA-2028-0001': {'status_category': 'In Progress'}}, None, ['its approved window has ended']),
    ('account expired', [acct(expires='2028-03-10T12:00:00')], {'VSA-2028-0001': OPEN}, None, ['its account has expired']),
    ('no expiry', [acct(expires=None)], {'VSA-2028-0001': OPEN}, None, ['its account has expired']),
    ('jira form, open', [acct()], {'VSA-2028-0001': {'fields': {'status': {'statusCategory': {'key': 'indeterminate'}}, 'customfield_10412': '2028-03-12T18:00:00.000-0500'}}}, None, []),
    ('jira form, done', [acct()], {'VSA-2028-0001': {'fields': {'status': {'statusCategory': {'key': 'done'}}, 'customfield_10412': '2028-03-12T18:00:00.000-0500'}}}, None, ['its case is resolved or closed']),
    ('jira form, window ended in another zone', [acct()], {'VSA-2028-0001': {'fields': {'status': {'statusCategory': {'key': 'indeterminate'}}, 'customfield_10412': '2028-03-10T06:30:00.000-0500'}}}, None, ['its approved window has ended']),
    ('only the named account', [acct(), acct(sam='kv-acme-2')], {'VSA-2028-0001': OPEN}, 'kv-acme-2', ['its case closed']),
]
failed = 0
for name, accounts, cs, only, want in cases:
    got = [d['reason'] for d in ended(accounts, cs, NOW, only, 'customfield_10412')]
    if got != want:
        failed += 1
        print(f'FAILED {name}: {got} != {want}')

# The command line the playbook uses.
with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, 'in.json')
    with open(path, 'w', encoding='utf-8') as f:
        json.dump({'now': NOW.isoformat(), 'accounts': [acct()], 'cases': {}}, f)
    out = json.loads(subprocess.run([sys.executable, os.path.join(HERE, 'vendor_engagements.py'), path], capture_output=True, text=True, check=True).stdout)
    if [o['sam'] for o in out] != ['kv-acme-1']:
        failed += 1
        print(f'FAILED command line: {out}')

if failed:
    sys.exit(1)
print(f'{len(cases) + 1} cases, each ending or keeping an engagement as it should')
