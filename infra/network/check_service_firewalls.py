"""Check KESTREL's service native firewalls. NE-2.3.1 and NE-2.3.2.

The rules:
  (1) Every platform service resource in the OpenTofu code has an entry, and every
      entry's resource exists. Every private endpoint service in the service integration
      register has an entry, built or planned.
  (2) Each built service keeps public network access off. The one exception is an entry
      naming a board decision that infra/policy/exemptions.yaml records.
  (3) Each built service's own firewall denies by default, admits no IP range and no
      subnet, and lets no trusted Azure service past it, except under that exception.
      A Log Analytics workspace takes neither ingestion nor queries from the internet.
  (4) No firewall rule resource opens a service anywhere in the code.
  (5) Every admitted source is a subnet its own spoke has (or all of them), or a rule base address that
      an allow rule carries into the service's spoke for one of the flows named.

Run from the repository root:
  python infra/network/check_service_firewalls.py [register] [repository root]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:] + [None, None]
ROOT = args[1] or os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'service-firewalls.yaml'), encoding='utf-8'))
NET = os.path.join(ROOT, 'infra', 'network')
rb = yaml.safe_load(open(os.path.join(NET, 'rulebase.yaml'), encoding='utf-8'))
integration = yaml.safe_load(open(os.path.join(NET, 'service-integration.yaml'), encoding='utf-8'))
exemptions = {e['decision'] for e in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'policy', 'exemptions.yaml'), encoding='utf-8'))['exemptions']}
errors = []

# The resource types that carry a public endpoint and a firewall of their own, and the
# block that holds each firewall's rules.
FIREWALL = {
    'azurerm_storage_account': 'network_rules',
    'azurerm_key_vault': 'network_acls',
    'azurerm_eventhub_namespace': 'network_rulesets',
    'azurerm_servicebus_namespace': 'network_rule_set',
    'azurerm_cognitive_account': 'network_acls',
    'azurerm_container_registry': 'network_rule_set',
    'azurerm_postgresql_flexible_server': None,
    'azurerm_mssql_server': None,
    'azurerm_search_service': None,
    'azurerm_log_analytics_workspace': None,
}
OPENERS = ['azurerm_postgresql_flexible_server_firewall_rule', 'azurerm_mssql_firewall_rule',
           'azurerm_storage_account_network_rules', 'azurerm_key_vault_network_acls',
           'azurerm_eventhub_namespace_network_rule_set', 'azurerm_servicebus_namespace_network_rule_set',
           'azurerm_mssql_virtual_network_rule', 'azurerm_postgresql_virtual_network_rule']


def blocks(text):
    """Each resource block in a file, as (type, name, body)."""
    for m in re.finditer(r'^resource "([a-z0-9_]+)" "([a-z0-9_]+)" \{', text, re.M):
        depth, i = 1, m.end()
        while depth and i < len(text):
            depth += {'{': 1, '}': -1}.get(text[i], 0)
            i += 1
        yield m.group(1), m.group(2), text[m.end():i - 1]


code = {}
for d, _, files in os.walk(os.path.join(ROOT, 'infra')):
    if '.terraform' in d:
        continue
    for f in files:
        if f.endswith('.tf'):
            rel = os.path.relpath(d, ROOT).replace(os.sep, '/')
            for t, n, body in blocks(open(os.path.join(d, f), encoding='utf-8').read()):
                code[(rel, t, n)] = body
                if t in OPENERS:
                    errors.append(f'{rel}: {t}.{n} opens a service firewall')

# (1) Coverage both ways.
listed = {(s['resource']['root'], s['resource']['type'], s['resource']['name']): s for s in reg['services'] if 'resource' in s}
for key in code:
    if key[1] in FIREWALL and key not in listed:
        errors.append(f'{key[0]}: {key[1]}.{key[2]} has no entry in the service firewall register')
for key, s in listed.items():
    if key not in code:
        errors.append(f"{s['id']}: {key[1]}.{key[2]} is not in {key[0]}")
    if key[1] not in FIREWALL:
        errors.append(f"{s['id']}: {key[1]} is not a type the register covers")
covered = set()
for s in reg['services']:
    i = s.get('integration')
    covered |= set(i if isinstance(i, list) else [i] if i else [])
    if 'resource' not in s and 'planned' not in s:
        errors.append(f"{s['id']}: names neither its resource nor the phase it is planned for")
for x in integration['services']:
    if x['mode'] == 'private-endpoint' and x['id'] not in covered:
        errors.append(f"{x['id']}: a private endpoint service with no service firewall entry")


def attr(body, name):
    m = re.search(rf'^\s*{name}\s*=\s*(.+?)\s*$', body, re.M)
    return m.group(1) if m else None


def firewall_body(body, block):
    """The firewall's settings, whether written as a nested block or a list attribute."""
    m = re.search(rf'^\s*{block}\s*(=\s*\[\s*)?\{{(.*?)^\s*\}}', body, re.M | re.S)
    return m.group(2) if m else None


