"""Check KESTREL's ground segment zones and conduits. NE-1.6.1 to NE-1.6.6.

The rules:
  (1) Every zone and the IT/OT DMZ take the security level target their consequence sets,
      at a level IEC 62443-3-3 defines, and CMP Section 8 states the same targets.
  (2) Each operating site sits inside the operating sites' range, overlaps no other, and
      has exactly one segment in the segment plan for each zone, at the zone's octet,
      behind that site's own firewall.
  (3) The DMZ's components sit inside the DMZ segment, overlap nothing, and appear in
      the shared rule base at the same ranges. The hub rules the model names exist and
      reach the DMZ only at a component, every rule that names a component is one of
      them, and no rule base address falls inside an operating site.
  (4) Every conduit rule runs between known zones or the DMZ. A rule touching the DMZ
      belongs to a tunnel conduit and names the component it reaches. Every flow a rule
      cites is in the system description, and a conduit citing none says what it
      carries. A conduit targets at least the level of each zone it joins.
  (5) Every application a rule carries is classified, and the control system
      applications never ride a conduit to the DMZ. The reserved zone is reached only by
      conduits built inactive, while transfer exception TX-1 is inactive.
  (6) The tunnel routes only the DMZ's range, uses the circuits' tunnel protocols, and
      F33 is registered or pending in the PPSM baseline. The transfer paths for F3 and F6
      use SFTP, which the conduit carries as ssh.
  (7) The conduit detection names every conduit rule and hub rule, and every Guardian
      alert type the model watches. The network register expects traffic from the DMZ and
      lists the operating sites as a kind of place.

Run from the repository root: python infra/network/check_ot_zones.py [ot-zones.yaml]
"""
import ipaddress, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
model = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'ot-zones.yaml'), encoding='utf-8'))
segs = {s['id']: s for s in load('infra', 'network', 'segments.yaml')['segments']}
rb = load('infra', 'network', 'rulebase.yaml')
hybrid = load('infra', 'network', 'hybrid-connectivity.yaml')
ppsm = load('infra', 'network', 'ppsm.yaml')
paths = load('infra', 'transfer', 'paths.yaml')
netreg = load('infra', 'splunk', 'network.yaml')
detections = load('infra', 'splunk', 'detections', 'ot-conduits.yaml')['detections']
sysdesc = open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read()
cmp = ' '.join(open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read().split())
flows = set(re.findall(r'^\| (F\d+) \|', sysdesc, re.M))
errors = []
net = ipaddress.ip_network

zones, cons, dmz = model['zones'], model['consequences'], model['dmz']
levels = set(model['security_levels'])

# (1) Security level targets.
if levels != {1, 2, 3, 4}:
    errors.append('the security levels must be IEC 62443-3-3\'s four')
for k, c in cons.items():
    if c.get('sl_t') not in levels or not c.get('means'):
        errors.append(f'consequence {k}: needs a defined level and what it means')
for zid, z in list(zones.items()) + [('it-ot-dmz', {**dmz, 'name': 'IT/OT DMZ'})]:
    c = cons.get(z.get('consequence'))
    if not c:
        errors.append(f'{zid}: names no known consequence')
    elif z.get('sl_t') != c['sl_t']:
        errors.append(f"{zid}: targets {z.get('sl_t')}, but its consequence {z['consequence']} sets {c['sl_t']}")
for zid, z in zones.items():
    name = z['name'].replace(', reserved', ', reserved and empty')
    if f"| {name} | {z['sl_t']} |" not in cmp:
        errors.append(f'{zid}: CMP Section 8 does not give {name} target {z["sl_t"]}')
if f"IT/OT DMZ carries security level target {dmz['sl_t']}" not in cmp:
    errors.append('CMP Section 8 does not state the IT/OT DMZ\'s target')

# (2) Sites and their segments.
ot_range = net(hybrid['address_ranges']['operating_sites'])
site_nets = {}
for s in model['sites']:
    n = net(s['range'])
    if not n.subnet_of(ot_range):
        errors.append(f"{s['id']}: {n} is outside the operating sites' range {ot_range}")
    for other, on in site_nets.items():
        if n.overlaps(on):
            errors.append(f"{s['id']}: overlaps {other}")
    site_nets[s['id']] = n
    for zid, z in zones.items():
        sid = f"{s['id']}-{zid}"
        want = net(f"{n.network_address + z['octet'] * 256}/24")
        seg = segs.get(sid)
        if not seg:
            errors.append(f'{sid}: missing from the segment plan')
            continue
        if seg['site'] != 'operating_sites' or net(seg['range']) != want:
            errors.append(f'{sid}: the segment plan puts it at {seg["range"]}, not {want}')
        if not str(seg.get('managed_interface', '')).startswith(f"{s['id']} ground segment firewall"):
            errors.append(f'{sid}: must sit behind {s["id"]}\'s own ground segment firewall')
expected = {f"{s['id']}-{z}" for s in model['sites'] for z in zones}
for sid, seg in segs.items():
    if seg['site'] == 'operating_sites' and sid not in expected:
        errors.append(f'{sid}: an operating site segment the zone model does not define')

# (3) The DMZ and the hub rules.
dmz_net = net(segs[dmz['segment']]['range'])
comps = {c['id']: c for c in dmz['components']}
for cid, c in comps.items():
    n = net(c['range'])
    if not n.subnet_of(dmz_net):
        errors.append(f'{cid}: {n} is outside the DMZ segment {dmz_net}')
    if rb['addresses'].get(cid) != c['range']:
        errors.append(f'{cid}: the rule base gives {rb["addresses"].get(cid)}, not {c["range"]}')
    for f in c.get('brokers') or []:
        if f not in flows:
            errors.append(f'{cid}: brokers {f}, which is not in the system description')
    for other, oc in comps.items():
        if other < cid and n.overlaps(net(oc['range'])):
            errors.append(f'{cid}: overlaps {other}')
