"""Build the landing zone console page from KESTREL's infra/ code.

Reads the Azure Policy definitions and initiatives, the management root's assignments,
each spoke's values, the hub's values, the shared firewall rule base with the data
flows it cites, and the OPA plan tests, and embeds them in the page template
tools/site/landing-zone.html. Nothing here is deployed, so the page shows the code's
intended configuration rather than a live tenant.

Run from the repository root: python tools/site/landing_zone.py <out.html>
"""
import glob, json, os, re, sys
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1]
INFRA = os.path.join(ROOT, 'infra')

defs = []
for p in sorted(glob.glob(os.path.join(INFRA, 'policy', 'azure', 'definitions', '*.json'))):
    d = json.load(open(p, encoding='utf-8'))
    pr = d['properties']
    defs.append({'name': d['name'], 'display': pr['displayName'], 'desc': pr['description'], 'mode': pr['mode'],
                 'effect': pr['parameters']['effect']['defaultValue'], 'controls': pr['metadata'].get('nistControls', []),
                 'activity': pr['metadata'].get('saberActivity', ''), 'rule': pr['policyRule']})
inits = []
for p in sorted(glob.glob(os.path.join(INFRA, 'policy', 'azure', 'initiatives', '*.json'))):
    d = json.load(open(p, encoding='utf-8'))
    pr = d['properties']
    inits.append({'name': d['name'], 'display': pr['displayName'], 'desc': pr['description'],
                  'members': [x['policyDefinitionName'] for x in pr['policyDefinitions']],
                  'overrides': {x['policyDefinitionName']: list(x['parameters']) for x in pr['policyDefinitions'] if x['parameters']}})

# Assignments, as the management root declares them.
mtf = open(os.path.join(INFRA, 'landing-zone', 'management', 'main.tf'), encoding='utf-8').read()
assigns = [{'name': n, 'initiative': i} for n, i in re.findall(r'"([a-z0-9-]+)" = \{\s*initiative = "([a-z0-9-]+)"', mtf)]


def tfvars(path):
    t = open(path, encoding='utf-8').read()
    out = {'comment': (re.match(r'# (.+)', t) or [None, ''])[1]}
    for k in ('subscription_id', 'name', 'address_space', 'hub_firewall_ip', 'kubernetes_version'):
        m = re.search(rf'^{k}\s*=\s*"([^"]+)"', t, re.M)
        if m:
            out[k] = m.group(1)
    for block in ('subnets', 'tags'):
        m = re.search(rf'^{block}\s*=\s*\{{(.*?)^\}}', t, re.M | re.S)
        if m:
            out[block] = dict(re.findall(r'^\s*([a-z0-9-]+)\s*=\s*"([^"]+)"', m.group(1), re.M))
    m = re.search(r'^dns_servers\s*=\s*\[(.*?)\]', t, re.M)
    if m:
        out['dns'] = re.findall(r'"([^"]+)"', m.group(1))
    # The spoke's Key Vault keys and grants, one line each.
    out['keys'], out['grants'] = [], []
    for block, field in (('generated_keys', 'keys'), ('workload_grants', 'grants')):
        m = re.search(rf'^{block}\s*=\s*\{{(.*?)^\}}', t, re.M | re.S)
        if m:
            for name, body in re.findall(r'^\s*([a-z0-9-]+)\s*=\s*\{(.*?)\}\s*$', m.group(1), re.M):
                out[field].append({'name': name, **dict(re.findall(r'([a-z_]+)\s*=\s*"?([^",\]]+?)"?(?:,|\s*$)', body))})
    # The spoke's dedicated hosts and AKS clusters. DI-3.2.
    m = re.search(r'^host_groups\s*=\s*\{(.*?)^\}', t, re.M | re.S)
    out['host_groups'] = [{'name': n, 'fault_domains': int(fd)} for n, fd in
                          re.findall(r'^\s*([a-z0-9-]+)\s*=\s*\{\s*fault_domains\s*=\s*(\d+)', m.group(1), re.M)] if m else []
    m = re.search(r'^hosts\s*=\s*\{(.*?)^\}', t, re.M | re.S)
    out['hosts'] = [{'name': n, 'group': g, 'sku': k, 'fault_domain': int(fd)} for n, g, k, fd in
                    re.findall(r'^\s*([a-z0-9-]+)\s*=\s*\{\s*group\s*=\s*"([^"]+)",\s*sku\s*=\s*"([^"]+)",\s*fault_domain\s*=\s*(\d+)', m.group(1), re.M)] if m else []
    out['clusters'] = []
    m = re.search(r'^clusters\s*=\s*\{(.*?)^\}', t, re.M | re.S)
    if m:
        for name, body in re.findall(r'^  ([a-z0-9-]+) = \{(.*?)^  \}', m.group(1), re.M | re.S):
            sysp = re.search(r'system_pool\s*=\s*\{\s*vm_size\s*=\s*"([^"]+)",\s*node_count\s*=\s*(\d+)', body)
            pools = re.findall(r'([a-z0-9]+)\s*=\s*\{\s*vm_size\s*=\s*"([^"]+)",\s*min_count\s*=\s*(\d+),\s*max_count\s*=\s*(\d+)', body)
            day = re.search(r'maintenance_day\s*=\s*"([^"]+)"', body)
            out['clusters'].append({'name': name, 'system': {'vm_size': sysp.group(1), 'nodes': int(sysp.group(2))},
                                    'pools': [{'name': p, 'vm_size': v, 'min': int(a), 'max': int(b)} for p, v, a, b in pools],
                                    'maintenance_day': day.group(1) if day else 'Sunday'})
    return out


