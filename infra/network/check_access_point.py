"""Check KESTREL's designated access point register. NE-2.13.1 to NE-2.13.4.

The rules, from the NE-2.13 design and CMP Section 10:
  (1) Every flow the system description marks as crossing the authorization boundary is
      assigned an interface or exempted, and its protection names that interface.
  (2) Every rule base rule to or from the outside leaves from a zone behind an interface,
      so no site or segment reaches the outside on its own.
  (3) The spoke module routes everything through the hub firewalls with learned routes
      ignored, every subnet turns default outbound access off, and no root builds a
      public path. A public network setting is allowed only under a registered exemption.
  (4) Both deny policies exist with Deny as their default and sit in the IL5 initiative.
  (5) The boundary stack's registers exist, inbound and outbound paths block, and the
      telemetry rule and the CSSP forward exist.
  (6) A rule carrying an administrative application starts at a management source, or
      is a listed exception, and management interfaces accept only the session hosts.
  (7) The registration covers exactly the addresses the entry rule exposes, on the
      applications it allows, and each is in the PPSM baseline for that rule.

Run from the repository root: python infra/network/check_access_point.py [access-point.yaml]
"""
import glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'access-point.yaml'), encoding='utf-8'))
rb = yaml.safe_load(read('infra', 'network', 'rulebase.yaml'))
rules = {r['name']: r for r in rb['rules']}
errors = []

# (1) Boundary flows.
table = read('docs', '01-system-description.md')
boundary = {}
for m in re.finditer(r'^\| (F\d+) \|[^|]*\|[^|]*\|[^|]*\| ([^|]*) \| ([^|]*) \|', table, re.M):
    if re.search(r'authorization boundary|internet|external', m.group(2), re.I):
        boundary[m.group(1)] = m.group(3)
assigned = reg['boundary_flows']
exempt = {x['flow'] for x in reg.get('exempt', [])}
for f in sorted(set(boundary) - set(assigned) - exempt):
    errors.append(f'{f}: crosses the authorization boundary but has no interface or exemption')
for f, i in assigned.items():
    if f not in boundary:
        errors.append(f'{f}: is not a boundary flow in the system description')
    elif i not in reg['interfaces']:
        errors.append(f'{f}: interface {i} is not defined')
    elif reg['interfaces'][i]['phrase'].lower() not in boundary[f].lower():
        errors.append(f"{f}: its protection does not name the {reg['interfaces'][i]['phrase']}")

# (2) Outside rules leave only from behind an interface.
behind = {z for i in reg['interfaces'].values() for z in i['zones']}
for r in rb['rules']:
    if r['action'] != 'allow':
        continue
    for a, b in ((r['from'], r['to']), (r['to'], r['from'])):
        if 'outside' in a:
            for z in set(b) - behind:
                errors.append(f"{r['name']}: zone {z} reaches the outside but sits behind no managed interface")

# (3) Routing and public paths.
rt = reg['routing']
module = read(*rt['spoke_module'].split('/'))
for need in rt['spoke_module_must_hold']:
    if need not in module:
        errors.append(f"{rt['spoke_module']}: does not hold {need!r}")
exemptions = yaml.safe_load(read('infra', 'policy', 'exemptions.yaml'))['exemptions']
decisions = {x['decision'] for x in exemptions}
for tf in glob.glob(os.path.join(ROOT, 'infra', '**', '*.tf'), recursive=True):
    where = os.path.relpath(tf, ROOT).replace(os.sep, '/')
    lines = open(tf, encoding='utf-8').read().splitlines()
    text = '\n'.join(lines)
    for res in rt['refused_resources']:
        if f'resource "{res}"' in text:
            errors.append(f'{where}: builds {res}, a public path around the access point')
    for m in re.finditer(r'resource "azurerm_subnet" "\w+" \{(.*?)^\}', text, re.M | re.S):
        if not re.search(rf"{rt['subnets_must_hold']}\s*=\s*false", m.group(1)):
            errors.append(f'{where}: a subnet leaves default outbound access on')
    for n, line in enumerate(lines):
        for arg in rt['refused_arguments']:
            pattern = r'\s*=\s*'.join(re.escape(part) for part in arg.split(' = '))
            if re.search(rf'^\s*{pattern}', line):
                near = ' '.join(lines[max(0, n - 2):n + 3])
                if not any(d in near for d in decisions):
                    errors.append(f'{where}:{n + 1}: sets {arg.split()[0]} without a registered policy exemption')

