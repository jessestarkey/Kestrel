"""Prove the dangling DNS reconciler sorts each kind of record correctly. NE-3.5.3.

Run from the repository root: python infra/network/test_dangling_dns.py
"""
import datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dangling_dns import dangling  # noqa: E402

FIX = os.path.join(HERE, 'fixtures', 'dangling-dns')
load = lambda n: json.load(open(os.path.join(FIX, f'{n}.json'), encoding='utf-8'))
# A fixed date well inside the held record's window, so the result never depends on the clock.
DAY = datetime.date(2030, 1, 1)
found = {f['name']: f for f in dangling(load('records'), load('live'), load('held'), DAY)}
checks = {
    'a private record for a deleted endpoint is dangling': 'legacy-api.mt1-prod.kestrel.internal' in found,
    'a private record for a live endpoint is kept': 'portal-db.mt1-prod.kestrel.internal' not in found,
    'an alias to a deleted storage account is dangling': 'docs.kestrel.mil' in found and 'claim' in found['docs.kestrel.mil']['reason'],
    'an alias to a live provider name is kept': 'search.dc.kestrel.mil' not in found,
    'a public record at the access point is kept': 'portal.kestrel.mil' not in found,
    'a host record for a retired server is dangling': 'old-conv.dc.kestrel.mil' in found,
    'an alias chained to a dangling record is dangling': 'conv.dc.kestrel.mil' in found,
    'a record held for a resource being built is skipped': 'intake2.dc.kestrel.mil' not in found,
    'every finding routes to decommissioning governance': {f['route'] for f in found.values()} == {'DI-2.3'},
}
lapsed = {f['name'] for f in dangling(load('records'), load('live'), load('held'), datetime.date(2100, 1, 1))}
checks['a held record past its date is reported'] = 'intake2.dc.kestrel.mil' in lapsed
loop = [{'zone': 'z', 'name': 'a.z', 'type': 'CNAME', 'target': 'b.z'}, {'zone': 'z', 'name': 'b.z', 'type': 'CNAME', 'target': 'a.z'}]
checks['an alias loop ends without error'] = isinstance(dangling(loop, {}, [], DAY), list)
failed = [k for k, ok in checks.items() if not ok]
for k, ok in checks.items():
    print(f"{'pass' if ok else 'FAIL'}: {k}")
if failed:
    sys.exit(f'{len(failed)} dangling DNS cases failed')
print(f'{len(checks)} dangling DNS cases pass')
