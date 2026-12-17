"""Prove check_private_endpoints.py rejects broken monitoring registers. NE-2.1.3.

Run from the repository root: python infra/network/test_check_private_endpoints.py
"""
import copy, os, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_private_endpoints.py')
BASE = yaml.safe_load(open(os.path.join(HERE, 'private-endpoints.yaml'), encoding='utf-8'))


def entry(reg, service):
    return next(e for e in reg['endpoints'] if e['service'] == service)


def drop(reg): reg['endpoints'] = [e for e in reg['endpoints'] if e['service'] != 'portal-database']
def extra(reg): reg['endpoints'].append({'service': 'app-gateway', 'fqdn': 'x.azure.us', 'zone': 'privatelink.azure-api.us', 'policy': None, 'why_no_policy': 'x'})
def twice(reg): reg['endpoints'].append(copy.deepcopy(entry(reg, 'report-index')))
def bad_zone(reg): entry(reg, 'report-index')['zone'] = 'privatelink.search.windows.net'
def bad_name(reg): entry(reg, 'evidence-repository')['fqdn'] = 'stkestrelevidenceva.blob.core.windows.net'
def no_policy(reg): entry(reg, 'evidence-repository').update(policy=None)
def foreign_policy(reg): entry(reg, 'evidence-repository')['policy'] = 'kestrel-made-up-policy'
def bad_delegate(reg): entry(reg, 'spoke-vaults')['delegated_to'] = 'nobody'
def wrong_host(reg): reg['job']['host_group'] = 'domain_controllers'
def wrong_file(reg): reg['job']['result_file'] = '/var/log/kestrel/other.json'
def wrong_type(reg): reg['job']['sourcetype'] = 'kestrel:endpoint:other'

CASES = {f.__name__: f for f in (drop, extra, twice, bad_zone, bad_name, no_policy, foreign_policy, bad_delegate, wrong_host, wrong_file, wrong_type)}
failures = []
with tempfile.TemporaryDirectory() as d:
    for name, f in CASES.items():
        reg = copy.deepcopy(BASE)
        f(reg)
        p = os.path.join(d, f'{name}.yaml')
        yaml.safe_dump(reg, open(p, 'w', encoding='utf-8'), sort_keys=False)
        r = subprocess.run([sys.executable, CHECK, p], capture_output=True, text=True)
        if r.returncode == 0:
            failures.append(f'{name}: accepted')
        else:
            print(f'rejected {name}: {r.stderr.strip().splitlines()[0]}')
    r = subprocess.run([sys.executable, CHECK], capture_output=True, text=True)
    if r.returncode != 0:
        failures.append(f'the real register failed: {r.stderr.strip()}')
if failures:
    sys.exit('\n'.join(failures))
print(f'{len(CASES)} broken registers rejected')
