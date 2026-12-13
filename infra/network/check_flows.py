"""Check KESTREL's approved-flow baseline against the rule base and the CMP. NE-1.5.

The rules:
  (1) Every spoke the landing zone builds is mapped, every flow names subnets the spoke
      has, and every flow and app names the system description component it serves.
  (2) Every NSG rule traces to the platform's published needs, a flow between the
      spoke's subnets, or a rule base allow rule into the spoke.
  (3) An app reaches another segment only where a rule base allow rule from its spoke
      covers that destination, and reaches its own spoke's subnets only where a flow
      from the cluster's subnet allows it.
  (4) An app reaches another app only if that app admits it, and every namespace
      starts from the default-deny baseline.
  (5) No flow, app, or contract joins Mission Team 1 to Mission Team 2, and no
      dev/test app reaches a prod destination.
  (6) Every data center contract joins endpoint groups the segment plan has, and every
      data center segment another reaches has a contract for it.
  (7) CMP Section 8 points to this baseline.
  (8) Every vault is built by the key-vault module at the fixed endpoint address the rule
      base records, in an endpoint subnet. Each spoke's NSG admits a vault's address only
      from the subnets of its own spoke that reach its endpoints and from the rule base
      rules that name the vault, which are the key import host's and the PAWs' only, and
      denies every other source before any other rule can admit it. DA-3.11.1.

Run from the repository root: python infra/network/check_flows.py [flows] [nsg-rules]
"""
import glob, ipaddress, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
flows = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'flows.yaml'), encoding='utf-8'))
rb = yaml.safe_load(open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
segs = yaml.safe_load(open(os.path.join(HERE, 'segments.yaml'), encoding='utf-8'))['segments']
nsg = yaml.safe_load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'nsg-rules.yaml'), encoding='utf-8'))
sysdesc = open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read()
cmp_ = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read()
errors = []
net = ipaddress.ip_network


def tfvars():
    out = {}
    for f in glob.glob(os.path.join(ROOT, 'infra', 'landing-zone', 'spokes', '*.tfvars')):
        t = open(f, encoding='utf-8').read()
        name = re.search(r'^name\s*=\s*"([^"]+)"', t, re.M)
        block = re.search(r'^subnets = \{(.*?)^\}', t, re.M | re.S)
        if name and block:
            out[name.group(1)] = dict(re.findall(r'^\s*"?([\w-]+)"?\s*=\s*"([\d./]+)"', block.group(1), re.M))
    rk = os.path.join(ROOT, 'infra', 'landing-zone', 'recovery-keys', 'kestrel.auto.tfvars')
    pe = re.search(r'^private_endpoint_prefix\s*=\s*"([\d./]+)"', open(rk, encoding='utf-8').read(), re.M)
    out['recovery-keys'] = {'private-endpoints': pe.group(1)}
    return out


subnets = tfvars()
spokes = flows['spokes']
components = set(re.findall(r'^\| ([^|]+?) \|', sysdesc, re.M))


def vendor(name):
    return 'mt1' if 'mt1' in name else 'mt2' if 'mt2' in name else None


# (1) Mapping.
for s in sorted(set(subnets) - set(spokes)):
    errors.append(f'{s}: the landing zone builds this spoke but flows.yaml does not map it')
for s, cfg in spokes.items():
    have = set(subnets.get(s, {}))
    for f in cfg.get('internal', []):
        for n in f['from'] + [f['to']]:
            if n not in have:
                errors.append(f'{s}: {n} is not a subnet of this spoke')
        if f.get('serves') not in components:
            errors.append(f"{s}: internal flow to {f['to']} serves {f.get('serves')}, which the system description does not name")
    if cfg.get('application_gateway') and cfg['application_gateway'] not in have:
        errors.append(f'{s}: its Application Gateway subnet does not exist')
    for a in cfg.get('apps', []):
        if a.get('serves') not in components:
            errors.append(f"{s}/{a['name']}: serves {a.get('serves')}, which the system description does not name")
        if a.get('apps') is None and 'aks' not in have:
            errors.append(f"{s}/{a['name']}: the spoke has no cluster")

# (2) NSG rules trace.
allow_into = {(r['name'], s) for r in rb['rules'] if r['action'] == 'allow' for s in r['to']}
for s, rules in nsg.items():
    internal = len(spokes.get(s, {}).get('internal', []))
    for r in rules:
        n = r['name']
        if r['cites'] == 'platform':
            names = [p['name'] for k in flows['platform_rules'].values() for p in k]
            if not any(n.startswith(x + '-') for x in names):
                errors.append(f'{s}: NSG rule {n} claims a platform need flows.yaml does not list')
        elif n.startswith('internal-'):
            if int(n.split('-')[1]) > internal:
                errors.append(f'{s}: NSG rule {n} has no matching flow')
        elif n.startswith('fw-'):
            if not any((n[3:].startswith(rn + '-') and (rn, s) in allow_into) for rn, _ in allow_into):
                errors.append(f'{s}: NSG rule {n} traces to no rule base allow rule into this spoke')
        elif n.startswith('vault-'):
            pass
        else:
            errors.append(f'{s}: NSG rule {n} traces to nothing')
        if r['sources'] == ['*'] and r['cites'] != 'platform' and r.get('access', 'Allow') == 'Allow' \
                and not n.startswith('fw-inbound-to-the-edge'):
            errors.append(f'{s}: NSG rule {n} admits any source')


