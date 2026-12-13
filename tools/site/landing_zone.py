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

data = {'definitions': defs, 'initiatives': inits, 'assignments': assigns, 'common': common, 'spokes': spokes, 'recovery': recovery, 'tests': tests,
        'hub': hub, 'rulebase': rulebase, 'flows': {f: flows[f] for r in rulebase['rules'] for f in r['flows'] if f in flows},
        'network': network, 'dns': dns, 'services': services, 'edge': edge,
        'runners': yaml.safe_load(open(os.path.join(INFRA, 'pipeline', 'runners.yaml'), encoding='utf-8')),
        'cmk': yaml.safe_load(open(os.path.join(INFRA, 'crypto', 'keys', 'cmk-register.yaml'), encoding='utf-8'))}
blob = json.dumps(data, separators=(',', ':'), default=str).replace('</', '<\\/')
tpl = open(os.path.join(ROOT, 'tools', 'site', 'landing-zone.html'), encoding='utf-8').read()
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
open(OUT, 'w', encoding='utf-8', newline='\n').write(tpl.replace('/*__DATA__*/null', blob))
print(f"{len(defs)} policies, {len(inits)} initiatives, {len(assigns)} assignments, {len(spokes)} spokes, {len(tests)} tests, {len(rulebase['rules'])} firewall rules")