common = tfvars(os.path.join(INFRA, 'landing-zone', 'spokes', 'common.tfvars'))
order = ['dmz', 'vdi', 'plat-devtest', 'plat-prod', 'ml-devtest', 'ml-prod', 'mt1-devtest', 'mt1-prod', 'mt2-devtest', 'mt2-prod']
spokes = [tfvars(os.path.join(INFRA, 'landing-zone', 'spokes', f'{n}.tfvars')) for n in order]
# The recovery network in US Gov Arizona, built like a spoke inside Platform Prod's
# subscription, with its own root. It holds recovery data only.
recovery = tfvars(os.path.join(INFRA, 'landing-zone', 'recovery-keys', 'kestrel.auto.tfvars'))
rk = open(os.path.join(INFRA, 'landing-zone', 'recovery-keys', 'kestrel.auto.tfvars'), encoding='utf-8').read()
recovery.update(name='recovery-keys', subnets={'private-endpoints': re.search(r'^private_endpoint_prefix\s*=\s*"([^"]+)"', rk, re.M).group(1)},
                vaults=[f"kv-kdr-{n}" for n in order], backup_store='stkestrelbackupaz')

# Each registered workload identity's vault grants, which the spoke roots build from the
# workload register rather than the spoke files. DA-3.10.
register = yaml.safe_load(open(os.path.join(INFRA, 'identity', 'workloads.yaml'), encoding='utf-8'))['identities']
for s in spokes:
    for w in register:
        for g in w.get('vault_grants', []):
            if g['spoke'] == s.get('name'):
                s['grants'].append({'name': f"{w['name']}-{g['name']}", 'role': f"{g['role']} for {w['name']}",
                                    'object_kind': g['kind'], 'object_name': g['name']})

# Guardrail tests, read from the Rego test file.
rego = open(os.path.join(INFRA, 'policy', 'opa', 'plan_test.rego'), encoding='utf-8').read()
tests = []
for name, body in re.findall(r'^test_(\w+) if \{\n(.*?)^\}', rego, re.M | re.S):
    m = re.search(r'count\(deny\) (>|==) (\d+) with input as plan\("([a-z_]+)", (.+)\)\s*$', body.strip(), re.S)
    if m:
        op, n, rtype, vals = m.groups()
        vals = re.sub(r'\bgood_tags\b', '"<all eight required tags>"', vals)
        try:
            vals = json.loads(vals)
        except json.JSONDecodeError:
            vals = vals
        expect = 'Denied' if (op == '>' or int(n) > 0) else 'Allowed'
        tests.append({'name': name.replace('_', ' '), 'type': rtype, 'values': vals, 'expect': expect, 'action': 'create'})
    else:
        tests.append({'name': name.replace('_', ' '), 'type': 'azurerm_public_ip', 'values': {}, 'expect': 'Allowed', 'action': 'delete'})