# (8) Vaults sit at their fixed endpoint addresses and admit only their own users.
VAULT_ADMIN_RULES = {'f42-key-import', 'f50-paw-vault-administration'}
vaults = {n: a for n, a in rb['addresses'].items() if n.startswith('kv-')}
seen = {}
for n, a in sorted(vaults.items()):
    vnet = ipaddress.ip_network(a)
    if vnet.num_addresses != 1:
        errors.append(f'{n}: a vault endpoint is one address, not {a}')
        continue
    if a in seen:
        errors.append(f'{n}: shares its address with {seen[a]}')
    seen[a] = n
    homes = [s for s, sub in subnets.items() if 'private-endpoints' in sub
             and vnet.subnet_of(ipaddress.ip_network(sub['private-endpoints']))]
    if not homes:
        errors.append(f'{n}: {a} is in no spoke\'s endpoint subnet')
        continue
    home = homes[0]
    pe = ipaddress.ip_network(subnets[home]['private-endpoints'])
    if int(vnet.network_address) - int(pe.network_address) < pe.num_addresses // 2:
        errors.append(f'{n}: {a} sits in the lower half of {pe}, where Azure allocates dynamic endpoints')
    rules = nsg.get(home, [])
    admit = next((r for r in rules if r['name'] == f'vault-{n}-admit-tcp'), None)
    deny = next((r for r in rules if r['name'] == f'vault-{n}-deny-any'), None)
    if not admit or not deny:
        errors.append(f'{home}: the NSG lacks an admit and a deny rule for {n}')
        continue
    if deny.get('access') != 'Deny' or deny['sources'] != ['*'] or deny['destinations'] != [a]:
        errors.append(f'{home}: vault-{n}-deny-any does not deny every source to {a}')
    if admit['priority'] >= deny['priority']:
        errors.append(f'{home}: {n} is denied before it is admitted')
    for r in rules:
        if r['name'].startswith(f'vault-{n}-'):
            continue
        covers = any(d == '*' or (d[0].isdigit() and vnet.subnet_of(ipaddress.ip_network(d))) for d in r['destinations'])
        if covers and r['priority'] < deny['priority']:
            errors.append(f'{home}: {r["name"]} can admit {n} before its deny rule')
    want = set()
    if n == f'kv-kestrel-{home}':
        for f in spokes.get(home, {}).get('internal', []):
            if f['to'] == 'private-endpoints' and 'ssl' in f['ports']:
                want |= {subnets[home][x] for x in f['from']}
    for r in rb['rules']:
        if r['action'] == 'allow' and n in r['destination']:
            if r['name'] not in VAULT_ADMIN_RULES:
                errors.append(f'{n}: rule base rule {r["name"]} reaches a vault, which only {sorted(VAULT_ADMIN_RULES)} may')
            want |= {rb['addresses'][x] for x in r['source'] if x in rb['addresses']}
    extra = sorted(set(admit['sources']) - want)
    if extra:
        errors.append(f'{home}: vault-{n}-admit-tcp admits {extra}, which neither its own spoke\'s endpoint flows nor a vault rule name')
for s in subnets:
    if s != 'recovery-keys' and f'kv-kestrel-{s}' not in vaults:
        errors.append(f'{s}: the rule base records no endpoint address for its vault')
lz = os.path.join(ROOT, 'infra', 'landing-zone')
for f in glob.glob(os.path.join(lz, '**', '*.tf'), recursive=True):
    if '.terraform' in f:
        continue
    t = open(f, encoding='utf-8').read()
    rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
    if 'resource "azurerm_key_vault" ' in t and not rel.endswith('modules/key-vault/main.tf'):
        errors.append(f'{rel}: builds a Key Vault outside the key-vault module')
    for m in re.finditer(r'module "(\w+)" \{(.*?)\n\}', t, re.S):
        if '../modules/key-vault' in m.group(2) and 'private_ip_address' not in m.group(2):
            errors.append(f'{rel}: module {m.group(1)} does not fix its vault endpoint\'s address')


def address(name, spoke):
    if name in subnets.get(spoke, {}):
        return net(subnets[spoke][name])
    if name in rb['addresses']:
        return net(rb['addresses'][name])
    return None


