"""Check that every Azure log KESTREL collects can reach Splunk. DE-2.2.8 and DE-2.3.5.

Each diagnostic setting the landing zone deploys, each one the logging policies deploy,
Entra ID's tenant setting, the subscription activity log setting, and traffic analytics
write to tables in the security workspace (log-tables.yaml says which). Every such table
must leave the workspace: either in the data export to Event Hubs, which cannot send
AzureDiagnostics, or through a query Splunk runs (infra/splunk/platform.yaml). Every
exported table must also have a source, so the export never promises data that is not
there. A type that offers resource-specific tables must use them.

Run from the repository root: python infra/policy/azure/check_log_routing.py [infra-dir]
"""
import glob, json, os, re, sys
import yaml

INFRA = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
POL = os.path.join(INFRA, 'policy', 'azure')
LZ = os.path.join(INFRA, 'landing-zone')
m = yaml.safe_load(open(os.path.join(POL, 'log-tables.yaml'), encoding='utf-8'))
errors, produced = [], {}  # table -> the settings that write it


def tables_for(where, rtype, dedicated, categories):
    """The tables a setting writes, from its type, mode, and categories ('*' for all)."""
    t = m['types'].get(rtype)
    if t is None:
        errors.append(f'{where}: no log table mapping for {rtype} in log-tables.yaml')
        return []
    if t['mode'] == 'azure_diagnostics' or (t['mode'] == 'dedicated' and not dedicated):
        if t['mode'] == 'dedicated':
            errors.append(f'{where}: {rtype} offers resource-specific tables but writes AzureDiagnostics')
        return ['AzureDiagnostics']
    tab = t['tables']
    if '*' in categories or 'all' in tab:
        return sorted(set(tab.values()))
    out = []
    for c in categories:
        if c not in tab:
            errors.append(f'{where}: category {c} of {rtype} has no table in log-tables.yaml')
        else:
            out.append(tab[c])
    return out


def add(where, tables):
    for t in tables:
        produced.setdefault(t, []).append(where)


# 1. Diagnostic settings the landing zone deploys.
for path in sorted(glob.glob(os.path.join(LZ, '**', '*.tf'), recursive=True)):
    if '.terraform' in path:
        continue
    text = open(path, encoding='utf-8').read()
    for mo in re.finditer(r'resource "azurerm_monitor_diagnostic_setting" "(\w+)" \{(.*?)\n\}', text, re.S):
        name, body = mo.group(1), mo.group(2)
        where = f'{os.path.relpath(path, INFRA)} {name}'
        target = re.search(r'target_resource_id\s*=\s*(.+)', body).group(1)
        rtype = next((v for k, v in m['targets'].items() if k in target), None)
        if rtype is None:
            errors.append(f'{where}: target {target.strip()} has no entry in log-tables.yaml targets')
            continue
        dedicated = re.search(r'log_analytics_destination_type\s*=\s*"Dedicated"', body) is not None
        cats = re.findall(r'\bcategory\s*=\s*"([^"]+)"', body) + ['*' for _ in re.findall(r'category_group\s*=', body)]
        add(where, tables_for(where, rtype, dedicated, cats))
    if 'azurerm_monitor_aad_diagnostic_setting' in text:
        tfvars = open(os.path.join(os.path.dirname(path), 'kestrel.auto.tfvars'), encoding='utf-8').read()
        cats = re.findall(r'"(\w+)"', re.search(r'entra_log_categories\s*=\s*\[(.*?)\]', tfvars, re.S).group(1))
        for c in cats:
            if c not in m['entra']:
                errors.append(f'Entra ID category {c} has no table in log-tables.yaml')
        add('Entra ID tenant setting', [m['entra'][c] for c in cats if c in m['entra']])
    if re.search(r'traffic_analytics\s*\{', text):
        add(f'{os.path.relpath(path, INFRA)} traffic analytics', m['traffic_analytics'])

# 2. Diagnostic settings the logging initiative's policies deploy or require.
init = json.load(open(os.path.join(POL, 'initiatives', 'kestrel-resource-logging.json'), encoding='utf-8'))
for ref in init['properties']['policyDefinitions']:
    name = ref['policyDefinitionName']
    d = json.load(open(os.path.join(POL, 'definitions', name + '.json'), encoding='utf-8'))['properties']
    rule, where = d['policyRule'], f'policy {name}'
    rtype = (re.search(r'"field": "type", "equals": "([^"]+)"', json.dumps(rule['if'])).group(1)).lower()
    if rtype == 'microsoft.resources/subscriptions':
        add(where, m['activity'])
        continue
    details = rule['then']['details']
    tmpl = details.get('deployment', {}).get('properties', {}).get('template', {})
    res = [r for r in tmpl.get('resources', []) if 'diagnosticsettings' in r.get('type', '').lower()]
    if res:
        props = res[0]['properties']
        dedicated = props.get('logAnalyticsDestinationType') == 'Dedicated'
        cats = [x['category'] for x in props.get('logs', []) if 'category' in x] or ['*']
    else:  # an audit-only definition: what its existence condition requires
        cond = json.dumps(details.get('existenceCondition', {}))
        dedicated = 'logAnalyticsDestinationType", "equals": "Dedicated"' in cond
        cats = re.findall(r'logs\[\*\]\.category", "equals": "([^"]+)"', cond) or ['*']
    add(where, tables_for(where, rtype, dedicated, cats))

# 2b. Container Insights, through the AKS module's data collection rule.
aks_vars = open(os.path.join(LZ, 'modules', 'aks', 'variables.tf'), encoding='utf-8').read()
block = re.search(r'variable "container_insights_streams" \{.*?default\s*=\s*\[(.*?)\]', aks_vars, re.S)
for st in re.findall(r'"([\w-]+)"', block.group(1)) if block else []:
    if st not in (m.get('container_insights') or {}):
        errors.append(f'Container Insights stream {st} has no table in log-tables.yaml')
    else:
        add('the AKS module\'s Container Insights rule', [m['container_insights'][st]])

# 3. How tables leave the workspace.
tfvars = open(os.path.join(LZ, 'logging', 'kestrel.auto.tfvars'), encoding='utf-8').read()
exported = re.findall(r'"(\w+)"', re.search(r'exported_tables\s*=\s*\[(.*?)\]', tfvars, re.S).group(1))
platform = yaml.safe_load(open(os.path.join(INFRA, 'splunk', 'platform.yaml'), encoding='utf-8'))
queried = [q['query'].split('|')[0].strip() for q in platform['cloud_inputs']['kql']]

for t in exported:
    if t in m['unexportable']:
        errors.append(f'exported table {t} is one data export cannot send')
    if t not in produced:
        errors.append(f'exported table {t} has no source, so the export promises data that never arrives')
for t, by in sorted(produced.items()):
    if t not in exported and t not in queried:
        errors.append(f'{t}, written by {by[0]}, neither leaves in the export nor is queried by Splunk')
    if t in m['unexportable'] and t not in queried:
        errors.append(f'{t} cannot be exported and Splunk does not query it')

if errors:
    sys.exit('Log routing:\n  ' + '\n  '.join(errors))
print(f'{len(produced)} workspace tables from {sum(len(v) for v in produced.values())} settings, '
      f'{len(exported)} exported to Event Hubs and {len(queried)} queried by Splunk, every one reaching Splunk')
