"""Check KESTREL's threat intelligence program. RK-2.1.1 and RK-2.1.2.

The rules:
  (1) Every requirement states its question and the decision an answer would change.
  (2) Every source answers at least one requirement, names its kind, its path, its
      handling, and its cost, and any flow it names exists. A source drawn from classified
      products takes releasable content only, through the cleared point of contact.
  (3) Every requirement has a source.
  (4) Each kind of source, government, open-source, commercial, and community, is used
      through a source or declined with its reason.
  (5) Sources are reviewed each year, a source is dropped on a stated rule, and recurring
      cost is reviewed at renewal.
  (6) The analyst function is defined by position. It names its team, the role
      accountable for it, how it is staffed, the share of a position it takes and why,
      the skills and clearance it needs, access only through groups the identity
      baseline defines, its training curriculum, and who tasks it.
  (7) The Risk Management Program Charter's Section 3 lists the same requirements, in
      order, and the same sources with the requirements each answers.

Run from the repository root: python tools/risk/check_threat_intel.py [register] [charter-page]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'threat-intel.yaml'), encoding='utf-8'))
charter = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Risk-Management-Program-Charter.md'),
               encoding='utf-8').read().replace('\r\n', '\n')
flows = set(re.findall(r'^\| (F\d+) \|', open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read(), re.M))
groups = {g['group'] for g in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'roles.yaml'), encoding='utf-8'))['groups']}
curricula = {c['id'] for c in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'training.yaml'), encoding='utf-8'))['curricula']}
KINDS = ['government', 'open-source', 'commercial', 'community']
STAFFING = {'internal', 'parent organization', 'service'}
errors = []

# (1) Requirements.
reqs = reg.get('requirements') or []
ids = [r.get('id') for r in reqs]
if len(set(ids)) != len(ids):
    errors.append('requirement IDs must be unique')
for r in reqs:
    if not r.get('question') or not r.get('changes'):
        errors.append(f"requirement {r.get('id')}: needs its question and the decision an answer changes")

# (2) and (3) Sources.
cats = reg.get('categories') or {}
answered = set()
sources = reg.get('sources') or []
for s in sources:
    sid = s.get('id', '?')
    if cats.get(s.get('category')) != 'used':
        errors.append(f"{sid}: its kind {s.get('category')} is not one the program uses")
    ans = s.get('answers') or []
    if not ans or any(a not in ids for a in ans):
        errors.append(f'{sid}: must answer at least one requirement, and only requirements that exist')
    answered |= set(ans)
    for k in ('name', 'reaches_kestrel', 'handling', 'cost'):
        if not s.get(k):
            errors.append(f'{sid}: needs its {k}')
    if s.get('flow') and s['flow'] not in flows:
        errors.append(f"{sid}: flow {s['flow']} is not in the System Description's flow table")
    if s.get('releasable_only') is not None or 'intelligence' in str(s.get('name', '')).lower():
        if s.get('releasable_only') is not True or 'cleared' not in str(s.get('reaches_kestrel', '')):
            errors.append(f'{sid}: a source drawn from classified products takes releasable content only, through the cleared point of contact')
for i in ids:
    if i not in answered:
        errors.append(f'requirement {i}: no source answers it')

# (4) Kinds of source.
for k in KINDS:
    v = str(cats.get(k, ''))
    if v != 'used' and not (v.startswith('declined') and len(v) > len('declined. ')):
        errors.append(f'{k}: each kind of source is used or declined with its reason')
    if v == 'used' and not any(s.get('category') == k for s in sources):
        errors.append(f'{k}: marked used, but no source is of that kind')

# (5) Review.
rv = reg.get('review') or {}
if rv.get('cadence') != 'annual' or not rv.get('drop_when') or rv.get('cost_at_renewal') is not True:
    errors.append('sources are reviewed each year, dropped on a stated rule, and costed at renewal')

# (6) The analyst function.
an = reg.get('analyst') or {}
for k in ('position', 'team', 'accountable', 'holder', 'produces', 'skills', 'clearance', 'tasking'):
    if not an.get(k):
        errors.append(f'analyst: needs its {k}')
if an.get('staffing') not in STAFFING:
    errors.append(f'analyst: staffing must be one of {sorted(STAFFING)}')
share = an.get('share_of_position')
if not isinstance(share, (int, float)) or not 0 < share <= 1:
    errors.append('analyst: the share of a position must be above 0 and at most 1')
elif share < 1 and not an.get('share_why'):
    errors.append('analyst: a function below a whole position says so and why')
if not an.get('access') or any(g not in groups for g in an['access']):
    errors.append('analyst: access only through groups in roles.yaml')
if an.get('training') not in curricula:
    errors.append(f"analyst: training {an.get('training')} is not a curriculum in training.yaml")

# (7) The charter's Section 3.
sec = re.search(r'^## 3\. .*?(?=^## |\Z)', charter, re.S | re.M)
sec = sec.group(0) if sec else ''
listed = re.findall(r'^(\d+)\. (.+)$', sec, re.M)
if [(str(r['id']), r['question']) for r in reqs] != [(n, q.strip()) for n, q in listed]:
    errors.append("the charter's Section 3 must list the register's requirements, in order")
rows = {m[0]: m[1] for m in re.findall(r'^\| ([^|]+?) \| ([\d, ]+) \| [^|]+ \|$', sec, re.M)}
want = {s['name']: ', '.join(str(a) for a in s['answers']) for s in sources}
if rows != want:
    errors.append(f"the charter's Section 3 source table must match the register: it lists {rows}")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(reqs)} requirements, {len(sources)} sources, every kind used or declined, and the analyst function '
      f"at {an['share_of_position']} of a position, matched in the charter.")