# (3) and (4) Apps.
for s, cfg in spokes.items():
    apps = {a['name']: a for a in cfg.get('apps', [])}
    internal = cfg.get('internal', [])
    for a in apps.values():
        for e in a.get('egress', []):
            if e['to'] in apps:
                if a['name'] not in apps[e['to']].get('ingress', []):
                    errors.append(f"{s}/{a['name']}: reaches {e['to']}, which does not admit it")
                continue
            dst = address(e['to'], s)
            if dst is None:
                errors.append(f"{s}/{a['name']}: {e['to']} is no subnet, app, or rule base address")
                continue
            if e['to'] in subnets.get(s, {}):
                if not any('aks' in f['from'] and f['to'] == e['to'] and set(e['ports']) <= set(f['ports']) for f in internal):
                    errors.append(f"{s}/{a['name']}: no flow lets the cluster reach {e['to']} on {e['ports']}")
                continue
            ok = False
            for r in rb['rules']:
                # A rule allows a port by its application, or by a kestrel- service of that name.
                named = set(r['applications']) | {x.removeprefix('kestrel-') for x in r.get('services') or []}
                if r['action'] != 'allow' or s not in r['from'] or not set(e['ports']) <= named:
                    continue
                srcs = [address(x, s) for x in r['source']]
                aks = net(subnets[s]['aks'])
                # A rule whose source is any admits every subnet of the spokes it names.
                if 'any' not in r['source'] and not any(x and aks.subnet_of(x) for x in srcs):
                    continue
                if any(address(d, s) and dst.subnet_of(address(d, s)) for d in r['destination']):
                    ok = True
            if not ok:
                errors.append(f"{s}/{a['name']}: no rule base allow rule lets this cluster reach {e['to']} on {e['ports']}")
        for src in a.get('ingress', []):
            if src != 'gateway' and src not in apps:
                errors.append(f"{s}/{a['name']}: admits {src}, which is not an app in this cluster")
        if a.get('manifest'):
            if not os.path.exists(os.path.join(ROOT, a['manifest'])):
                errors.append(f"{s}/{a['name']}: its manifest {a['manifest']} does not exist")
            continue
        path = os.path.join(ROOT, 'infra', 'kubernetes', 'namespaces', s, a['name'] + '.yaml')
        docs = list(yaml.safe_load_all(open(path, encoding='utf-8'))) if os.path.exists(path) else []
        names = [d['metadata']['name'] for d in docs if d and d.get('kind') == 'NetworkPolicy']
        if len(names) != len(set(names)):
            errors.append(f"{s}/{a['name']}: two of its network policies share a name")
        if not any(d and d.get('kind') == 'NetworkPolicy' and d['metadata']['name'] == 'default-deny'
                   and d['spec'].get('policyTypes') == ['Ingress', 'Egress'] and d['spec'].get('podSelector') == {} for d in docs):
            errors.append(f"{s}/{a['name']}: its namespace does not start from the default-deny baseline")

# (5) The vendor split and the dev/test to prod deny.
prod_ranges = [net(rb['addresses'][x]) for x, c in spokes.items() if c['environment'] == 'prod' and x in rb['addresses']]
for s, cfg in spokes.items():
    v = vendor(s)
    for a in cfg.get('apps', []):
        for e in a.get('egress', []):
            other = vendor(e['to'])
            if v and other and other != v:
                errors.append(f"{s}/{a['name']}: reaches {e['to']}, across the vendor split")
            dst = address(e['to'], s)
            if cfg['environment'] == 'devtest' and dst and e['to'] not in subnets.get(s, {}) and any(dst.subnet_of(p) or p.subnet_of(dst) for p in prod_ranges):
                errors.append(f"{s}/{a['name']}: a dev/test app reaches the prod destination {e['to']}")
for c in flows['datacenter']['contracts']:
    # Consumers of one contract never reach each other, so only provider-to-consumer pairs matter.
    pv = vendor(c['provider'])
    if pv and any(vendor(x) and vendor(x) != pv for x in c['consumers']):
        errors.append(f"contract {c['name']}: joins Mission Team 1 and Mission Team 2")

# (6) Data center contracts.
dc = {x['id']: x for x in segs if x['site'] == 'data_center'}
for c in flows['datacenter']['contracts']:
    for x in [c['provider']] + c['consumers']:
        if x not in dc:
            errors.append(f"contract {c['name']}: {x} is not a data center segment")
for x in dc.values():
    for src in x.get('reachable_from', []) or []:
        holder = 'dc-tier0' if src == 'privileged-access-platform' else src
        if holder in dc and not any(c['provider'] == x['id'] and holder in c['consumers'] for c in flows['datacenter']['contracts']):
            errors.append(f"{x['id']}: the segment plan lets {src} reach it, but no contract does")

# (7) The CMP.
if 'flows.yaml' not in cmp_[cmp_.find('## 8.'):cmp_.find('## 9.')]:
    errors.append('CMP Section 8 no longer points to flows.yaml')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
napps = sum(len(c.get('apps', [])) for c in spokes.values())
print(f"{len(spokes)} spokes and {napps} apps mapped, {sum(len(r) for r in nsg.values())} NSG rules traced, "
      f"{len(flows['datacenter']['contracts'])} data center contracts, no flow across the vendor split")
