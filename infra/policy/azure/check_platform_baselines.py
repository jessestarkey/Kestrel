"""Check KESTREL's managed platform service baselines. DI-3.4.1.

The rules, from the SADD's design for DI-3.4:
  (1) Every managed service in infra/network/service-integration.yaml falls under one
      baseline per resource type, and no baseline names a service that does not exist
      outside a later phase.
  (2) Every baseline states network, authentication, encryption, and logging, each held
      by Azure Policy definitions or a stated mechanism.
  (3) Every definition a baseline names exists, sits in an initiative assigned at the
      management group, and evaluates the baseline's resource provider, such as a vault's
      keys for a vault's baseline.
  (4) Every definition written for DI-3.4.1, DI-3.3.1, or DI-3.3.2 names the Microsoft
      built-in it mirrors, and a baseline uses it.
  (5) The foundation model deployments' prompt logging exemption names its evidence, how
      it is verified, and a review within a year.

Run from the repository root: python infra/policy/azure/check_platform_baselines.py [path]
"""
import glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
doc = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'platform-baselines.yaml'), encoding='utf-8'))
services = {s['id'] for s in yaml.safe_load(open(os.path.join(INFRA, 'network', 'service-integration.yaml'), encoding='utf-8'))['services']}
mgmt = open(os.path.join(INFRA, 'landing-zone', 'management', 'main.tf'), encoding='utf-8').read()
errors = []

defs = {}
for path in glob.glob(os.path.join(HERE, 'definitions', '*.json')):
    body = json.load(open(path, encoding='utf-8'))
    defs[body['name']] = body['properties']
assigned = set(re.findall(r'initiative\s*=\s*"([^"]+)"', mgmt))
in_assigned = set()
for path in glob.glob(os.path.join(HERE, 'initiatives', '*.json')):
    body = json.load(open(path, encoding='utf-8'))
    if body['name'] in assigned:
        in_assigned |= {r['policyDefinitionName'] for r in body['properties']['policyDefinitions']}

# (1) Coverage of the managed services.
covered = {}
for b in doc['baselines']:
    for sid in b.get('services', []):
        covered.setdefault(sid, []).append(b['class'])
        if sid not in services and b.get('phase', 1) <= 1:
            errors.append(f"{b['class']}: names {sid}, which is not a managed service in service-integration.yaml")
for sid in sorted(services - set(covered)):
    errors.append(f'{sid}: a managed service with no platform baseline')
types = [b['type'] for b in doc['baselines']]
for t in sorted({t for t in types if types.count(t) > 1}):
    errors.append(f'{t}: has more than one baseline')

# (2) and (3) Each baseline's areas and definitions.
used = set()
for b in doc['baselines']:
    for area in doc['areas'] + (['least_functionality'] if b.get('least_functionality') else []):
        held = b.get(area) or {}
        if not held.get('policies') and not held.get('by'):
            errors.append(f"{b['class']}: states nothing for {area}")
        for name in held.get('policies', []):
            used.add(name)
            if name not in defs:
                errors.append(f"{b['class']}: {area} names {name}, which has no definition")
            elif name not in in_assigned:
                errors.append(f"{b['class']}: {name} is in no initiative assigned at the management group")
            elif b['type'].split('/')[0].lower() not in json.dumps(defs[name]['policyRule']).lower():
                errors.append(f"{b['class']}: {name} does not evaluate {b['type']}")

# (4) The definitions written for DI-3.4.1 and DI-3.3.
for name, p in defs.items():
    if p.get('metadata', {}).get('saberActivity') in ('DI-3.4.1', 'DI-3.3.1', 'DI-3.3.2'):
        if not re.fullmatch(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', p['metadata'].get('mirrorsBuiltIn', '')):
            errors.append(f'{name}: names no built-in it mirrors')
        if name not in used:
            errors.append(f"{name}: written for {p['metadata']['saberActivity']} but no baseline uses it")

# (5) The prompt logging exemption.
ai = next((b for b in doc['baselines'] if b['type'] == 'Microsoft.CognitiveServices/accounts'), {})
x = ai.get('exemption') or {}
if not (x.get('evidence') and x.get('verified_by')) or not isinstance(x.get('review_days'), int) or x['review_days'] > 365:
    errors.append('ai-services: the prompt logging exemption needs its evidence, its verification, and a review at least yearly')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
live = [b for b in doc['baselines'] if b.get('phase', 1) <= 1]
print(f"{len(doc['baselines'])} platform baselines ({len(live)} in use), covering {len(services)} managed services, "
      f"{len(used)} assigned definitions.")
