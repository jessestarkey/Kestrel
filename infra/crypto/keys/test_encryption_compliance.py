"""Test the at-rest key comparison on a notional Resource Graph export.

The export holds resources that are right, and one of each kind of finding.
Run from the repository root: python infra/crypto/keys/test_encryption_compliance.py
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import encryption_compliance as ec  # noqa: E402

rows = json.load(open(os.path.join(HERE, 'fixtures', 'encryption-export.json'), encoding='utf-8'))
register = yaml.safe_load(open(os.path.join(HERE, 'cmk-register.yaml'), encoding='utf-8'))
got = {f['id'].rsplit('/', 1)[1]: f['finding'] for f in ec.check(rows, register, ec.subscriptions())}
expected = {
    'stmt1scratch': 'encrypted under platform keys',
    'mlw-training': 'not kv-kestrel-ml-devtest/cmk-data',
    'vm-vdi-build-osdisk': 'not kv-kestrel-vdi/desktop-disks',
    'stmt1devtest': 'no cmk-data key for mt1-devtest',
}
failed = [f'{n}: expected a finding containing {w!r}, got {got.get(n)!r}' for n, w in expected.items() if w not in (got.get(n) or '')]
extra = sorted(set(got) - set(expected))
if extra:
    failed.append(f'unexpected findings for {extra}: a correct key, a node disk, a hub disk, or a recovery-region cluster was flagged')
# A spoke ownership.yaml opens to platform keys loses only its platform-key finding.
opened = {f['id'].rsplit('/', 1)[1] for f in ec.check(rows, register, ec.subscriptions(), platform={'mt1-prod'})}
if 'stmt1scratch' in opened or 'mlw-training' not in opened:
    failed.append('a spoke opened to platform keys still reported its platform-keyed store, or lost another finding')
if ec.platform_spokes():
    failed.append('ownership.yaml opens no spoke to platform keys today')
if failed:
    sys.exit('\n'.join(failed))
print(f'{len(rows)} resources compared, {len(expected)} findings as expected and {len(rows) - len(expected)} resources passed')
