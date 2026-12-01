"""Check the CCSD for internal consistency, and against the SCTM. GV-5.4.

The rules:
  (1) Sections 2 and 3 list the same information types, numbered the same way.
  (2) Every impact value is Low, Moderate, or High.
  (3) A value that departs from the catalog's recommendation, or a type with no catalog
      value, carries a rationale. "Matches catalog" is allowed only when it does.
  (4) Section 4's system-level categorization is the high-water mark of Section 3, and
      each High objective names exactly the rows that set it.
  (5) Section 5 selects the baseline columns that match that categorization.
  (6) Every tailoring action has a rationale, the SABER outcomes it affects, the SCA's
      comment, and the AO's decision.
  (7) The SCTM agrees with each tailoring action: a removed control is marked Removed,
      and an added, scoped, or compensated control is in the matrix and not removed.

Run from the repository root: python tools/ccsd/check.py [path-to-ccsd]
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CCSD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'docs', '02-ccsd.md')
text = open(CCSD, encoding='utf-8').read()
sctm = open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read()
LEVEL = {'Low': 1, 'Moderate': 2, 'High': 3}
NAME = {v: k for k, v in LEVEL.items()}
errors = []


def section(n):
    m = re.search(rf'^## {n}\. .*?(?=^## |\Z)', text, re.M | re.S)
    return m.group(0) if m else ''


def rows(block):
    out = []
    for line in block.splitlines():
        if line.startswith('|') and not re.match(r'^\|[-: |]+\|$', line):
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            out.append(cells)
    return out[1:]


inventory = {r[0]: r[1] for r in rows(section(2)) if r[0].isdigit()}
impact = {}
for r in rows(section(3)):
    if not r[0].isdigit():
        continue
    num, name, c, i, a, catalog, why = r[0], r[1], *[x.replace('*', '') for x in r[2:5]], r[5], r[6]
    impact[num] = (c, i, a)
    if inventory.get(num) != name:
        errors.append(f'row {num}: Section 3 names {name!r}, but Section 2 names {inventory.get(num)!r}')
    for obj, v in zip('CIA', (c, i, a)):
        if v not in LEVEL:
            errors.append(f'row {num}: {obj} value {v!r} is not Low, Moderate, or High')
    m = re.fullmatch(r'([LMH])/([LMH])/([LMH])', catalog)
    if m:
        cat = tuple({'L': 'Low', 'M': 'Moderate', 'H': 'High'}[x] for x in m.groups())
        if cat != (c, i, a) and (not why or why.startswith('Matches catalog')):
            errors.append(f'row {num}: departs from the catalog value {catalog} without a rationale')
        if cat != (c, i, a) and why.startswith('Matches catalog'):
            errors.append(f'row {num}: says it matches the catalog, but it does not')
    elif not why:
        errors.append(f'row {num}: has no catalog value, so it needs a full rationale')
if set(inventory) != set(impact):
    errors.append(f'Sections 2 and 3 list different rows: {sorted(set(inventory) ^ set(impact), key=int)}')

system = {r[0]: (r[1], r[2]) for r in rows(section(4)) if r[0] in ('Confidentiality', 'Integrity', 'Availability')}
for k, obj in enumerate(('Confidentiality', 'Integrity', 'Availability')):
    top = max(LEVEL[v[k]] for v in impact.values() if v[k] in LEVEL)
    level, basis = system.get(obj, ('', ''))
    if level != NAME[top]:
        errors.append(f'{obj}: Section 4 says {level}, but the high-water mark of Section 3 is {NAME[top]}')
    if NAME[top] == 'High':
        setters = {n for n, v in impact.items() if v[k] == 'High'}
        named = set(re.findall(r'\d+', basis))
        if named != setters:
            errors.append(f'{obj}: Section 4 names rows {sorted(named, key=int)}, but rows {sorted(setters, key=int)} are High')

cols = re.search(r'columns for (\w+) confidentiality, (\w+) integrity, and (\w+) availability', section(5))
if not cols or tuple(cols.groups()) != tuple(system[o][0] for o in ('Confidentiality', 'Integrity', 'Availability')):
    errors.append('Section 5 does not select the baseline columns that match the categorization')

actions = [r for r in rows(section(7)) if r[0].isdigit()]
for r in actions:
    num, control, action, why, outcomes, sca, ao = r[:7]
    for label, v in (('rationale', why), ('SABER outcomes', outcomes), ('SCA comment', sca), ('AO decision', ao)):
        if not v:
            errors.append(f'tailoring action {num}: missing its {label}')
    row = re.search(rf'^\| {re.escape(control)} \|[^|]*\|\s*([^|]+?)\s*\|', sctm, re.M)
    if not row:
        errors.append(f'tailoring action {num}: {control} is not in the SCTM')
    elif action == 'Removed' and row.group(1) != 'Removed':
        errors.append(f'tailoring action {num}: {control} is removed, but the SCTM shows it as {row.group(1)}')
    elif action != 'Removed' and row.group(1) == 'Removed':
        errors.append(f'tailoring action {num}: {control} is kept, but the SCTM shows it as Removed')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
cat = ', '.join(f'{o} {system[o][0]}' for o in ('Confidentiality', 'Integrity', 'Availability'))
print(f'{len(impact)} information types, categorization {cat}, {len(actions)} tailoring actions, all consistent with the SCTM')