# The cloud hub, from its values file.
hub_t = open(os.path.join(INFRA, 'landing-zone', 'hub', 'kestrel.auto.tfvars'), encoding='utf-8').read()
hub_v = lambda k: (re.search(rf'^{k}\s*=\s*"([^"]+)"', hub_t, re.M) or [None, ''])[1]
hub_subnets = dict(re.findall(r'^\s*([A-Za-z]+)\s*=\s*"([0-9./]+)"', re.search(r'^subnets\s*=\s*\{(.*?)^\}', hub_t, re.M | re.S).group(1), re.M))
hub = {'address_space': hub_v('address_space'), 'firewall': hub_v('firewall_ip'), 'size': hub_v('firewall_size'),
       'version': hub_v('vmseries_version'), 'subnets': hub_subnets}

# The shared rule base, with each cited flow's row from the system description.
rulebase = yaml.safe_load(open(os.path.join(INFRA, 'network', 'rulebase.yaml'), encoding='utf-8'))
flows = {}
for row in re.findall(r'^\| (F\d+) \|(.*)\|\s*$', open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read(), re.M):
    cells = [c.strip() for c in row[1].split('|')]
    flows[row[0]] = {'from': cells[0], 'to': cells[1], 'data': cells[2]}

# The sites beyond the cloud: their circuits and BGP sessions, and their segments.
hybrid = yaml.safe_load(open(os.path.join(INFRA, 'network', 'hybrid-connectivity.yaml'), encoding='utf-8'))
seg = yaml.safe_load(open(os.path.join(INFRA, 'network', 'segments.yaml'), encoding='utf-8'))
by_circuit = {s['circuit']: s for s in hybrid['bgp']['sessions']}
sites = {}
for key, label in (('data_center', 'Mission data center'), ('alternate_site', 'Alternate site')):
    circuits = [c for c in hybrid['circuits'] if c['site'] == key]
    sites[key] = {'label': label, 'range': hybrid['address_ranges'][key], 'circuits': circuits,
                  'sessions': [by_circuit[c['id']] for c in circuits if c['id'] in by_circuit],
                  'segments': [s for s in seg['segments'] if s['site'] == key]}
network = {'sites': sites, 'tunnel': hybrid['tunnel_profile'], 'roa': hybrid['bgp']['route_origin_authorization'],
           'high_risk': seg['high_risk_classes']}

# Private DNS: the private endpoint zones and each spoke's internal zone suffix.
dns_t = open(os.path.join(INFRA, 'landing-zone', 'private-dns', 'kestrel.auto.tfvars'), encoding='utf-8').read()
dns_vars = open(os.path.join(INFRA, 'landing-zone', 'private-dns', 'variables.tf'), encoding='utf-8').read()
dns = {'zones': re.findall(r'"(privatelink[^"]*|[a-z0-9]+\.privatelink[^"]*)"', re.search(r'private_endpoint_zones\s*=\s*\[(.*?)\]', dns_t, re.S).group(1)),
       'suffix': re.search(r'variable "internal_suffix".*?default\s*=\s*"([^"]+)"', dns_vars, re.S).group(1)}

# Managed services by spoke, and the DMZ edge's applications.
services = yaml.safe_load(open(os.path.join(INFRA, 'network', 'service-integration.yaml'), encoding='utf-8'))['services']
edge_t = open(os.path.join(INFRA, 'landing-zone', 'edge', 'kestrel.auto.tfvars'), encoding='utf-8').read()
edge = [dict(name=n, **dict(re.findall(r'([a-z_]+)\s*=\s*"?([^",}]+?)"?\s*(?:,|$)', body)))
        for n, body in re.findall(r'^\s*([a-z0-9-]+)\s*=\s*\{\s*(host.*?)\s*\}\s*$', re.search(r'^apps\s*=\s*\{(.*?)^\}', edge_t, re.M | re.S).group(1), re.M)]

# The directory and access views. DI-2.1, ID-1.5, ID-2.1, ID-2.5, ID-4.1 to ID-4.6, ID-1.7.
# Read from the identity registers, which the Entra root and the Ansible roles build from,
# and from the conditional access resources in the Entra root, expanded the way their
# for_each and count arguments expand them.
IDN = os.path.join(INFRA, 'identity')
reg = lambda f: yaml.safe_load(open(os.path.join(IDN, f), encoding='utf-8'))


def cites(f):
    """The SABER activities a register's opening comment names."""
    head = ' '.join(l[2:] for l in open(os.path.join(IDN, f), encoding='utf-8').read().split('\n')[:3] if l.startswith('# '))
    m = re.search(r'((?:ID|DI|NE|AP)-[\d.]+(?:(?:,| to| and|,? and) (?:ID|DI|NE|AP)-[\d.]+)*)', head)
    return m.group(1) if m else ''


