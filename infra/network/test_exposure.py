"""Prove exposure.py sorts each finding into its class, due on its VPMP tier, and escalates
what is overdue.

The assets and incidents below are invented test inputs in the shapes classify() takes,
not exports from either service. Run from the repository root: python infra/network/test_exposure.py
"""
import datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from exposure import classify, exposure_events, load, overdue, ticket

surface, dns, ppsm = load('attack-surface.yaml'), load('dns.yaml'), load('ppsm.yaml')
tiers = load('tiers.yaml', os.path.join(HERE, '..', 'vpmp'))
today = dt.date(2028, 9, 1)
DOD = {'issuer': 'DoD Root CA 3', 'not_after': '2029-06-30'}
failed = []


def classes(assets=(), incidents=()):
    return sorted(f['class'] for f in classify(list(assets), list(incidents), surface, dns, ppsm, today))


CASES = {
    'a recorded name on the access point over 443': ([{'name': 'portal.kestrel.mil', 'address': '203.0.113.10', 'ports': [{'protocol': 'tcp', 'port': 443}], 'certificate': DOD}], [], []),
    'a name outside the public zone': ([{'name': 'staging.kestrel.mil', 'address': '203.0.113.10', 'ports': [], 'certificate': None}], [], ['unrecorded-asset']),
    'an address that is not the access point': ([{'name': None, 'address': '198.51.100.7', 'ports': [], 'certificate': None}], [], ['unrecorded-asset']),
    'SSH open on the access point': ([{'name': 'portal.kestrel.mil', 'address': '203.0.113.10', 'ports': [{'protocol': 'tcp', 'port': 22}], 'certificate': DOD}], [], ['unregistered-service']),
    'a certificate outside DoD PKI': ([{'name': 'portal.kestrel.mil', 'address': '203.0.113.10', 'ports': [], 'certificate': {'issuer': 'Some Public CA', 'not_after': '2029-06-30'}}], [], ['certificate']),
    'an expired DoD certificate': ([{'name': 'portal.kestrel.mil', 'address': '203.0.113.10', 'ports': [], 'certificate': {'issuer': 'DoD Root CA 3', 'not_after': '2028-08-01'}}], [], ['certificate']),
    'a leaked token': ([], [{'id': 101, 'kind': 'GitLab token', 'where': 'a public GitHub commit'}], ['leaked-credential']),
}
for name, (assets, incidents, want) in CASES.items():
    got = classes(assets, incidents)
    if got != want:
        failed.append(f'{name}: got {got}, wanted {want}')
    print(f"{'ok' if got == want else 'WRONG'}: {name}")

# The same finding twice has one key, so the job opens one ticket.
a = classify([], [{'id': 7}], surface, dns, ppsm, today)
b = classify([], [{'id': 7}], surface, dns, ppsm, today)
if a[0]['key'] != b[0]['key']:
    failed.append('a finding seen twice took two keys')

# A leaked credential is due in 3 days, tells the owner to revoke within a day, and goes to the Security Team.
t = ticket(a[0], tiers, surface, today)['fields']
if t['duedate'] != '2028-09-04' or '24 hours' not in t['description'] or t['components'] != [{'name': 'Security Team'}] or t['project'] != {'key': 'EXPO'}:
    failed.append(f'the leaked credential ticket is wrong: {t}')

# A leaked credential naming an account becomes one exposure record for identity threat
# detection, and one naming no account stays a ticket only. DE-1.8.4.
ev = exposure_events(classify([], [{'id': 8, 'account': 'JDoe@kestrel.mil'}, {'id': 9}], surface, dns, ppsm, today))
if [e['account'] for e in ev] != ['jdoe@kestrel.mil'] or ev[0]['event'] != 'credential_exposure':
    failed.append(f'the exposure records are wrong: {ev}')

# An unrecorded asset is due in 14 days.
u = classify([{'name': 'staging.kestrel.mil'}], [], surface, dns, ppsm, today)[0]
if ticket(u, tiers, surface, today)['fields']['duedate'] != '2028-09-15':
    failed.append('an unrecorded asset is not due in 14 days')

# Past due and not yet escalated is escalated once.
issues = [{'key': 'EXPO-1', 'fields': {'duedate': '2028-08-30', 'labels': []}},
          {'key': 'EXPO-2', 'fields': {'duedate': '2028-08-30', 'labels': ['exposure-overdue']}},
          {'key': 'EXPO-3', 'fields': {'duedate': '2028-09-02', 'labels': []}}]
if overdue(issues, surface, today) != ['EXPO-1']:
    failed.append('overdue escalation picked the wrong tickets')

if failed:
    sys.exit('\n'.join(failed))
print(f'{len(CASES)} findings classified, keys stable, due dates on their tiers, and overdue tickets escalated once')