rules = {r['name']: r for r in rb['rules']}
for name in dmz['hub_rules']:
    r = rules.get(name)
    if not r or r['action'] != 'allow':
        errors.append(f'hub rule {name}: not an allow rule in the rule base')
        continue
    side = r['destination'] if 'it-ot-dmz' in r['to'] else r['source'] if 'it-ot-dmz' in r['from'] else []
    if not side or not set(side) <= set(comps):
        errors.append(f'hub rule {name}: must reach the DMZ only at a named component')
for r in rb['rules']:
    if r['action'] == 'allow' and set(r['source'] + r['destination']) & set(comps) and r['name'] not in dmz['hub_rules']:
        errors.append(f"{r['name']}: names a DMZ component but is not one of the model's hub rules")
for a, cidr in rb['addresses'].items():
    if net(cidr).overlaps(ot_range):
        errors.append(f'rule base address {a}: falls inside an operating site, which the hub must never name')

# (4) and (5) Conduits.
apps = model['applications']
control = set(apps['control_system'])
known = control | set(apps['encrypted']) | set(apps['cleartext_permitted'])
names = set()
places = set(zones) | {'it-ot-dmz'}
level = {**{z: v['sl_t'] for z, v in zones.items()}, 'it-ot-dmz': dmz['sl_t']}
for c in model['conduits']:
    joined, cites = set(), []
    for r in c['rules']:
        n = r['name']
        if n in names:
            errors.append(f'{n}: two conduit rules share the name')
        names.add(n)
        frm = r['from'] if isinstance(r['from'], list) else [r['from']]
        to = r['to'] if isinstance(r['to'], list) else [r['to']]
        for z in frm + to:
            if z not in places:
                errors.append(f'{n}: {z} is not a zone or the DMZ')
        joined |= set(frm + to)
        if 'it-ot-dmz' in frm + to:
            if not c.get('tunnel'):
                errors.append(f'{n}: reaches the DMZ outside a tunnel conduit')
            if r.get('dmz_component') not in comps:
                errors.append(f'{n}: must name the DMZ component it reaches')
            if set(r['applications']) & control:
                errors.append(f'{n}: carries a control system application to the DMZ')
        for f in r.get('flows') or []:
            if f not in flows:
                errors.append(f'{n}: flow {f} is not in the system description')
        cites += r.get('flows') or []
        for a in r['applications']:
            if a not in known:
                errors.append(f'{n}: application {a} is not classified')
        if 'payload-workstation' in frm + to and c.get('active', True):
            errors.append(f'{n}: reaches the reserved zone in an active conduit')
    if not cites and not c.get('carries'):
        errors.append(f"{c['id']}: cites no flow and does not say what it carries")
    need = max(level.get(z, 0) for z in joined)
    if c.get('sl_t', 0) < need:
        errors.append(f"{c['id']}: targets {c.get('sl_t')}, below the level {need} of a zone it joins")
tx1 = next((x for x in paths.get('exceptions') or [] if x['id'] == 'TX-1'), {})
if tx1.get('active') and not any(c.get('active', True) for c in model['conduits'] if any('payload-workstation' in str(r) for r in c['rules'])):
    errors.append('TX-1 is active, but the workstation conduits are not')

# (6) The tunnel, PPSM, and the transfer paths.
for rt in model['tunnel']['routes']:
    if not net(rt).subnet_of(dmz_net):
        errors.append(f'tunnel: routes {rt}, which is beyond the DMZ')
if set(model['tunnel']['protocols']) != {'ike', 'ipsec-esp'}:
    errors.append('tunnel: must use the circuits\' IKE and ESP')
f33 = model['tunnel']['ppsm_flow']
if not any(f33 in (e.get('flows') or []) for e in ppsm['entries']) and not any(p['flow'] == f33 for p in ppsm.get('pending') or []):
    errors.append(f'{f33}: neither registered nor pending in the PPSM baseline')
for flow in ('F3', 'F6'):
    p = next((x for x in paths['paths'] if x['flow'] == flow), None)
    carrying = [r for c in model['conduits'] for r in c['rules'] if flow in (r.get('flows') or []) and c.get('active', True)]
    if not p or p['protocol'] != 'SFTP' or not all(r['applications'] == ['ssh'] for r in carrying) or not carrying:
        errors.append(f'{flow}: its transfer path and its conduit rule must both be SFTP')

# (7) Monitoring.
det = {d['name']: d for d in detections}
d = det.get(model['monitoring']['detection'])
if not d:
    errors.append('the conduit detection is missing')
else:
    for n in sorted(names | set(dmz['hub_rules'])):
        if f'"{n}"' not in d['search']:
            errors.append(f'the conduit detection does not name rule {n}')
g = ' '.join(x['search'] for x in detections)
for a in model['monitoring']['guardian_alerts']:
    if f'"{a}"' not in g:
        errors.append(f'no detection reads Guardian alert {a}')
if 'it-ot-dmz' in (netreg.get('exceptions') or {}):
    errors.append('the network register still excepts the IT/OT DMZ, which now carries traffic')
if 'operating_sites' not in netreg['kinds']:
    errors.append('the network register has no kind for the operating sites')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(zones)} zones at {len(model['sites'])} operating sites, {len(model['conduits'])} conduits with {len(names)} rules, "
      f"and {len(comps)} DMZ components behind {len(dmz['hub_rules'])} hub rules, each held to its target and the segment plan")
