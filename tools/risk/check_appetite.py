"""Check KESTREL's risk appetite statement and acceptance ladder. RK-1.2.1 to RK-1.2.3.

The rules:
  (1) Each tier splits Section 1's ratings, in order, into the band carried without
      further action, the band treated or accepted, and the band never carried.
  (2) The flight safety and keys tier covers the CCSD rows rated High and no others, and
      every other CCSD row falls in one tier only.
  (3) The ladder has one row per rating. A rating is "Never carried" in a column when,
      and only when, it is in that column's never band, and the tiers sharing a column share bands.
  (4) Every acceptor is a defined role, never a person's name, and the highest rating
      each column accepts goes to the AO.
  (5) A delegated role cites a delegation the authorization record holds for that role,
      and accepts nothing above that delegation's ceiling.
  (6) Nobody stands in for an unavailable acceptor except the AO, and the AO's own
      requests wait.
  (7) The statement names who drafted and approved it, and its next review has not
      passed and falls within a year of the demo clock.

Run from the repository root: python tools/risk/check_appetite.py [path-to-statement]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
rec = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'appetite.yaml'), encoding='utf-8'))
charter = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Risk-Management-Program-Charter.md'), encoding='utf-8').read()
ccsd = open(os.path.join(ROOT, 'docs', '02-ccsd.md'), encoding='utf-8').read()
iatt = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'authorization', 'iatt.yaml'), encoding='utf-8'))
appts = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'appointments', 'register.yaml'), encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
NEVER = 'Never carried'
FLIGHT = 'flight-safety-and-keys'
errors = []

sec1 = re.search(r'^## 1\. .*?(?=^## )', charter, re.M | re.S).group(0)
ratings = re.findall(r'^\| \d+ to \d+ \| ([A-Za-z ]+) \|$', sec1, re.M)
sec3 = re.search(r'^## 3\. .*?(?=^## )', ccsd, re.M | re.S).group(0)
high = set()
allrows = set()
for line in sec3.splitlines():
    m = re.match(r'^\| (\d+) \|[^|]*\|([^|]*)\|([^|]*)\|([^|]*)\|', line)
    if m:
        allrows.add(int(m.group(1)))
        if any('High' in v for v in m.groups()[1:]):
            high.add(int(m.group(1)))

# (1) Bands.
tiers = {t['id']: t for t in rec['tiers']}
for t in rec['tiers']:
    for k in ('name', 'covers', 'why'):
        if not t.get(k):
            errors.append(f"{t['id']}: missing {k}")
    order = t['carried'] + t['treated'] + t['never']
    if order != ratings:
        errors.append(f"{t['id']}: its bands must split {ratings} in order, not {order}")
    if not t['carried'] or not t['never']:
        errors.append(f"{t['id']}: needs a band it carries and a band it never carries")

# (2) CCSD rows.
if FLIGHT not in tiers or set(tiers[FLIGHT]['ccsd_rows']) != high:
    errors.append(f'{FLIGHT}: must cover the CCSD rows rated High and no others, {sorted(high)}')
counted = [r for t in rec['tiers'] for r in t['ccsd_rows']]
for r in sorted(allrows):
    if counted.count(r) != 1:
        errors.append(f'CCSD row {r}: falls in {counted.count(r)} tiers, not one')
for r in sorted(set(counted) - allrows):
    errors.append(f'CCSD row {r}: not in the CCSD')

# (3) The ladder's shape.
others = [t for t in rec['tiers'] if t['id'] != FLIGHT]
for t in others[1:]:
    if (t['carried'], t['treated'], t['never']) != (others[0]['carried'], others[0]['treated'], others[0]['never']):
        errors.append(f"{t['id']}: shares the ladder's other column, so its bands must match {others[0]['id']}")
columns = {FLIGHT: tiers.get(FLIGHT), 'elsewhere': others[0] if others else None}
if [r['rating'] for r in rec['ladder']] != ratings:
    errors.append(f'the ladder must have one row per rating, in order: {ratings}')
for row in rec['ladder']:
    for col, tier in columns.items():
        by = row[col]['by']
        if tier and (by == NEVER) != (row['rating'] in tier['never']):
            errors.append(f"{row['rating']}, {col}: Never carried must match the never band")

# (4) to (6) Roles, delegation, and availability.
people = set(appts['officials'].values()) | {l['holder'] for l in appts['letters']}
roles = rec['roles']
for name, r in roles.items():
    if any(p in name or p in r['title'] for p in people):
        errors.append(f'{name}: names a person, not a role')
for col in columns:
    accepted = [row for row in rec['ladder'] if row[col]['by'] != NEVER]
    for row in accepted:
        if row[col]['by'] not in roles:
            errors.append(f"{row['rating']}, {col}: {row[col]['by']} is not a defined role")
    if accepted and roles.get(accepted[-1][col]['by'], {}).get('authority') != 'own':
        errors.append(f'{col}: the highest rating it accepts must go to the AO')
delegations = {d['id']: d for d in iatt.get('delegations') or []}
for name, r in roles.items():
    if r['authority'] == 'own':
        if r.get('when_unavailable') != 'wait':
            errors.append(f'{name}: the AO\'s requests wait, and nobody stands in')
        continue
    d = delegations.get(r.get('delegation'))
    if not d or d['role'] != name:
        errors.append(f'{name}: cites no delegation the authorization record holds for this role')
        continue
    for col in columns:
        top = ratings.index(d['ceiling'][col])
        for row in rec['ladder']:
            if row[col]['by'] == name and ratings.index(row['rating']) > top:
                errors.append(f"{name}: accepts {row['rating']} in {col}, above the delegation's ceiling of {d['ceiling'][col]}")
    if r.get('when_unavailable') not in ('wait', 'The AO'):
        errors.append(f'{name}: only the AO may stand in for an unavailable acceptor')

# (7) The statement.
st = rec['statement']
for k in ('drafted_by', 'approved_by', 'approved', 'reviewed_with'):
    if not st.get(k):
        errors.append(f'statement: missing {k}')
nxt = st['next_review'] if isinstance(st['next_review'], dt.date) else dt.date.fromisoformat(str(st['next_review']))
if not (clock <= nxt <= clock + dt.timedelta(days=366)):
    errors.append('statement: the next review must not have passed and must fall within a year')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Risk appetite: {len(rec['tiers'])} tiers over Section 1's {len(ratings)} ratings, the flight safety and keys tier on "
      f"CCSD rows {sorted(high)}, {len(roles)} accepting roles with the PMO ISSE inside the AO's delegation, next review {st['next_review']}")
