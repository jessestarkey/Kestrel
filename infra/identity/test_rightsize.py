"""Test rightsize.py's decisions against KESTREL's real inventory. ID-3.1.2 and ID-3.2.2.

Run from the repository root: python infra/identity/test_rightsize.py
"""
import datetime as dt, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rightsize import decide, grants

INV = yaml.safe_load(open(os.path.join(HERE, 'workloads.yaml'), encoding='utf-8'))
GOV = yaml.safe_load(open(os.path.join(HERE, 'npe-governance.yaml'), encoding='utf-8'))
AS_OF = dt.date(2028, 7, 18)
held = grants(INV, GOV)


def fresh():
    """Every grant used yesterday."""
    day = str(AS_OF - dt.timedelta(days=1))
    return {n: {'registered': '2027-06-01', 'last_used': {k: day for k in keys}} for n, (_, keys) in held.items()}


failures = []


def expect(name, usage, want):
    got = {(f['entity'], f['grant'], f['overdue']) for f in decide(INV, GOV, usage, AS_OF)}
    if got != want:
        failures.append(f'{name}: expected {sorted(want)}, got {sorted(got)}')


expect('every grant in use', fresh(), set())

u = fresh()
u['runner-ml']['last_used']['azure:ml-devtest/Contributor'] = str(AS_OF - dt.timedelta(days=100))
expect('a role idle past the window', u, {('runner-ml', 'azure:ml-devtest/Contributor', False)})

u = fresh()
u['runner-ml']['last_used']['azure:ml-devtest/Contributor'] = str(AS_OF - dt.timedelta(days=125))
expect('a finding past its due days', u, {('runner-ml', 'azure:ml-devtest/Contributor', True)})

u = fresh()
u['runner-landing-zone']['last_used']['vault:plat-prod/tofu-state-edge'] = '2027-01-01'
expect('an infrequent grant never proposed', u, set())

u = fresh()
del u['svc-keyfactor']['last_used']['directory:Request and Manage Certificates on the issuing authorities']
u['svc-keyfactor']['registered'] = str(AS_OF - dt.timedelta(days=10))
expect('a new grant with no use yet gets its window', u, set())

u = fresh()
del u['confluence-backup']
expect('an entity missing from the export', u,
       {('confluence-backup', 'vault:plat-prod/splunk-hec-backup-token', True), ('confluence-backup', 'backup:confluence-shared-home', True)})

if not any(k.startswith('directory:') for _, keys in held.values() for k in keys):
    failures.append('service account entitlements are not read')

if failures:
    sys.exit('\n'.join(failures))
print('7 right-sizing cases decided as expected')
