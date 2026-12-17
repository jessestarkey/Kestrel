"""Prove check_api_protection.py rejects broken API protection. NE-2.6.7 and NE-2.6.8.

Each case edits a copy of api-protection.yaml, or of the partner API's schema, and runs
the check on it. The policy templates are checked as they are.
Run from the repository root: python infra/network/test_check_api_protection.py
"""
import copy, os, shutil, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_api_protection.py')
BASE = yaml.safe_load(open(os.path.join(HERE, 'api-protection.yaml'), encoding='utf-8'))
SCHEMA = yaml.safe_load(open(os.path.join(HERE, 'apis', 'partner-products.openapi.yaml'), encoding='utf-8'))
GOOD = {'nation': 'GBR', 'fingerprint': 'A' * 40, 'anchor': 'dod-root-ca-3'}


def api(r): return r['apis']['partner-products']


REG = {
    'an API fronting an application that is not behind API Management': lambda r: api(r).update(application='confluence'),
    'report mode': lambda r: api(r).update(mode='report'),
    'a client limit above the edge limit': lambda r: api(r).update(calls_per_minute=900),
    'a body limit past the WAF': lambda r: api(r).update(max_body_bytes=10_000_000),
    'no owner parameter': lambda r: api(r).pop('owner_parameter'),
    'a missing schema': lambda r: api(r).update(schema='apis/missing.yaml'),
    'a nation by its name': lambda r: r.update(partners=[dict(GOOD, nation='Britain')]),
    'a short fingerprint': lambda r: r.update(partners=[dict(GOOD, fingerprint='ABC')]),
    'a fingerprint registered twice': lambda r: r.update(partners=[GOOD, dict(GOOD, nation='AUS')]),
    'an anchor the trust register does not hold': lambda r: r.update(partners=[dict(GOOD, anchor='made-up-ca')]),
    'the API left out': lambda r: r.update(apis={}),
}


def op(s, route, method):
    return s['paths'][route][method]


SCH = {
    'Swagger 2': lambda s: s.update(openapi='2.0'),
    'an operation with no ID': lambda s: op(s, '/nations/{nation}/products', 'get').pop('operationId'),
    'a method the WAF refuses': lambda s: s['paths']['/nations/{nation}/products'].update(delete={'operationId': 'x', 'responses': {}}),
    'an unbounded string parameter': lambda s: op(s, '/nations/{nation}/products', 'get')['parameters'][1].update(schema={'type': 'string', 'format': 'date'}),
    'an integer with no maximum': lambda s: op(s, '/nations/{nation}/products', 'get')['parameters'][2]['schema'].pop('maximum'),
    'a body that accepts extra fields': lambda s: s['components']['schemas']['Search'].update(additionalProperties=True),
    'a response object that accepts extra fields': lambda s: s['components']['schemas']['Product'].pop('additionalProperties'),
    'an unbounded body field': lambda s: s['components']['schemas']['Search']['properties']['terms'].pop('maxLength'),
    'a form body': lambda s: op(s, '/nations/{nation}/products/search', 'post')['requestBody']['content'].update({'application/x-www-form-urlencoded': {'schema': {'type': 'object', 'additionalProperties': False}}}),
    'a route without the nation': lambda s: s['paths'].update({'/products': s['paths'].pop('/nations/{nation}/products')}),
}

failures = []
with tempfile.TemporaryDirectory() as d:
    os.makedirs(os.path.join(d, 'apis'))
    for name, f in list(REG.items()) + list(SCH.items()):
        reg, sch = copy.deepcopy(BASE), copy.deepcopy(SCHEMA)
        (f(reg) if name in REG else f(sch))
        # The check reads a schema relative to its own directory, so a schema case points
        # the register at a copy under the network directory, removed afterwards.
        tmp_schema = None
        if name in SCH:
            tmp_schema = os.path.join(HERE, 'apis', 'test-case.openapi.yaml')
            yaml.safe_dump(sch, open(tmp_schema, 'w', encoding='utf-8'), sort_keys=False)
            api(reg)['schema'] = 'apis/test-case.openapi.yaml'
        p = os.path.join(d, 'reg.yaml')
        yaml.safe_dump(reg, open(p, 'w', encoding='utf-8'), sort_keys=False)
        try:
            r = subprocess.run([sys.executable, CHECK, p], capture_output=True, text=True)
        finally:
            if tmp_schema:
                os.remove(tmp_schema)
        if r.returncode == 0:
            failures.append(f'{name}: accepted')
        else:
            print(f'rejected {name}: {r.stderr.strip().splitlines()[0]}')
    p = os.path.join(d, 'good.yaml')
    reg = copy.deepcopy(BASE)
    reg['partners'] = [GOOD]
    yaml.safe_dump(reg, open(p, 'w', encoding='utf-8'), sort_keys=False)
    r = subprocess.run([sys.executable, CHECK, p], capture_output=True, text=True)
    if r.returncode:
        failures.append(f'a well-formed partner was rejected: {r.stderr.strip()}')
if failures:
    sys.exit('\n'.join(failures))
print(f'{len(REG) + len(SCH)} broken setups rejected, and a well-formed partner accepted')
