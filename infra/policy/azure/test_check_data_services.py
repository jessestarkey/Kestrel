"""Prove check_data_services.py rejects a broken data service class register.

Each case edits a parsed copy of data-services.yaml, or adds a discovery export, writes it
to a temporary folder outside the repository, and expects the check to fail for its own
reason. Run from the repository root: python infra/policy/azure/test_check_data_services.py
"""
import json, os, shutil, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_data_services.py')
BASE = yaml.safe_load(open(os.path.join(HERE, 'data-services.yaml'), encoding='utf-8'))
DISCOVERED = os.path.join(INFRA, 'inventory', 'fixtures', 'discovered.json')
# The backup fixture holds a Redis cache, a service with no audit stream.
REDIS = os.path.join(INFRA, 'backup', 'fixtures', 'assets-export.json')


def typ(reg, cname, t):
    return next(x for x in reg['classes'][cname]['types'] if x['type'] == t)


def nosql_op(reg):
    typ(reg, 'nosql', 'microsoft.documentdb/databaseaccounts')['operations'].append('PartitionKeyStatistics')


def no_policy(reg):
    typ(reg, 'search-index', 'microsoft.search/searchservices')['definitions'] = []


def missing_def(reg):
    typ(reg, 'queue-stream', 'microsoft.servicebus/namespaces')['definitions'] = ['kestrel-log-servicebus-premium']


def unclassed(reg):
    reg['classes']['search-index']['instances'] = []


def twice(reg):
    reg['classes']['object']['instances'].append('report-index')


def unknown_instance(reg):
    reg['classes']['relational']['instances'].append('ledger-database')


def bad_module(reg):
    typ(reg, 'relational', 'microsoft.dbforpostgresql/flexibleservers')['module'] = 'private-dns/main.tf'


def no_route(reg):
    reg['classes']['nosql']['types'].append({'type': 'microsoft.documentdb/mongoclusters', 'definitions': ['kestrel-log-cosmosdb']})


def onprem(reg):
    reg['classes']['object']['on_premises'][0].pop('waits_on')
    reg['classes']['object']['on_premises'][0].pop('reaches')


def no_reason(reg):
    reg['no_audit_stream'][0]['compensating'] = ''


def tf_unclassed(reg):
    reg['classes']['secrets']['terraform'] = []


CASES = {
    'a NoSQL definition missing an operation log': (nosql_op, None, 'PartitionKeyStatistics operation log'),
    'a type with no policy-as-code': (no_policy, None, 'neither a logging definition'),
    'a definition outside the initiative': (missing_def, None, 'not a definition in the resource logging initiative'),
    'a managed service in no class': (unclassed, None, 'report-index: a managed service in no data service class'),
    'a service in two classes': (twice, None, 'is an instance of both'),
    'an instance the integration register lacks': (unknown_instance, None, 'ledger-database is not a service'),
    'a module that sets no audit': (bad_module, None, 'deploys no diagnostic setting'),
    'a type with no route to Splunk': (no_route, None, 'no entry in log-tables.yaml'),
    'an on-premises store with no path': (onprem, None, 'no audit record or no path'),
    'a service with no audit stream and no compensating record': (no_reason, None, 'name its compensating record'),
    'a vault root outside every class': (tf_unclassed, None, 'creates azurerm_key_vault, which is in no data service class'),
    'a discovered Redis cache': (None, REDIS, 'without an audit stream'),
}

tmp = tempfile.mkdtemp()
failed = []
try:
    path = os.path.join(tmp, 'data-services.yaml')

    def run(reg, export=None):
        yaml.safe_dump(reg, open(path, 'w', encoding='utf-8'), sort_keys=False)
        cmd = [sys.executable, CHECK, path] + ([DISCOVERED, export] if export else [])
        r = subprocess.run(cmd, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    code, out = run(json.loads(json.dumps(BASE)))
    if code:
        failed.append('the register: ' + out)
    for name, (edit, export, expect) in CASES.items():
        reg = json.loads(json.dumps(BASE))
        if edit:
            edit(reg)
        code, out = run(reg, export)
        if code == 0 or expect not in out:
            failed.append(f'{name}: expected a failure naming "{expect}", got: {out.strip()[:300]}')
        else:
            print(f'rejected: {name}')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit('\n'.join(failed))
print(f'The register passes, and {len(CASES)} broken copies are rejected')
