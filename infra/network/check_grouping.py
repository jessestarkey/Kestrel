"""Check that KESTREL's segmentation rules name groups, not addresses. NE-1.5.3.

The rules:
  (1) Every subnet a spoke builds has a tier in flows.yaml's grouping.
  (2) Every spoke carries the tags that mark its sensitivity, and a spoke under a
      payload vendor's terms carries that vendor's tag.
  (3) Every app namespace carries the team, environment, and app labels, its environment
      is its spoke's, and it carries the payload vendor label exactly when its spoke does.
  (4) Every network policy names its peers by namespace or pod labels, or by an address
      block that is a group's own range: a spoke, a spoke's subnet, a data center or site
      segment, a rule base address, or the pod range.
  (5) No flow in flows.yaml and no source or destination in the rule base is a literal
      address.

Run from the repository root: python infra/network/check_grouping.py [flows] [namespaces]
"""
import glob, ipaddress, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
flows = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'flows.yaml'), encoding='utf-8'))
NS = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'infra', 'kubernetes', 'namespaces')
rb = yaml.safe_load(open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
segs = yaml.safe_load(open(os.path.join(HERE, 'segments.yaml'), encoding='utf-8'))['segments']
LZ = os.path.join(ROOT, 'infra', 'landing-zone')
g = flows.get('grouping') or {}
errors = []


def is_address(v):
    try:
        ipaddress.ip_network(str(v), strict=False)
        return True
    except ValueError:
        return False


# The spokes as the landing zone builds them.
spokes = {}
for f in glob.glob(os.path.join(LZ, 'spokes', '*.tfvars')):
    t = open(f, encoding='utf-8').read()
    m = re.search(r'^name\s*=\s*"([^"]+)"', t, re.M)
    if not m:
        continue
    name = m.group(1)
    block = re.search(r'^subnets = \{(.*?)^\}', t, re.M | re.S)
    tags = re.search(r'^tags = \{(.*?)^\}', t, re.M | re.S)
    spokes[name] = {
        'space': re.search(r'^address_space\s*=\s*"([^"]+)"', t, re.M).group(1),
        'subnets': dict(re.findall(r'^\s*"?([\w-]+)"?\s*=\s*"([\d./]+)"', block.group(1), re.M)) if block else {},
        'tags': dict(re.findall(r'^\s*([\w-]+)\s*=\s*"([^"]*)"', tags.group(1), re.M)) if tags else {}}
rk = open(os.path.join(LZ, 'recovery-keys', 'kestrel.auto.tfvars'), encoding='utf-8').read()
rk_pe = re.search(r'^private_endpoint_prefix\s*=\s*"([\d./]+)"', rk, re.M).group(1)

# (1) Tiers.
tiers = g.get('tiers') or {}
for name, s in spokes.items():
    for sub in s['subnets']:
        if sub not in tiers:
            errors.append(f'{name}: subnet {sub} has no tier in the grouping')
for sub, t in tiers.items():
    if not t.get('tier') or not t.get('holds'):
        errors.append(f'{sub}: a tier names its tier and what it holds')

# (2) Spoke tags.
for name, s in spokes.items():
    for tag in g.get('spoke_tags') or []:
        if not s['tags'].get(tag):
            errors.append(f'{name}: carries no {tag} tag')
    want = (flows['spokes'].get(name) or {}).get('payload_vendor')
    if s['tags'].get('payload-vendor') != want:
        errors.append(f"{name}: its payload-vendor tag must be {want!r}, as flows.yaml records")

# The ranges a group resolves to.
ranges = {flows.get('pod_cidr'), rk_pe} | {s['space'] for s in spokes.values()} \
    | {p for s in spokes.values() for p in s['subnets'].values()} | {s['range'] for s in segs if s.get('range')} \
    | {v for v in rb['addresses'].values() if isinstance(v, str)}

# (3) and (4) Namespaces and their policies.
labels = g.get('namespace_labels') or []
for path in sorted(glob.glob(os.path.join(NS, '*', '*.yaml'))):
    spoke = os.path.basename(os.path.dirname(path))
    rel = os.path.relpath(path, NS)
    want_vendor = (flows['spokes'].get(spoke) or {}).get('payload_vendor')
    for doc in yaml.safe_load_all(open(path, encoding='utf-8')):
        if not doc:
            continue
        if doc.get('kind') == 'Namespace':
            lab = doc['metadata'].get('labels') or {}
            for k in labels:
                if not lab.get(k):
                    errors.append(f'{rel}: the namespace carries no {k} label')
            if lab.get('kestrel.mil/environment') != (flows['spokes'].get(spoke) or {}).get('environment'):
                errors.append(f'{rel}: the namespace environment label must be its spoke\'s')
            if bool(lab.get(g.get('vendor_label'))) != bool(want_vendor):
                errors.append(f"{rel}: the namespace must carry {g.get('vendor_label')} exactly when its spoke is under a payload vendor's terms")
        if doc.get('kind') == 'NetworkPolicy':
            spec = doc.get('spec') or {}
            for rule in (spec.get('ingress') or []) + (spec.get('egress') or []):
                for peer in (rule.get('from') or []) + (rule.get('to') or []):
                    cidr = (peer.get('ipBlock') or {}).get('cidr')
                    if cidr and cidr not in ranges:
                        errors.append(f"{rel}: {doc['metadata']['name']} names {cidr}, which is no group's range")
                    if (peer.get('ipBlock') or {}).get('except'):
                        errors.append(f"{rel}: {doc['metadata']['name']} carves an exception out of a group's range")

# (5) Rules name groups.
for name, s in (flows.get('spokes') or {}).items():
    for fl in s.get('internal') or []:
        for e in list(fl.get('from') or []) + [fl.get('to')]:
            if is_address(e):
                errors.append(f'{name}: a flow names the address {e} instead of a group')
for r in rb.get('rules') or []:
    for e in list(r.get('source') or []) + list(r.get('destination') or []):
        if is_address(e):
            errors.append(f"{r['name']}: names the address {e} instead of an address object")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{sum(len(s['subnets']) for s in spokes.values())} subnets in {len(tiers)} tiers across {len(spokes)} spokes, "
      f"and every flow, rule, and network policy names a group")
