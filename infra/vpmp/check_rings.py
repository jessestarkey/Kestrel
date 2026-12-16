"""Check KESTREL's patch rings against the inventory and the VPMP. DI-4.8.3 and DI-4.8.4.

The rules, from the DI-4.8 design and VPMP Section 3:
  (1) Every host in the Ansible inventory is patched by exactly one path: a Windows
      phase, a Linux ring, or a vendor image, and nothing names a host the inventory
      lacks.
  (2) Each ring's soak matches VPMP Section 3, and each Windows phase defers at least its
      ring's soak, with a success percentage of 95 or more, and 100 past ring 0.
  (3) Tier 0 and on-premises patches reach the alternate site's standby first: a host at
      the alternate site sits in ring 1 whenever the data center runs its counterpart.
  (4) The two data center nodes of each redundant pair are never in the same Windows
      phase, and Linux ring 2 runs one host at a time.
  (5) Every rollback row keeps at least two known-good points.

Run from the repository root: python infra/vpmp/check_rings.py [rings.yaml [vpmp.md]]
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None, None]
doc = yaml.safe_load(open(args[0] or os.path.join(HERE, 'rings.yaml'), encoding='utf-8'))
plan = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Vulnerability-and-Patch-Management-Plan.md'), encoding='utf-8').read()
inv = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'ansible', 'inventories', 'datacenter', 'hosts.yml'), encoding='utf-8'))
errors = []


def hosts_of(group):
    out = set(h.split('.')[0] for h in ((group or {}).get('hosts') or {}))
    for child in ((group or {}).get('children') or {}).values():
        out |= hosts_of(child)
    return out


inventory = set().union(*(hosts_of(g) for g in inv.values()))
groups = {name: hosts_of(g) for name, g in inv.items()}

# (1) One path per host.
placed = {}
for ph in doc['windows']['phases']:
    for h in ph['hosts']:
        placed.setdefault(h, []).append(f"windows {ph['phase']}")
for ring, hosts in doc['linux']['rings'].items():
    for h in hosts:
        placed.setdefault(h, []).append(f'linux ring {ring}')
for v in doc['vendor_images']:
    for ring, hosts in v['rings'].items():
        for h in hosts:
            placed.setdefault(h, []).append(f"{v['what']} ring {ring}")
for h in sorted(inventory - set(placed)):
    errors.append(f'{h}: no patch path covers it')
for h, where in sorted(placed.items()):
    if h not in inventory:
        errors.append(f'{h}: named in rings.yaml, but not in the inventory')
    if len(where) > 1:
        errors.append(f"{h}: patched by more than one path ({', '.join(where)})")

# (2) Soaks.
s3 = plan.split('\n## 3. ', 1)[1].split('\n## ', 1)[0]
soak = {int(r): int(d) for r, d in re.findall(r'^\| (\d) \| [^|]+\| (\d+) days \|', s3, re.M)}
rings = {r['ring']: r for r in doc['rings']}
for r, days in soak.items():
    if rings.get(r, {}).get('soak_days') != days:
        errors.append(f"ring {r}: the VPMP soaks {days} days, but rings.yaml soaks {rings.get(r, {}).get('soak_days')}")
if set(rings) != {0, 1, 2}:
    errors.append('rings: must be rings 0, 1, and 2, as VPMP Section 3 sets them')
for ph in doc['windows']['phases']:
    need = rings.get(ph['ring'], {}).get('soak_days', 0)
    if ph['defer_days'] < need:
        errors.append(f"windows {ph['phase']}: defers {ph['defer_days']} days, shorter than ring {ph['ring']}'s soak of {need}")
    if ph['success_percent'] < (95 if ph['ring'] == 0 else 100):
        errors.append(f"windows {ph['phase']}: needs a success percentage of {95 if ph['ring'] == 0 else 100}")
order = [ph['ring'] for ph in doc['windows']['phases']]
if order != sorted(order):
    errors.append('windows: phases must run in ring order')

# (3) Standbys first.
ring_of = {}
for ph in doc['windows']['phases']:
    for h in ph['hosts']:
        ring_of[h] = ph['ring']
for ring, hs in doc['linux']['rings'].items():
    for h in hs:
        ring_of[h] = int(ring)
for v in doc['vendor_images']:
    for ring, hs in v['rings'].items():
        for h in hs:
            ring_of[h] = int(ring)
for h, r in sorted(ring_of.items()):
    if h.startswith(('alt-', 'kpaw-alt-')):
        twin = h.replace('alt-', 'dc-', 1)
        twin = re.sub(r'-\d\d(-bmc)?$', '', twin)
        dc = [x for x in inventory if re.sub(r'-\d\d(-bmc)?$', '', x) == twin]
        if dc and r != 1:
            errors.append(f'{h}: the standby of {sorted(dc)[0]} must be patched in ring 1')

# (4) Pairs and serial.
by_phase = {h: ph['phase'] for ph in doc['windows']['phases'] for h in ph['hosts']}
for name, hs in groups.items():
    dc = sorted(h for h in hs if h.startswith(('dc-', 'kpaw-dc-')) and h in by_phase)
    if len(dc) == 2 and by_phase[dc[0]] == by_phase[dc[1]]:
        errors.append(f'{name}: {dc[0]} and {dc[1]} are a pair but share windows phase {by_phase[dc[0]]}')
if doc['linux'].get('ring_2_serial') != 1:
    errors.append('linux: ring 2 must run one host at a time')

# (5) Rollback depth.
for r in doc['rollback']:
    n = re.match(r'(\d+)', str(r.get('keep', '')))
    if not r.get('point') or not n or int(n.group(1)) < 2:
        errors.append(f"rollback: {r.get('asset')} must keep at least two known-good points")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Patch rings: {len(inventory)} inventory hosts each on one path, {len(doc['windows']['phases'])} Windows phases, "
      f"soaks matching VPMP Section 3, standbys first, and pairs split")