# (4) The deny policies.
init = json.loads(read('infra', 'policy', 'azure', 'initiatives', f"{rt['initiative']}.json"))
in_init = {d['policyDefinitionName'] for d in init['properties']['policyDefinitions']}
for name in rt['policies']:
    path = os.path.join(ROOT, 'infra', 'policy', 'azure', 'definitions', f'{name}.json')
    if not os.path.exists(path):
        errors.append(f'{name}: the policy definition does not exist')
        continue
    p = json.load(open(path, encoding='utf-8'))['properties']
    if p['parameters'].get('effect', {}).get('defaultValue') != 'Deny':
        errors.append(f'{name}: must deny by default')
    if name not in in_init:
        errors.append(f"{name}: is not in the {rt['initiative']} initiative")

# (5) The boundary stack.
tp = yaml.safe_load(read('infra', 'network', 'threat-prevention.yaml'))
for direction, layers in reg['stack'].items():
    for layer in layers:
        ref = layer.get('register') or layer.get('app')
        if ref and not os.path.exists(os.path.join(ROOT, *ref.split('/'))):
            errors.append(f"stack: {layer.get('layer') or layer.get('to')}: {ref} does not exist")
        if layer.get('rule') and layer['rule'] not in rules:
            errors.append(f"stack: telemetry rule {layer['rule']} is not in the rule base")
        if layer.get('mode') and tp['modes'].get(direction, {}).get('mode') != layer['mode']:
            errors.append(f'stack: {direction} paths do not {layer["mode"]} in threat-prevention.yaml')
if not rb.get('url_filtering', {}).get('block'):
    errors.append('stack: the rule base blocks no URL categories')

# (6) The management path.
mg = reg['management']
excepted = {x['rule'] for x in mg['exceptions']}
for r in rb['rules']:
    if r['action'] != 'allow' or not set(mg['admin_applications']) & set(r['applications']):
        continue
    if r['name'] in excepted:
        continue
    if not set(r['source']) <= set(mg['sources']):
        errors.append(f"{r['name']}: carries an administrative application from a source off the management path")
for x in excepted - set(rules):
    errors.append(f'management: exception {x} is not in the rule base')
devices = yaml.safe_load(read('infra', 'network', 'device-baselines.yaml'))
admin = {s['address'] for s in devices['management_plane']['admin_sources']}
psm = {rb['addresses'][s] for s in mg['sources'] if s.endswith('psm')}
if admin != psm:
    errors.append(f'management: device management interfaces admit {sorted(admin)}, not the session hosts {sorted(psm)}')
if 'admin_devices' not in read(*mg['device_filter'].split('/')):
    errors.append('management: the administrative device filter is missing')

# (7) The registration.
rg = reg['registration']
inbound = [r for r in rb['rules'] if r['action'] == 'allow' and 'outside' in r['from']]
exposed = sorted({d for r in inbound for d in r['destination']})
if exposed != sorted(rg['exposed']):
    errors.append(f"registration: covers {sorted(rg['exposed'])}, but the rule base exposes {exposed}")
apps = sorted({a for r in inbound for a in r['applications']})
if apps != sorted(rg['exposed_applications']):
    errors.append(f"registration: covers {rg['exposed_applications']}, but the rule base exposes {apps}")
ppsm = yaml.safe_load(read('infra', 'network', 'ppsm.yaml'))['entries']
for r in inbound:
    for a in r['applications']:
        if not any(r['name'] in e.get('rules', []) and a in e.get('applications', []) and e['direction'] == 'inbound' for e in ppsm):
            errors.append(f"registration: {r['name']} allows {a} inbound with no PPSM entry")
if rg['status'] != 'approved':
    errors.append('registration: the enclave accepts traffic only once the connection is approved')
if not rg.get('update_on'):
    errors.append('registration: must name the changes that update it')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(assigned)} boundary flows on {len(reg['interfaces'])} managed interfaces, no public path in any root, "
      f"{len(rt['policies'])} deny policies, {len(mg['exceptions'])} management exceptions, and a registration covering {len(rg['exposed'])} exposed addresses")
