"""Check the Contingency Plan's roster, coordination, distribution, disclosure, review, and
approval. RC-4.1.1 to RC-4.1.5.

The rules:
  (1) Roster. Every contingency role the SADD names is filled, each has a backup who is
      not its primary, and people are reached at any hour by at least two methods, none of
      which needs the identity provider. The CP's Section 2 table matches the roster.
  (2) Coordination. Every party in the CP's Section 7 table was consulted, on stated
      subjects, and the table matches the register.
  (3) Distribution. Every party consulted holds a copy or the portion that names it, the
      Platform Team, Fleet Operations, and the ISSM hold the whole plan, and a printed copy
      sits at the data center, the alternate site, and each operating site.
  (4) Disclosure. Program counsel and the PSO set the rules, a reportable incident defers
      to the IRP, and each rule names what may be shared, its handling, who releases it,
      and through what. A partner nation hears only through the foreign disclosure
      officer. The CP's sharing table matches the rules.
  (5) Review. The plan is reviewed each year and after every exercise, every holder is
      told of a revision, lessons reach testing and training, and the CP's Periodic Review
      section lists every trigger.
  (6) Approval. The ISSM reviews and the board approves, under a decision the CP's
      Approval section cites, and the policy framework names the plan's owner.

Run from the repository root: python tools/contingency/check.py [plan.yaml] [cp-page]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'plan.yaml'), encoding='utf-8'))
cp = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
fw = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'policy', 'framework.yaml'), encoding='utf-8'))
ROLES = ['Recovery coordinator', 'Restore team', 'Alternate site liaison', 'Telecommunications liaison',
         'Fleet operations authority', 'Authority to declare fallback and activate the alternate site']
errors = []


def section(title):
    m = re.search(rf'^## {re.escape(title)}.*?(?=^## |\Z)', cp, re.S | re.M)
    return m.group(0) if m else ''


def rows(text, cols):
    pat = r'^\| ' + r' \| '.join([r'([^|]+?)'] * cols) + r' \|$'
    return [tuple(c.strip() for c in m) for m in re.findall(pat, text, re.M)
            if not set(m[0].strip()) <= {'-'}]


# (1) The roster.
roster = reg.get('roster') or []
names = [r.get('role') for r in roster]
for role in ROLES:
    if role not in names:
        errors.append(f'roster: no one fills {role}')
for r in roster:
    if not r.get('primary') or not r.get('backup') or r['primary'] == r['backup']:
        errors.append(f"roster: {r.get('role')} needs a primary and a different backup")
c = reg.get('contacts') or {}
methods, never = c.get('methods') or [], c.get('never') or []
if len(methods) < 2 or set(methods) & set(never) or c.get('after_hours') is not True:
    errors.append('roster: at least two methods at any hour, none that needs the identity provider')
for bad in ('email', 'Microsoft Teams'):
    if bad not in never:
        errors.append(f'roster: {bad} needs the identity provider and must be listed as never used')
sec2 = rows(section('2. '), 3)
want2 = [('Role', 'Primary', 'Backup')] + [(r['role'], r['primary'], r['backup']) for r in roster]
if sec2 != want2:
    errors.append("roster: the CP's Section 2 table must match the register")

# (2) Coordination.
coord = reg.get('coordination') or []
for p in coord:
    if not p.get('party') or not p.get('plan') or not p.get('consulted_on'):
        errors.append(f"coordination: {p.get('party')} needs its plan or role and what it was consulted on")
sec7 = section('7. ')
want7 = [('Party', 'Its plan or role', 'Consulted on')] + [(p['party'], p['plan'], p['consulted_on']) for p in coord]
if rows(sec7.split('**Sharing during a disruption.**')[0], 3) != want7:
    errors.append("coordination: the CP's Section 7 table must match the register")

# (3) Distribution.
dist = {d.get('holder'): d.get('portion') for d in reg.get('distribution') or []}
for p in coord:
    if p['party'] not in dist:
        errors.append(f"distribution: {p['party']} was consulted and holds no copy")
for h in (reg.get('owner'), reg.get('fleet_sections'), 'ISSM'):
    if dist.get(h) != 'full':
        errors.append(f'distribution: {h} must hold the whole plan')
for site in ('data center', 'alternate site', 'each operating site'):
    if site not in (reg.get('printed_copies') or []):
        errors.append(f'distribution: a printed copy must sit at the {site}')

# (4) Disclosure.
dis = reg.get('disclosure') or {}
if not {'program counsel', 'PSO'} <= set(dis.get('set_with') or []):
    errors.append('disclosure: program counsel and the PSO set the rules')
if 'IRP' not in str(dis.get('reportable_incident', '')) or 'classified' not in str(dis.get('default', '')):
    errors.append('disclosure: a reportable incident defers to the IRP, and nothing classified is shared')
rules = dis.get('rules') or []
for r in rules:
    if not all(r.get(k) for k in ('recipient', 'may_share', 'handling', 'released_by', 'through')):
        errors.append(f"disclosure: {r.get('recipient')} needs what may be shared, its handling, its releaser, and its path")
    if 'partner' in str(r.get('recipient', '')).lower() and 'foreign disclosure officer' not in str(r.get('through', '')):
        errors.append('disclosure: a partner nation hears only through the foreign disclosure officer')
want_s = [('Recipient', 'May be told', 'Released by', 'Through')] + [(r['recipient'], r['may_share'], r['released_by'], r['through']) for r in rules]
if rows(sec7.split('**Sharing during a disruption.**')[-1], 4) != want_s:
    errors.append("disclosure: the CP's sharing table must match the register")

# (5) Review.
rv = reg.get('review') or {}
if rv.get('cadence') != 'annual' or rv.get('after_every_exercise') is not True or rv.get('notify_holders') is not True or not rv.get('lessons_to'):
    errors.append('review: each year and after every exercise, with every holder told and lessons routed')
periodic = section('Periodic Review and Revision')
for t in rv.get('triggers') or []:
    if t not in periodic:
        errors.append(f"review: the CP's Periodic Review section must list '{t}'")

# (6) Approval.
ap = reg.get('approval') or {}
if ap.get('reviewed_by') != 'ISSM' or ap.get('approved_by') != 'Configuration Control Board':
    errors.append('approval: the ISSM reviews and the Configuration Control Board approves')
dec = str(ap.get('decision', ''))
if not re.fullmatch(r'CCB-(\d{4}-\d{3}|PENDING)', dec) or dec not in section('Approval'):
    errors.append(f"approval: the CP's Approval section must cite the decision {dec}")
if fw['documents']['cp'].get('owner') != reg.get('owner'):
    errors.append(f"approval: the policy framework names {fw['documents']['cp'].get('owner')} as the CP's owner, not {reg.get('owner')}")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(roster)} roles, {len(coord)} parties consulted, {len(dist)} holders, {len(rules)} disclosure rules, '
      f'matched in the Contingency Plan under {dec}.')