auth, priv, roles_r = reg('authentication.yaml'), reg('privileged.yaml'), reg('roles.yaml')
adaptive, ents, bg, sess = reg('adaptive-access.yaml'), reg('entitlements.yaml'), reg('break-glass.yaml'), reg('sessions.yaml')
sso = reg('sso.yaml')
entra_vars = open(os.path.join(IDN, 'entra', 'kestrel.auto.tfvars'), encoding='utf-8').read()
units = [{'name': n, 'description': d, 'administered_by': a} for n, d, a in re.findall(
    r'^\s*"([^"]+)"\s*=\s*\{\s*description\s*=\s*"([^"]+)",\s*administered_by\s*=\s*"([^"]+)"', entra_vars, re.M)]
quarantine = re.search(r'resource "azurerm_management_group" "quarantine" \{.*?display_name\s*=\s*"([^"]+)"',
                       open(os.path.join(INFRA, 'landing-zone', 'management', 'quarantine.tf'), encoding='utf-8').read(), re.S).group(1)
directory = {
    'quarantine': quarantine,
    'surfaces': roles_r['surfaces'],
    'groups': [{k: g.get(k) for k in ('group', 'tier', 'team', 'jit', 'surfaces', 'scope', 'roles')} for g in roles_r['groups']],
    'unit_scoped_roles': [r.split('/', 1)[1] for r in roles_r['unit_scoped_roles']],
    'units': units,
    'tier_model': priv['tier_model'], 'admin_devices': {k: v['description'] for k, v in priv['admin_devices'].items()},
    'silos': priv['silos'],
    'cites': {'roles': cites('roles.yaml'), 'privileged': cites('privileged.yaml')},
}

# Conditional access: each resource, its comment, and what it grants, with one row per
# instance its for_each or count builds.
strength = {k: v['display_name'] for k, v in auth['strengths'].items()}
default_pop = next(x for x in auth['populations'] if not x.get('group'))
party_titles = dict(re.findall(r'^\s*"?([a-z-]+)"?\s*=\s*"([^"]+)"', re.search(
    r'party_titles = \{(.*?)\}', open(os.path.join(IDN, 'entra', 'adaptive-access.tf'), encoding='utf-8').read(), re.S).group(1), re.M))
sso_admins = [k for k, a in sso['applications'].items() if a.get('idp') == 'entra' and not sso['session_classes'][a['session']].get('shared_session', True)]
def target(body):
    """Who a policy's users block includes: every user, named sign-in groups, or a role."""
    m = re.search(r'users \{(.*?)\n    \}', body, re.S)
    u = m.group(1) if m else ''
    if re.search(r'included_users\s*=\s*\["All"\]', u):
        return 'Every user'
    groups = re.findall(r'sign_in_groups\["(\w+)"\]', u)
    if groups:
        return ', '.join(f'The {g} sign-in group' for g in groups)
    if 'included_roles' in u:
        return 'Holders of the administrative roles'
    if 'included_groups' in u:
        return 'The groups the resource names'
    return ''


