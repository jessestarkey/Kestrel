"""Check the Security Team's access to the inventory, discovery, and tags. DI-1.4.1.

The rules, from the SADD's design for DI-1.4:
  (1) The Security Team's group exists in the role catalog, belongs to the Security
      Team, and holds the view role on the inventory schema.
  (2) No Security Team or CSSP group holds a role that changes the inventory, and no
      group in an excluded entry holds any inventory role.
  (3) Every group the schema names exists in the role catalog, and every other member
      is a discovery integration account.
  (4) For each discovery and tagging source, the Security Team's group holds the read role
      named, and the group holds no administrative or contributor role anywhere.

Run from the repository root: python infra/inventory/check_access.py [access.yaml]
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
doc = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'access.yaml'), encoding='utf-8'))
catalog = {g['group']: g for g in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'roles.yaml'), encoding='utf-8'))['groups']}
# The schema's discovery accounts are Jira application accounts in the non-person entity inventory.
discovery = {a['name'] for a in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'workloads.yaml'), encoding='utf-8'))['service_accounts']['application_accounts'] if a['application'] == 'jira'}
errors = []

sec = doc['security_team_group']
roles = doc['inventory_schema']['roles']
holders = {}
for r, ms in roles.items():
    for m in ms:
        holders.setdefault(m, set()).add(r)

# (1)
if catalog.get(sec, {}).get('team') != 'Security Team':
    errors.append(f'{sec}: not a Security Team group in roles.yaml')
if holders.get(sec) != {doc['assets_roles']['view']}:
    errors.append(f"{sec}: must hold {doc['assets_roles']['view']} on the inventory schema, and nothing more")

# (2)
for m, rs in holders.items():
    team = catalog.get(m, {}).get('team')
    for r in sorted(rs & set(doc['assets_roles']['change'])):
        if team in ('Security Team', 'CSSP'):
            errors.append(f'{m}: a {team} group holds {r}, which changes the inventory')
for x in doc['excluded']:
    if x['group'] in holders:
        errors.append(f"{x['group']}: is excluded but holds {sorted(holders[x['group']])}")

# (3)
for m, rs in holders.items():
    if m not in catalog and m not in discovery:
        errors.append(f'{m}: holds {sorted(rs)} but is neither a group in roles.yaml nor a discovery integration account')
    if m in discovery and rs != {'Object Schema Developers'}:
        errors.append(f'{m}: a discovery account writes objects only, as an Object Schema Developer')

# (4)
held = set(catalog.get(sec, {}).get('roles', []))
for s in doc['sources']:
    if s['read_role'] not in held:
        errors.append(f"{sec}: lacks {s['read_role']}, needed to read {s['what']}")
for r in sorted(held):
    if re.search(r'Administrator|Contributor|Owner|/admin$|Vault Admins', r):
        errors.append(f'{sec}: holds {r}, an administrative role')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Inventory access: {sec} reads the inventory and {len(doc['sources'])} discovery and tagging sources, and changes none of them")
