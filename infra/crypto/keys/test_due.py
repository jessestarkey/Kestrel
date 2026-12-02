"""Test the key job's decisions on a notional set of vault readings.

Run from the repository root: python infra/crypto/keys/test_due.py
"""
import datetime as dt, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import due  # noqa: E402

register = yaml.safe_load(open(os.path.join(HERE, 'cmk-register.yaml'), encoding='utf-8'))
TODAY = dt.date(2027, 9, 10)
ok = {'expires': '2028-08-01', 'n': 'AAA'}

# Every key healthy in both vaults, then one case of each kind.
observed = {f'{v}/{k["name"]}': ok for k in register['keys'] for v in due.vaults(k['spoke'])}
observed['kv-kestrel-mt1-prod/cmk-data'] = {'expires': '2027-10-05', 'n': 'BBB'}
observed['kv-kdr-mt1-prod/cmk-data'] = {'expires': '2027-10-05', 'n': 'BBB'}
del observed['kv-kdr-ml-prod/aks-etcd']
del observed['kv-kestrel-mt2-prod/cmk-data']
del observed['kv-kdr-mt2-prod/cmk-data']
observed['kv-kdr-plat-prod/aks-disks'] = {'expires': '2028-08-01', 'n': 'ZZZ'}

got = {(a['spoke'], a['name']): a for a in due.compute(register, observed, TODAY)}
expected = {
    ('mt1-prod', 'cmk-data'): 'rotate',
    ('ml-prod', 'aks-etcd'): 'copy',
    ('mt2-prod', 'cmk-data'): 'new',
    ('plat-prod', 'aks-disks'): 'mismatch',
}
failed = [f'{k}: expected {v}, got {got.get(k, {}).get("action")}' for k, v in expected.items() if got.get(k, {}).get('action') != v]
if set(got) != set(expected):
    failed.append(f'unexpected actions for {sorted(set(got) - set(expected))}')
if got.get(('ml-prod', 'aks-etcd'), {}).get('to') != 'kv-kdr-ml-prod':
    failed.append('a copy must name the vault that lacks the key')
# A key well outside its notice period is left alone.
observed['kv-kestrel-mt1-prod/cmk-data'] = observed['kv-kdr-mt1-prod/cmk-data'] = {'expires': '2027-10-11', 'n': 'BBB'}
if any(a['spoke'] == 'mt1-prod' and a['name'] == 'cmk-data' for a in due.compute(register, observed, TODAY)):
    failed.append('a key 31 days from expiry was rotated early')
if failed:
    sys.exit('\n'.join(failed))
print(f'{len(expected) + 1} key job decisions correct')
