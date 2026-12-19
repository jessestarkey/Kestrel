"""Check the data service class register. DE-2.2.5 to DE-2.2.7.

The rules, from data-services.yaml and the DE-2.2 design:
  (1) Every type in a class is deployed by definitions in the resource logging initiative,
      or by a module whose file deploys a diagnostic setting, and the log table map knows
      it. A NoSQL type's definition enables every operation category the class names.
  (2) Every managed service in the integration register is an instance of exactly one
      class, or listed as holding no data. Every instance is a service the register holds.
  (3) Every OpenTofu resource that creates a data service is of a class with policy-as-code
      or a module setting, and never of a type with no audit stream or not adopted.
  (4) Every resource in each discovery export whose provider holds data is of a classed
      type. A not-adopted type or one with no audit stream fails, so the quarterly
      enumeration surfaces it (DE-2.2.6).
  (5) Each on-premises service names its audit record and how it reaches Splunk, or what
      it waits on, and CMP Section 13 cites this register and every service with no
      audit stream.

Run from the repository root:
    python infra/policy/azure/check_data_services.py [register] [export.json ...]
With no exports, it reads the inventory's discovery fixture.
"""
import glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.dirname(INFRA)
args = sys.argv[1:]
REG = yaml.safe_load(open(args[0] if args else os.path.join(HERE, 'data-services.yaml'), encoding='utf-8'))
EXPORTS = args[1:] or [os.path.join(INFRA, 'inventory', 'fixtures', 'discovered.json')]
# The OpenTofu resource types that create a data-bearing service.
TF_DATA = re.compile(r'azurerm_(cosmosdb_account|redis_cache|managed_redis|mssql_server|mssql_database|mysql_flexible_server|'
                     r'postgresql_flexible_server|storage_account|key_vault|search_service|servicebus_namespace|eventhub_namespace|'
                     r'kusto_cluster|synapse_workspace|data_factory|databricks_workspace|machine_learning_workspace|cognitive_account|'
                     r'log_analytics_workspace)')
init = json.load(open(os.path.join(HERE, 'initiatives', 'kestrel-resource-logging.json'), encoding='utf-8'))
in_init = {r['policyDefinitionName'] for r in init['properties']['policyDefinitions']}
tables = yaml.safe_load(open(os.path.join(HERE, 'log-tables.yaml'), encoding='utf-8'))['types']
services = {s['id'] for s in yaml.safe_load(open(os.path.join(INFRA, 'network', 'service-integration.yaml'), encoding='utf-8'))['services']}
cmp_text = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read()
cmp13 = cmp_text.split('## 13. ', 1)[-1].split('\n## ', 1)[0]
errors = []


def definition(name):
    path = os.path.join(HERE, 'definitions', f'{name}.json')
    return json.load(open(path, encoding='utf-8'))['properties'] if os.path.exists(path) else None


classes = REG.get('classes') or {}
typed, tf_ok, module_only = {}, {}, set()
for cname, c in classes.items():
    # (1) Policy-as-code for every type.
    for t in c.get('types') or []:
        typed[t['type']] = cname
        defs, module = t.get('definitions') or [], t.get('module')
        if not defs and not module:
            errors.append(f"{cname}: {t['type']} has neither a logging definition nor a module that sets its audit")
        for d in defs:
            p = definition(d)
            if d not in in_init or p is None:
                errors.append(f"{cname}: {t['type']} names {d}, which is not a definition in the resource logging initiative")
                continue
            if t.get('operations'):
                res = p['policyRule']['then']['details'].get('deployment', {}).get('properties', {}).get('template', {}).get('resources', [])
                cats = {x.get('category') for r in res for x in r.get('properties', {}).get('logs', [])}
                for op in t['operations']:
                    if op not in cats:
                        errors.append(f"{cname}: {d} does not enable the {op} operation log, so a NoSQL request goes unrecorded")
        if module:
            path = os.path.join(INFRA, 'landing-zone', module)
            if not os.path.exists(path) or 'azurerm_monitor_diagnostic_setting' not in open(path, encoding='utf-8').read():
                errors.append(f"{cname}: {t['type']} relies on {module}, which deploys no diagnostic setting")
        if t['type'] not in tables and not t['type'].endswith('/storageaccounts'):
            errors.append(f"{cname}: {t['type']} has no entry in log-tables.yaml, so its records have no route to Splunk")
    for tf in c.get('terraform') or []:
        tf_ok[tf] = cname
        if all(not t.get('definitions') for t in c.get('types') or []):
            module_only.add(tf)
    if c.get('activity') not in ('DE-2.2.1', 'DE-2.2.2', 'DE-2.2.3', 'DE-2.2.4', 'DE-2.2.5', 'DE-2.2.6'):
        errors.append(f"{cname}: names {c.get('activity')}, which is not a Data Service Logging activity")
    # (5) On-premises services.
    for o in c.get('on_premises') or []:
        if not o.get('audit') or not (o.get('reaches') or o.get('waits_on')):
            errors.append(f"{cname}: on-premises {o.get('id')} names no audit record or no path to Splunk")