# (2) and (3) Each built service.
for key, s in listed.items():
    body = code.get(key)
    if body is None:
        continue
    exc = s.get('exception')
    if exc and exc not in exemptions:
        errors.append(f"{s['id']}: exception {exc} is not in infra/policy/exemptions.yaml")
    if key[1] == 'azurerm_log_analytics_workspace':
        for a in ('internet_ingestion_enabled', 'internet_query_enabled'):
            if attr(body, a) != 'false':
                errors.append(f"{s['id']}: {a} must be false")
        continue
    if attr(body, 'public_network_access_enabled') != 'false' and not exc:
        errors.append(f"{s['id']}: public network access must be disabled")
    block = FIREWALL[key[1]]
    if not block:
        continue
    fw = firewall_body(body, block)
    if fw is None:
        errors.append(f"{s['id']}: its firewall block is missing, and Azure then allows by default")
        continue
    if attr(fw, 'default_action') != '"Deny"':
        errors.append(f"{s['id']}: its firewall must deny by default")
    bypass = attr(fw, 'bypass') or ''
    trusted = 'AzureServices' in bypass or attr(fw, 'trusted_service_access_enabled') == 'true'
    if trusted and not (exc and s.get('trusted_services')):
        errors.append(f"{s['id']}: lets trusted Azure services past its firewall without a recorded exception")
    if key[1] != 'azurerm_eventhub_namespace' and not bypass:
        errors.append(f"{s['id']}: its firewall must state its bypass, since the default lets trusted services through")
    for a in ('ip_rules', 'virtual_network_subnet_ids', 'ip_rule', 'virtual_network_rule'):
        v = attr(fw, a)
        if v is not None and v != '[]':
            errors.append(f"{s['id']}: its firewall admits {a}, but no KESTREL service admits an IP range or subnet")
    if re.search(r'^\s*(ip_rule|virtual_network_rule)\s*\{', fw, re.M):
        errors.append(f"{s['id']}: its firewall admits an IP range or subnet")

# (5) Admitted sources.
SPOKES = os.path.join(ROOT, 'infra', 'landing-zone', 'spokes')


def subnets(spoke):
    path = os.path.join(SPOKES, f'{spoke}.tfvars')
    if not os.path.exists(path):
        return {'private-endpoints'}
    t = open(path, encoding='utf-8').read()
    return set(re.findall(r'^\s*([a-z0-9-]+)\s*=', re.search(r'^subnets\s*=\s*\{(.*?)^\}', t, re.M | re.S).group(1), re.M))


allows = [r for r in rb['rules'] if r['action'] == 'allow']
for s in reg['services']:
    sp = s['spoke']
    spokes = rb['zones']['spokes'] if sp == 'each' else sp if isinstance(sp, list) else [sp]
    for z in spokes:
        if z not in rb['zones']['spokes']:
            errors.append(f"{s['id']}: spoke {z} is not a rule base zone")
    for a in s.get('admits', []):
        if a['from'] == 'own-spoke':
            for z in spokes:
                for n in set(a['subnets']) - subnets(z) - {'all'}:
                    errors.append(f"{s['id']}: {z} has no subnet {n}")
            continue
        if a['from'] not in rb['addresses'] and a['from'] not in rb['zones']['spokes']:
            errors.append(f"{s['id']}: source {a['from']} is not a rule base address")
            continue
        if not a.get('flows'):
            errors.append(f"{s['id']}: source {a['from']} names no flows")
        for z in spokes:
            if not any(a['from'] in r['source'] and set(a.get('flows', [])) & set(r['flows']) and z in r['to'] for r in allows):
                errors.append(f"{s['id']}: no allow rule carries {a['from']} into {z} for {', '.join(a.get('flows', []))}")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
built = sum('resource' in s for s in reg['services'])
print(f"{built} built services deny by default behind private access, {len(reg['services']) - built} planned, "
      f"every admitted source traced to its spoke or the rule base")
