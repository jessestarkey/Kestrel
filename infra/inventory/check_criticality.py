"""Check KESTREL's business impact classifications. RS-2.4.1.

The rules:
  (1) The register is reviewed each year, with the Contingency Plan's owner, and approved.
  (2) Every system in the backup coverage baseline is rated exactly once, and nothing else
      is. Each rating is a mission criticality level, and each owner an owner-team value.
  (3) No system is rated below its floor. A process that cannot run without a system
      lifts it to the process's rating, and a process that relies on it less directly
      lifts it to at least mission-support. A rating above its floor states why.
  (4) Every data store in the data catalog takes a rated system's rating, or carries its
      own rating, owner, and reason.
  (5) No more systems are mission-critical than the register's limit.
  (6) IRP Section 2 lists the four levels in order and points to this register.

Run from the repository root:
  python infra/inventory/check_criticality.py [criticality] [coverage] [stores] [irp-page]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 4


def load(path):
    return yaml.safe_load(open(path, encoding='utf-8'))


reg = load(args[0] or os.path.join(HERE, 'criticality.yaml'))
coverage = load(args[1] or os.path.join(ROOT, 'infra', 'backup', 'coverage.yaml'))
catalog = load(args[2] or os.path.join(ROOT, 'infra', 'catalog', 'stores.yaml'))
irp = open(args[3] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read()
tags = load(os.path.join(HERE, 'tagging.yaml'))['tags']
bia = load(os.path.join(HERE, 'business-impact.yaml'))
LEVELS = tags['mission-criticality']['allowed']  # most critical first
TEAMS = set(tags['owner-team']['allowed'])
rank = {lv: i for i, lv in enumerate(LEVELS)}
errors = []

# (1) Review.
rv = reg.get('review') or {}
if rv.get('cadence') != 'annual' or not rv.get('with') or not rv.get('approver'):
    errors.append('the register is reviewed each year, with the Contingency Plan owner, and names its approver')


def owners(entry):
    o = entry.get('owner')
    return o if isinstance(o, list) else [o]


# (2) Every system, once.
known = [s['name'] for s in coverage['systems']]
rated = {}
for s in reg.get('systems') or []:
    n = s.get('name')
    if n in rated:
        errors.append(f'{n}: rated twice')
    rated[n] = s
    if n not in known:
        errors.append(f'{n}: not a system in the backup coverage baseline')
    if s.get('rating') not in rank:
        errors.append(f"{n}: rating {s.get('rating')} is not a mission criticality level")
    if not all(o in TEAMS for o in owners(s)):
        errors.append(f'{n}: owner {s.get("owner")} is not an owner-team value')
for n in known:
    if n not in rated:
        errors.append(f'{n}: the coverage baseline names it, and it has no rating')

# (3) Floors from the business impact analysis.
floor, basis = {}, {}
for p in bia['processes']:
    ex = p.get('execution') or {}
    for n in ex.get('depends_on') or []:
        if rank[p['mission_criticality']] < rank.get(floor.get(n), len(LEVELS)):
            floor[n], basis[n] = p['mission_criticality'], f"{p['name']} cannot run without it"
    for n in ex.get('traced_to') or []:
        if rank['mission-support'] < rank.get(floor.get(n), len(LEVELS)):
            floor[n], basis[n] = 'mission-support', f"{p['name']} relies on it"
for n, s in rated.items():
    f = floor.get(n, 'administrative')
    if s.get('rating') not in rank:
        continue
    if rank[s['rating']] > rank[f]:
        errors.append(f"{n}: rated {s['rating']}, below its floor of {f} ({basis.get(n)})")
    elif rank[s['rating']] < rank[f] and not s.get('why'):
        errors.append(f"{n}: rated {s['rating']}, above its floor of {f}, and must say why")

# (4) Every data store.
store_ids = [s['id'] for s in catalog.get('stores') or []]
mapped = reg.get('stores') or {}
for sid in store_ids:
    m = mapped.get(sid)
    if not m:
        errors.append(f'store {sid}: the data catalog names it, and it has no rating')
    elif 'system' in m:
        if m['system'] not in rated:
            errors.append(f"store {sid}: its system {m['system']} is not rated")
    elif m.get('rating') not in rank or not m.get('why') or not all(o in TEAMS for o in owners(m)):
        errors.append(f'store {sid}: a store outside the coverage baseline needs its own rating, owner, and reason')
for sid in mapped:
    if sid not in store_ids:
        errors.append(f'store {sid}: not a store in the data catalog')

# (5) The top level stays small.
top = [n for n, s in rated.items() if s.get('rating') == LEVELS[0]]
if len(top) > int(reg.get('top_level_limit', 0)):
    errors.append(f"{len(top)} systems are {LEVELS[0]}, above the limit of {reg.get('top_level_limit')}")

# (6) The IRP records the scheme.
sec = re.search(r'^## 2\. .*?(?=^## |\Z)', irp, re.S | re.M)
sec = sec.group(0) if sec else ''
table = re.findall(r'^\| (Mission-critical|Mission-essential|Mission-support|Administrative) \|', sec, re.M)
if [t.lower() for t in table] != LEVELS:
    errors.append(f'IRP Section 2 must list the levels {LEVELS} in order, and lists {table}')
if 'infra/inventory/criticality.yaml' not in sec:
    errors.append('IRP Section 2 must point to the classification register')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(rated)} systems and {len(store_ids)} data stores rated, none below its floor, '
      f'{len(top)} of {reg["top_level_limit"]} allowed {LEVELS[0]}.')