policies = []
for f in sorted(glob.glob(os.path.join(IDN, 'entra', '*.tf'))):
    text = open(f, encoding='utf-8').read()
    for m in re.finditer(r'((?:^#[^\n]*\n)*)resource "azuread_conditional_access_policy" "(\w+)" \{\n(.*?)^\}', text, re.M | re.S):
        comment = ' '.join(l.lstrip('# ').strip() for l in m.group(1).splitlines())
        name, body = m.group(2), m.group(3)
        title = re.search(r'display_name\s*=\s*"([^"]+)"', body).group(1)
        if '"block"' in body:
            grant = 'Block'
        elif 'everyTime' in body:
            grant = 'Sign in again every time'
        elif 'sign_in_frequency_interval' in body or re.search(r'sign_in_frequency\s*=\s*1\b', body):
            grant = 'Sign in again hourly'
        elif 'authentication_strength_policy_id' in body:
            grant = 'Require the authentication strength'
        else:
            grant = (re.search(r'built_in_controls\s*=\s*\[([^\]]*)\]', body) or [None, 'Grant'])[1].replace('"', '')
        excludes_bg = 'break_glass' in body
        if name == 'default':
            rows = [(title.replace('${local.auth.strengths[local.default.strength].display_name}', strength[default_pop['strength']]), default_pop['who'])]
        elif name == 'population':
            rows = [(title.replace('${local.auth.strengths[each.value.strength].display_name}', strength[x['strength']]), x['who'])
                    for x in auth['populations'] if x.get('group')]
        elif name == 'party_egress':
            rows = [('KESTREL ' + party_titles[k], f"The {adaptive['parties'][k]['group']} sign-in group") for k in adaptive['parties'] if k in party_titles]
        elif name == 'admin_origin':
            rows = [(f'KESTREL {k} administrators only from {t["admin_device"]}',
                     f"The {t['account_group']} sign-in group, blocked from every device but {priv['admin_devices'][t['admin_device']]['description'][0].lower()}{priv['admin_devices'][t['admin_device']]['description'][1:]}")
                    for k, t in priv['tier_model'].items() if t['admin_device'] != 'none']
        elif name == 'block_device_code':
            rows = [(title, 'Every user')] if auth['risk'].get('block_device_code') else []
        elif name == 'admin_consoles':
            rows = [(title, ', '.join(sso_admins))] if sso_admins else []
        else:
            rows = [(title, target(body))]
        risk = re.search(r'(user|sign_in)_risk_levels\s*=\s*local\.auth\.risk\.(\w+)', body)
        levels = ', '.join(auth['risk'][risk.group(2)]) if risk else ''
        policies.append({'resource': f"{os.path.basename(f)}: {name}", 'comment': comment, 'grant': grant,
                         'excludes_break_glass': excludes_bg, 'risk': levels, 'instances': [{'name': a, 'who': b} for a, b in rows],
                         'note': '' if rows else 'Built only when its count is non-zero, and none is today.'})
access = {
    'strengths': auth['strengths'], 'populations': auth['populations'], 'sessions': sess['lifetimes'],
    'policies': policies, 'decisions': adaptive['decisions'],
    'pim': {'tiers': priv['tiers'], 'activation': priv['activation'], 'entra_groups': priv['entra_groups'], 'azure_roles': priv['azure_roles']},
    'two_person': priv['two_person'],
    'request': ents['request'], 'bundles': [{k: b.get(k) for k in ('id', 'role', 'team', 'group', 'grants', 'approver')} for b in ents['bundles']],
    'break_glass': [{'name': x['name'], 'phase': x.get('phase'), 'sealed_at': x.get('sealed_at', []),
                     'accounts': [{'id': a['id'], 'authenticator': a.get('authenticator', '')} for a in x.get('accounts', [])]} for x in bg['sets']],
    'break_glass_group': bg.get('cloud_group'), 'break_glass_test': bg.get('test_cadence'),
    'cites': {f: cites(f) for f in ('authentication.yaml', 'adaptive-access.yaml', 'privileged.yaml', 'entitlements.yaml', 'break-glass.yaml', 'sessions.yaml')},
}

data = {'definitions': defs, 'initiatives': inits, 'assignments': assigns, 'common': common, 'spokes': spokes, 'recovery': recovery, 'tests': tests,
        'hub': hub, 'rulebase': rulebase, 'flows': {f: flows[f] for r in rulebase['rules'] for f in r['flows'] if f in flows},
        'network': network, 'dns': dns, 'services': services, 'edge': edge,
        'directory': directory, 'access': access,
        'runners': yaml.safe_load(open(os.path.join(INFRA, 'pipeline', 'runners.yaml'), encoding='utf-8')),
        'cmk': yaml.safe_load(open(os.path.join(INFRA, 'crypto', 'keys', 'cmk-register.yaml'), encoding='utf-8'))}
blob = json.dumps(data, separators=(',', ':'), default=str).replace('</', '<\\/')
tpl = open(os.path.join(ROOT, 'tools', 'site', 'landing-zone.html'), encoding='utf-8').read()
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
open(OUT, 'w', encoding='utf-8', newline='\n').write(tpl.replace('/*__DATA__*/null', blob))
print(f"{len(units)} administrative units, {sum(len(x['instances']) for x in policies)} conditional access policies, {len(defs)} policies, {len(inits)} initiatives, {len(assigns)} assignments, {len(spokes)} spokes, {len(tests)} tests, {len(rulebase['rules'])} firewall rules")
