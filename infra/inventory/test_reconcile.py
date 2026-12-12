"""Prove the reconciler sorts each kind of asset correctly, on the notional sample exports.

Run from the repository root: python infra/inventory/test_reconcile.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from reconcile import reconcile  # noqa: E402

load = lambda n: json.load(open(os.path.join(HERE, 'fixtures', f'{n}.json'), encoding='utf-8'))
r = reconcile(load('discovered'), load('inventory'), load('subscriptions'))
checks = {
    'a newly built database is added': any(x.endswith('/sql-mt1-portal') for x in r['new']),
    'a vault whose mission criticality changed is updated': any(x.endswith('/kv-kestrel-mt1-prod') for x in r['changed']),
    'an unchanged network is left alone': not any(x.endswith('/vnet-mt1-prod') for x in r['new'] + r['changed']),
    'a machine no longer discovered is retired': any(x.endswith('/vm-mt1-legacy') for x in r['retired']),
    'a storage account missing tags is unmanaged': any(u['id'].endswith('/stmt1scratch') and set(u['missing']) == {'segment', 'classification', 'mission-criticality', 'recovery-objective', 'exposure', 'end-of-support'} for u in r['unmanaged']),
    'a subscription outside the management group is unsanctioned': r['unsanctioned'] == ['00000000-0000-0000-0000-0000000000ff'],
}
failed = [k for k, ok in checks.items() if not ok]
for k, ok in checks.items():
    print(f"{'pass' if ok else 'FAIL'}: {k}")
if failed:
    sys.exit(f'{len(failed)} reconciliation cases failed')
print(f'{len(checks)} reconciliation cases pass')
