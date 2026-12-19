"""Prove api_discovery.py flags undeclared, retired, unknown, and unused routes, and nothing else.

Run from the repository root: python infra/inventory/test_api_discovery.py
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import api_discovery as D  # noqa: E402

INV = yaml.safe_load(open(os.path.join(HERE, 'apis.yaml'), encoding='utf-8'))
# One call to every declared, wildcard-free route, so a clean run raises nothing.
SAMPLE = {'{nation}': 'GBR', '{productId}': 'p-17', '{questionId}': 'q-9', '{model}': 'eoir-v3', '{draftId}': 'd-4'}


def fill(route):
    if route.startswith('/'):
        return 'POST', route
    m, p = route.split(' ', 1)
    for k, v in SAMPLE.items():
        p = p.replace(k, v)
    return ('GET' if m == 'ANY' else m), p.replace('*', 'x')


CLEAN = [{'source': 'mesh', 'host': e['hosts'][0], 'method': fill(r)[0], 'path': fill(r)[1], 'status': 200, 'calls': 5}
         for e in INV['apis'] for r in e['routes']]


def kinds(extra, base=CLEAN):
    return sorted(f['kind'] for f in D.compare(base + extra, INV))


def call(host, method, path, status=200):
    return [{'source': 'appgw', 'host': host, 'method': method, 'path': path, 'status': status, 'calls': 3}]


CASES = [
    ('every declared route in use raises nothing', kinds([]), []),
    ('an undeclared route on a known host is undocumented', kinds(call('assistant.kestrel.mil', 'GET', '/v1/admin/reindex')), ['undocumented']),
    ('a declared path with the wrong method is undocumented', kinds(call('partner-api.kestrel.mil', 'DELETE', '/partner/v1/nations/GBR/products/p-1')), ['undocumented']),
    ('a retired version still answering is flagged', kinds(call('assistant.kestrel.mil', 'POST', '/v0/questions')), ['retired-version']),
    ('a host nobody registered is flagged', kinds(call('newsvc.mt2-prod.az.kestrel.mil', 'GET', '/api')), ['unknown-host']),
    ('a refused route is not counted as answering', kinds(call('assistant.kestrel.mil', 'GET', '/v1/admin/reindex', 404)), []),
    ('an unauthorized call still shows the route answers', kinds(call('assistant.kestrel.mil', 'GET', '/v1/admin/reindex', 403)), ['undocumented']),
    ('a vendor prefix covers its product routes', kinds(call('confluence.kestrel.mil', 'GET', '/rest/api/content/123')), []),
    ('a gRPC method is matched by its full path', [f['kind'] for f in D.compare(
        [{'source': 'mesh', 'host': 'svc.ml-prod.az.kestrel.mil', 'method': 'POST', 'path': '/kestrel.detection.v1.Inference/Detect', 'status': 200, 'calls': 1}],
        {'apis': [{'id': 'g', 'hosts': ['svc.ml-prod.az.kestrel.mil'], 'routes': ['/kestrel.detection.v1.Inference/Detect'], 'owner': 'ML', 'observed_by': ['mesh']}]})], []),
    ('an unused declared route goes to its owner', [(f['kind'], f['owner']) for f in D.compare([c for c in CLEAN if c['path'] != '/v1/questions'], INV)], [('unused-route', 'Mission Team 1')]),
]
failed = [n for n, got, want in CASES if got != want]
for n, got, want in CASES:
    print(f"{'ok' if got == want else 'FAIL'}: {n}" + ('' if got == want else f' (got {got})'))
if failed:
    sys.exit(f'{len(failed)} cases failed')
print(f'{len(CASES)} cases passed')
