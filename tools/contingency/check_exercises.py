"""Check the contingency plan exercise register. RC-3.3.1 to RC-3.3.3.

The rules:
  (1) Full-scale. It runs each year from the alternate site, after the POA&M item that
      builds the Arizona prerequisites completes, and its rehearsal does not count as the
      exercise. Its scope fails over every system staged at the alternate site, it
      includes failback, and its success criteria hold each objective's recovery time and
      point from the business impact analysis, measured into the objective validation
      register.
  (2) Tabletop. It runs every half year, facilitated by someone outside the contingency
      roster, and tests activation authority, recovery order, and handoffs. Each record
      names its scenario, the decisions reached, and findings that exist.
  (3) Findings. Each is logged against a CP section, a procedure, an architecture element,
      or an objective, has an owner, and is due before its exercise's next cycle. A closed
      CP finding names text the CP now holds, an architecture finding names a POA&M item
      due no later than it, and no open finding is past due on the demo clock.
  (4) The CP's Section 5 states the exercises, the planned window, and how findings close.

Run from the repository root: python tools/contingency/check_exercises.py [exercises.yaml] [cp-page]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
REG = yaml.safe_load(open(args[0] or os.path.join(HERE, 'exercises.yaml'), encoding='utf-8'))
CP = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


ALT = y('tools', 'contingency', 'alternate-site.yaml')
BIA = y('infra', 'inventory', 'business-impact.yaml')
PLAN = y('tools', 'contingency', 'plan.yaml')
POAM = {i['id']: i for i in y('tools', 'poam', 'poam.yaml')['items']}
CLOCK = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = []


def date(v):
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        return None


# (1) Full-scale.
fs = REG.get('full_scale') or {}
if fs.get('cadence') != 'Periodic (Annual)':
    errors.append('full_scale: runs each year')
item = POAM.get(fs.get('prerequisite')) or {}
start, end, due = (date((fs.get('window') or {}).get('start')), date((fs.get('window') or {}).get('end')), date(fs.get('cycle_due')))
if not item:
    errors.append('full_scale: its prerequisite must be a POA&M item')
elif not start or start <= date(item.get('scheduled_completion')):
    errors.append(f"full_scale: is planned after {fs.get('prerequisite')} completes on {item.get('scheduled_completion')}")
if not (start and end and due and start <= end <= due):
    errors.append('full_scale: its window must end before its cycle is due')
if fs.get('status') == 'planned' and fs.get('performed'):
    errors.append('full_scale: a planned exercise records no results')
if 'alternate site' not in str(fs.get('run_from')).lower():
    errors.append('full_scale: runs from the alternate site, with the people who would staff it')
staged = {s['system'] for s in ALT.get('staged') or []}
mine = set((fs.get('scope') or {}).get('alternate_site') or [])
for s in sorted(staged - mine):
    errors.append(f'full_scale: {s} is staged at the alternate site, so the exercise fails it over')
for s in sorted(mine - staged):
    errors.append(f'full_scale: {s} is not staged at the alternate site')
if fs.get('failback') is not True:
    errors.append('full_scale: includes failback')
succ = ' '.join(fs.get('success') or [])
for need in ('within 4 hours', '15 minutes', 'within 24 hours', 'Failback'):
    if need not in succ:
        errors.append(f'full_scale: its success criteria must hold {need!r}')
obj = BIA.get('objectives') or {}
if (obj.get('4h') or {}).get('rto') != 240 or (obj.get('4h') or {}).get('rpo') != 15 or (obj.get('24h') or {}).get('rto') != 1440:
    errors.append("full_scale: its criteria must follow the business impact analysis's recovery times and points")
if not os.path.isfile(os.path.join(ROOT, str(fs.get('measurements_to')))):
    errors.append('full_scale: its measurements go to the objective validation register')

# (2) Tabletop.
tt = REG.get('tabletop') or {}
if tt.get('cadence') != 'Periodic (Semi-Annual)':
    errors.append('tabletop: runs every half year')
if set(tt.get('tests') or []) != {'activation authority', 'recovery order', 'handoffs'}:
    errors.append('tabletop: tests activation authority, recovery order, and handoffs')
roster = ' '.join(f"{r['primary']} {r['backup']}" for r in PLAN['roster'])
fac = str(tt.get('facilitator', ''))
if not fac.startswith('The ISSM') or 'ISSM' in roster:
    errors.append('tabletop: the facilitator holds no contingency role')
nexts = [date(d) for d in tt.get('next_due') or []]
if len(nexts) < 2 or None in nexts or (nexts[1] - nexts[0]).days > 184:
    errors.append('tabletop: names its next two cycles, no more than half a year apart')
finding_ids = {f['id'] for f in REG.get('findings') or []}
for r in tt.get('records') or []:
    if not r.get('scenario') or 'Notional' not in r['scenario'] or not r.get('injects'):
        errors.append(f"{r.get('id')}: needs its Notional scenario and injects")
    for f in r.get('findings') or []:
        if f not in finding_ids:
            errors.append(f"{r.get('id')}: names finding {f}, which is not logged")

# (3) Findings.
headings = set(re.findall(r'^## (\d+\. .+)$', CP, re.M))
next_due = {r['id']: nexts[0] for r in tt.get('records') or [] if nexts and nexts[0]}
for f in REG.get('findings') or []:
    fid, tgt = f.get('id'), f.get('target') or {}
    d = date(f.get('due'))
    if not f.get('owner') or not d:
        errors.append(f'{fid}: needs an owner and a due date')
        continue
    limit = next_due.get(f.get('exercise')) or due
    if limit and d > limit:
        errors.append(f"{fid}: is due {d}, after its exercise's next cycle on {limit}")
    if f.get('status') == 'open' and d < CLOCK:
        errors.append(f'{fid}: is past due on the demo clock')
    if f.get('status') not in ('open', 'closed'):
        errors.append(f'{fid}: is open or closed')
    kind = tgt.get('kind')
    if kind == 'cp-section':
        if tgt.get('ref') not in headings:
            errors.append(f"{fid}: {tgt.get('ref')!r} is not a CP section")
        if f.get('status') == 'closed' and (not f.get('closed_by') or str(f.get('marker')) not in CP):
            errors.append(f'{fid}: closed, so the CP must now hold what changed')
    elif kind == 'architecture':
        p = POAM.get(tgt.get('poam')) or {}
        if not p or date(p.get('scheduled_completion')) > d:
            errors.append(f'{fid}: an architecture finding is carried by a POA&M item due no later than the finding')
    elif kind == 'objective':
        if not tgt.get('gap'):
            errors.append(f'{fid}: a missed objective is carried as a gap in the objective validation register')
    elif kind == 'procedure':
        if not tgt.get('ref'):
            errors.append(f'{fid}: names the procedure it changes')
    else:
        errors.append(f'{fid}: is logged against a CP section, a procedure, an architecture element, or an objective')
    if f.get('status') == 'closed' and not f.get('closed_by'):
        errors.append(f'{fid}: closes only with what changed')

# (4) The CP's Section 5.
m = re.search(r'^## 5\. .*?(?=^## |\Z)', CP, re.S | re.M)
sec5 = m.group(0) if m else ''
for need in ('**Failover exercises.**', '**Tabletops.**', '**Exercise findings.**', 'RC-3.3.1 to RC-3.3.3',
             str(start), 'does not count as this exercise', 'Failback'):
    if need not in sec5:
        errors.append(f"the CP's Section 5 must hold {need!r}")

if errors:
    sys.exit('Exercise check failed:\n  ' + '\n  '.join(errors))
print(f"Exercises: the full-scale failover planned {start} after {fs['prerequisite']}, {len(tt.get('records') or [])} tabletop recorded, "
      f"and {len(finding_ids)} findings logged, matched in the Contingency Plan")
