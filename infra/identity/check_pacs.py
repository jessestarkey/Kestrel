"""Check the physical access integration. ID-1.10.1, under AMP Section 4.

The rules:
  (1) Every KESTREL site has a physical access control system with an operator outside
      KESTREL and a delivery record from that operator, and no site is listed twice.
  (2) Every area sits at a listed site and is granted by bundles from entitlements.yaml
      or privileged tiers from roles.yaml, never by nothing. A Tier 0 area is granted
      only by Tier 0.
  (3) Every site has at least one area, so its roster is never empty by design.
  (4) The roster carries the anchor, carries no field beyond the allowed set, and a
      person absent from it loses their areas.
  (5) AMP Section 4 names the roster, its request type, and its daily run.

Run from the repository root: python infra/identity/check_pacs.py [pacs.yaml]
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'pacs.yaml'), encoding='utf-8'))
load = lambda name: yaml.safe_load(open(os.path.join(HERE, name), encoding='utf-8'))
bundles = {b['id'] for b in load('entitlements.yaml')['bundles']}
tiers = {g['tier'] for g in load('roles.yaml')['groups']}
amp = ' '.join(open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
               .split('## 4. Account Lifecycle')[1].split('\n## ')[0].split())
SITES = {'datacenter', 'alternate-site', 'os1', 'os2'}
ALLOWED = {'dod_id', 'display_name', 'team', 'areas'}
errors = []

# (1)
listed = [s['site'] for s in reg['systems']]
for s in sorted(SITES - set(listed)):
    errors.append(f'{s}: a KESTREL site with no physical access control system listed')
for s in sorted({x for x in listed if listed.count(x) > 1}):
    errors.append(f'{s}: listed twice')
for s in reg['systems']:
    if s['site'] not in SITES:
        errors.append(f"{s['site']}: not a KESTREL site")
    if not s.get('operator') or 'KESTREL' in s['operator']:
        errors.append(f"{s['site']}: its system is operated outside KESTREL, by the PSO or the facility")
    if not s.get('delivery') or not os.path.exists(os.path.join(ROOT, s['delivery'])):
        errors.append(f"{s['site']}: its operator's delivery record is missing")

# (2) and (3)
for a in reg['areas']:
    if a['site'] not in listed:
        errors.append(f"{a['id']}: sits at {a['site']}, which has no system listed")
    if not a.get('bundles') and not a.get('tiers'):
        errors.append(f"{a['id']}: no bundle or tier grants it")
    for b in a.get('bundles', []):
        if b not in bundles:
            errors.append(f"{a['id']}: {b} is not a bundle in entitlements.yaml")
    for t in a.get('tiers', []):
        if t not in tiers:
            errors.append(f"{a['id']}: {t} is not a tier in roles.yaml")
    if 'tier0' in a['id'] and (a.get('bundles') or a.get('tiers') != ['tier0']):
        errors.append(f"{a['id']}: a Tier 0 area is granted only by Tier 0")
for s in sorted(set(listed) - {a['site'] for a in reg['areas']}):
    errors.append(f'{s}: has no area KESTREL grants')

# (4)
fields = reg['roster']['fields']
if reg['anchor'] not in fields:
    errors.append('roster: every row carries the anchor')
for f in sorted(set(fields) - ALLOWED):
    errors.append(f'roster: {f} is not a field the badge offices receive')
if reg['roster'].get('absent_means') != 'remove' or reg['roster'].get('runs') != 'daily':
    errors.append('roster: built daily, and a person absent from it loses their areas')

# (5)
for phrase in (reg['roster']['request_type'], 'pacs.yaml', 'daily'):
    if phrase not in amp:
        errors.append(f'AMP Section 4 does not state {phrase!r}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Physical access: {len(reg['systems'])} sites, {len(reg['areas'])} areas granted by role, a daily roster of {len(fields)} fields")