# (2) Instances against the integration register.
seen = {}
for cname, c in classes.items():
    for i in c.get('instances') or []:
        if i not in services:
            errors.append(f'{cname}: instance {i} is not a service in the integration register')
        if i in seen:
            errors.append(f'{i}: is an instance of both {seen[i]} and {cname}')
        seen[i] = cname
for s in sorted(services - set(seen) - set(REG.get('not_data_services') or [])):
    errors.append(f'{s}: a managed service in no data service class and not listed as holding no data')

barred = {x['type']: 'not adopted' for x in REG.get('not_adopted') or []}
barred.update({x['type']: 'without an audit stream' for x in REG.get('no_audit_stream') or []})
tf_barred = {tf: x['type'] for x in REG.get('no_audit_stream') or [] for tf in x.get('terraform') or []}
for x in REG.get('no_audit_stream') or []:
    if not x.get('why') or not x.get('compensating'):
        errors.append(f"{x['type']}: has no audit stream, so it must say why and name its compensating record")
if 'data-services.yaml' not in cmp13:
    errors.append('CMP Section 13 does not cite the data service class register')
if (REG.get('no_audit_stream') or []) and 'no audit stream' not in cmp13:
    errors.append('CMP Section 13 does not record the services with no audit stream')

# (3) OpenTofu resources that create data services.
for path in sorted(glob.glob(os.path.join(INFRA, 'landing-zone', '**', '*.tf'), recursive=True)):
    if '.terraform' in path:
        continue
    text = open(path, encoding='utf-8').read()
    for rtype in re.findall(r'^resource "(azurerm_\w+)"', text, re.M):
        where = os.path.relpath(path, INFRA).replace(os.sep, '/')
        if rtype in tf_barred:
            errors.append(f'{where}: creates {rtype}, a {tf_barred[rtype]} with no audit stream')
        elif TF_DATA.fullmatch(rtype) and rtype not in tf_ok:
            errors.append(f'{where}: creates {rtype}, which is in no data service class')
        elif rtype in module_only and 'azurerm_monitor_diagnostic_setting' not in text:
            errors.append(f'{where}: creates {rtype}, whose audit only its module sets, and deploys no diagnostic setting')

# (4) Discovery exports.
providers = tuple(p + '/' for p in REG.get('data_providers') or [])
counted = 0
for path in EXPORTS:
    rows = json.load(open(path, encoding='utf-8'))
    rows = rows if isinstance(rows, list) else rows.get('data') or []
    for r in rows:
        t = str(r.get('type', '')).lower()
        if not t.startswith(providers):
            continue
        counted += 1
        if t in barred:
            errors.append(f"{r.get('name')}: a {t} is {barred[t]}, so it holds data with no audit setting KESTREL deploys")
        elif t not in typed:
            errors.append(f"{r.get('name')}: {t} is in no data service class, so its audit is undecided")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(classes)} data service classes, {len(typed)} types each logged by policy-as-code or its module, '
      f'{len(seen)} managed services classed, {counted} discovered data resources classed')
