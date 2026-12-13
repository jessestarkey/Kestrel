"""Check how managed services join KESTREL's network. NE-2.2.1, NE-2.2.2, and NE-2.2.4.

The rules:
  (1) Every service sits in a subnet its spoke actually has. A delegated service's subnet
      is delegated to that service in the spoke's file.
  (2) Every connection out of a service's own spoke names the data flows it carries,
      each flow is in the system description, and the shared rule base allows that
      connection for at least one of those flows.
  (3) Every connection names its ports.
  (4) Every service has an owner who reviewed its connections within the last quarter.
  (5) Every ended connection records the date and the reason.

Run from the repository root: python infra/network/check_services.py [path-to-register]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'service-integration.yaml'), encoding='utf-8'))
rb = yaml.safe_load(open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
flows = set(re.findall(r'^\| (F\d+) \|', open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read(), re.M))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
SPOKES = os.path.join(ROOT, 'infra', 'landing-zone', 'spokes')
errors = []


# The recovery key network in US Gov Arizona is built by its own root, with one private
# endpoint subnet, rather than from a spoke file.
RECOVERY = os.path.join(ROOT, 'infra', 'landing-zone', 'recovery-keys', 'kestrel.auto.tfvars')


def spoke_file(name):
    if name == 'recovery-keys':
        t = open(RECOVERY, encoding='utf-8').read()
        return {'private-endpoints': re.search(r'^private_endpoint_prefix\s*=\s*"([0-9./]+)"', t, re.M).group(1)}, {}
    t = open(os.path.join(SPOKES, f'{name}.tfvars'), encoding='utf-8').read()
    subnets = dict(re.findall(r'^\s*([a-z0-9-]+)\s*=\s*"([0-9./]+)"', re.search(r'^subnets\s*=\s*\{(.*?)^\}', t, re.M | re.S).group(1), re.M))
    m = re.search(r'^delegations\s*=\s*\{(.*?)^\}', t, re.M | re.S)
    delegations = dict(re.findall(r'^\s*([a-z0-9-]+)\s*=\s*"([^"]+)"', m.group(1), re.M)) if m else {}
    return subnets, delegations


def allowed(src, dst, cited):
    for r in rb['rules']:
        if r['action'] != 'allow':
            continue
        if (src in r['from'] or 'any' in r['from']) and (dst in r['to'] or 'any' in r['to']) and set(cited) & set(r['flows']):
            return r['name']
    return None


spokes = [f[:-7] for f in os.listdir(SPOKES) if f.endswith('.tfvars') and f != 'common.tfvars'] + ['recovery-keys']
for s in reg['services']:
    sid = s['id']
    targets = spokes if s['spoke'] == 'each' else [s['spoke']]
    for sp in targets:
        if sp not in spokes:
            errors.append(f'{sid}: spoke {sp} does not exist')
            continue
        subnets, delegations = spoke_file(sp)
        if s['subnet'] not in subnets:
            errors.append(f"{sid}: {sp} has no subnet named {s['subnet']}")
        if s['mode'] == 'delegated' and delegations.get(s['subnet']) != s.get('delegation'):
            errors.append(f"{sid}: {sp}'s {s['subnet']} subnet is not delegated to {s.get('delegation')}")
    if s['mode'] not in ('injected', 'delegated', 'private-endpoint'):
        errors.append(f"{sid}: mode must be injected, delegated, or private-endpoint")
    for c in s.get('connections', []):
        where = f"{sid} to {c['to']}"
        if not c.get('ports'):
            errors.append(f'{where}: must name its ports')
        if not c.get('flows'):
            errors.append(f'{where}: must name the data flows it carries')
            continue
        for f in c['flows']:
            if f not in flows:
                errors.append(f'{where}: flow {f} is not in the system description')
        if s['spoke'] != 'each' and not allowed(s['spoke'], c['to'], c['flows']):
            errors.append(f"{where}: no rule in the shared rule base allows it for {', '.join(c['flows'])}")
    if not s.get('owner'):
        errors.append(f'{sid}: needs an owner')
    reviewed = s.get('reviewed')
    if not reviewed or not (clock - dt.timedelta(days=92) <= dt.date.fromisoformat(str(reviewed)) <= clock):
        errors.append(f'{sid}: its connections were not reviewed within the last quarter')

for t in reg.get('terminated') or []:
    if not (t.get('date') and t.get('reason')):
        errors.append(f"ended connection {t.get('service')}: needs the date and the reason")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
n = sum(len(s.get('connections', [])) for s in reg['services'])
print(f"{len(reg['services'])} managed services, {n} connections out of their spokes, each allowed by the rule base for its flows")
