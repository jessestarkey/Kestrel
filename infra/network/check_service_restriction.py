"""Check KESTREL's service restriction policy. DI-4.2.1 and DI-4.2.2, under CMP Section 6.

The rules:
  (1) The policy denies by default and takes its prohibited protocols from the insecure
      protocol register.
  (2) No asset type offers a prohibited protocol. A service on a port a prohibited
      protocol also uses names that protocol under distinct_from and says how the two
      are kept apart.
  (3) Every enforcement point names a file or folder that exists, or the phase and
      outcome that build it, and every asset type is enforced on the host or the network
      by at least one built point. Each asset type uses only points this file defines.
  (4) Every spoke the landing zone builds, the recovery key network, and every segment in
      the segment plan is placed under at least one asset type, and every placement is a
      spoke or segment that exists.
  (5) Every port an NSG allow rule admits into a spoke is a service some asset type
      placed in that spoke offers, unless the rule's citation is an exempt one with a
      recorded reason.
  (6) CMP Section 6 points to this file.

Run from the repository root: python infra/network/check_service_restriction.py [register]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'service-restriction.yaml'), encoding='utf-8'))
insecure = yaml.safe_load(open(os.path.join(HERE, 'insecure-protocols.yaml'), encoding='utf-8'))
segments = {s['id'] for s in yaml.safe_load(open(os.path.join(HERE, 'segments.yaml'), encoding='utf-8'))['segments']}
nsg = yaml.safe_load(open(os.path.join(HERE, 'nsg-rules.yaml'), encoding='utf-8'))
cmp_text = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read()
spokes = set()
for f in glob.glob(os.path.join(ROOT, 'infra', 'landing-zone', 'spokes', '*.tfvars')):
    m = re.search(r'^name\s*=\s*"([^"]+)"', open(f, encoding='utf-8').read(), re.M)
    if m:
        spokes.add(m.group(1))
spokes.add('recovery-keys')
errors = []

# (1) The policy.
if reg['policy'].get('default') != 'deny':
    errors.append('the policy must deny every service an asset type does not list')
if 'insecure-protocols.yaml' not in str(reg['policy'].get('prohibited', '')):
    errors.append('the prohibited protocols must come from insecure-protocols.yaml')

# (2) No prohibited protocol is offered.
prohibited = {p['id']: p for p in insecure['prohibited']}
by_port = {}
for p in insecure['prohibited']:
    for port in p['ports']:
        by_port.setdefault(port, set()).add(p['id'])
types = reg['asset_types']
for t in types:
    for s in t.get('services', []):
        label = f"{t['id']}: {s['name']}"
        if any(re.search(rf"\b{re.escape(p['name'])}\b", s['name'], re.I) for p in prohibited.values()):
            errors.append(f'{label}: names a prohibited protocol')
        clash = set().union(*(by_port.get(port, set()) for port in s.get('ports', [])))
        if clash and (s.get('distinct_from') not in clash or not s.get('how')):
            errors.append(f'{label}: shares a port with {sorted(clash)}, so it must name the one it is distinct from and how')
        if s.get('distinct_from') and s['distinct_from'] not in prohibited:
            errors.append(f'{label}: distinct_from names {s["distinct_from"]}, which is not a prohibited protocol')
        if not s.get('ports') or any(not re.fullmatch(r'(tcp|udp)/\d+(-\d+)?', x) for x in s['ports']):
            errors.append(f'{label}: needs ports in the form tcp/443 or tcp/49152-65535')

# (3) Enforcement points.
points = reg['enforcement_points']
built = set()
for name, p in points.items():
    if p.get('built_in'):
        if not os.path.exists(os.path.join(ROOT, p['built_in'])):
            errors.append(f"{name}: {p['built_in']} does not exist")
        else:
            built.add(name)
    elif not (p.get('planned', {}).get('phase') and p.get('planned', {}).get('outcome')):
        errors.append(f'{name}: name the file that builds it, or the phase and outcome that will')
for t in types:
    unknown = set(t.get('enforced_by', [])) - points.keys()
    if unknown:
        errors.append(f"{t['id']}: unknown enforcement points {sorted(unknown)}")
    if not set(t.get('enforced_by', [])) & built:
        errors.append(f"{t['id']}: no built enforcement point applies the policy to it")
    if not t.get('services') and not t.get('note'):
        errors.append(f"{t['id']}: an asset type with no inbound service must say why")

# (4) Scope.
placed = {p for t in types for p in t.get('placed_in', [])}
for s in sorted((spokes | segments) - placed):
    errors.append(f'{s}: a spoke or segment no asset type is placed in, so the policy does not bind it')
for s in sorted(placed - spokes - segments):
    errors.append(f'{s}: is not a spoke or segment KESTREL builds')

# (5) What the NSG rules admit.
exempt = reg.get('exempt_nsg_rules', {})
for spoke, rules in nsg.items():
    offered = {port for t in types if spoke in t.get('placed_in', []) for s in t.get('services', []) for port in s['ports']}
    for r in rules:
        if r.get('access', 'Allow') != 'Allow' or r.get('cites') in exempt:
            continue
        for port in r['ports']:
            want = f"{r['protocol'].lower()}/{port}"
            if want not in offered:
                errors.append(f"{spoke}: NSG rule {r['name']} admits {want}, which no asset type placed there offers")
for cite, why in exempt.items():
    if not why:
        errors.append(f'{cite}: an exempt citation needs its reason')

# (6) The CMP.
sec6 = cmp_text[cmp_text.find('## 6. Service Restriction'):cmp_text.find('## 7.')]
if 'service-restriction.yaml' not in sec6:
    errors.append('CMP Section 6 must point to service-restriction.yaml')

if errors:
    sys.exit('\n'.join(errors))
print(f'{len(types)} asset types across {len(placed)} spokes and segments, enforced by {len(built)} built points, '
      f'{len(points) - len(built)} planned')
