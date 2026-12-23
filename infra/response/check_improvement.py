"""Check the exercise program, the lessons-learned review, and the improvement register.
RS-1.3.1 to RS-1.3.3, RS-3.7.1, and RS-3.7.2.

The rules:
  (1) Exercises. Each year's tabletops cover an aircraft or ground segment scenario and
      an AI scenario. Every tabletop seats the core roles, and each year seats the AO's
      representative, the PSO, and program counsel at least once. Every cycle names a
      packet that exists, opens before it is due, and is held or DATE-PENDING.
  (2) Packets. Each rehearses an incident type the IRP lists, as a severity condition or
      an AI incident type, names a detection or runbook that exists, and forces at least
      one decision. Every AI packet pairs two AI incident types, a cross-domain failure.
  (3) The review. It is triggered by severities 1 and 2 at least, convenes within the
      interval IRP Section 7 states, is blameless, writes findings against detection,
      procedure, and architecture, and sends design findings to the PMO ISSE.
  (4) Items. Each has a unique id, a source of exercise or incident, a source that exists
      (an exercise cycle, or an incident record key), a finding, a target that exists for
      its kind, an owning team, an opened date no later than its due date, and a status.
      A closed item has its closing date and the change that closed it. An architecture
      finding is owned by the PMO ISSE. An exercise item may carry DATE-PENDING as its
      opened date only while its exercise's held date is pending.
  (5) The functional exercise. It runs in the exercise environment the response team
      trains in, operates tools from the SIP's catalog, and seats the owner of every
      related plan, each a role in the contingency roster. Its handoffs leave and enter
      sections the IRP and the Contingency Plan hold, at least one into the Contingency
      Plan, and the fleet joins only by simulator or discussion. Each functional packet
      rehearses an IRP incident type with detections, runbooks, and playbooks that exist,
      each playbook automating one of its runbooks, and seeds injects and mechanics to
      try. Each functional cycle seats the core roles and every related plan owner, and
      every year with a tabletop has a functional cycle.

Run from the repository root:
    python infra/response/check_improvement.py [exercises] [improvements] [irp]
"""
import datetime, glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 3
EX = yaml.safe_load(open(args[0] or os.path.join(HERE, 'exercises.yaml'), encoding='utf-8'))
IM = yaml.safe_load(open(args[1] or os.path.join(HERE, 'improvements.yaml'), encoding='utf-8'))
IRP = open(args[2] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read()
RUNBOOKS = {r['id'] for r in yaml.safe_load(open(os.path.join(HERE, 'runbooks.yaml'), encoding='utf-8'))['runbooks']}
DETECTIONS = {d['name'] for p in glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'detections', '*.yaml'))
              for d in yaml.safe_load(open(p, encoding='utf-8'))['detections']}
WIKI = {os.path.basename(p)[:-3] for p in glob.glob(os.path.join(ROOT, 'tools', 'github', 'wiki', '*.md'))}
PLAYBOOKS = {p['id']: p for p in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'playbooks.yaml'), encoding='utf-8'))['playbooks']}
TRAINING_ENV = yaml.safe_load(open(os.path.join(HERE, 'team.yaml'), encoding='utf-8'))['training']['environment']['name']
ROSTER = {r['role'] for r in yaml.safe_load(open(os.path.join(ROOT, 'tools', 'contingency', 'plan.yaml'), encoding='utf-8'))['roster']}
CATALOG = set(re.findall(r"^    '([\w-]+)': \(", open(os.path.join(ROOT, 'tools', 'sip', 'catalog.py'), encoding='utf-8').read(), re.M))
CP = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read()
CP_SECTIONS = {int(n) for n in re.findall(r'^## (\d+)\. ', CP, re.M)}
TEAMS = {'Platform Team', 'Security Team', 'Security Team (ISSM)', 'Program Office', 'Program Office (PMO ISSE)',
         'IT Operations', 'Fleet Operations', 'Data Team', 'ML Team', 'Mission teams'}
errors = []


def section(n):
    m = re.search(rf'^## {n}\. .*?(?=^## |\Z)', IRP, re.M | re.S)
    return m.group(0) if m else ''


SECTIONS = {int(n) for n in re.findall(r'^## (\d+)\. ', IRP, re.M)}
sev_table = section(2).split('**AI incident types.**')[0]
SEVERITIES = {int(n) for n in re.findall(r'^\| (\d) \|', sev_table, re.M)}
CONDITIONS = {c.strip() for row in re.findall(r'^\| \d \| ([^|]+)\|', sev_table, re.M) for c in row.split('.') if c.strip()}
ai_table = section(2).split('**AI incident types.**', 1)[-1].split('**Declaring', 1)[0]
AI_TYPES = {m.strip() for m in re.findall(r'^\| ([^|]+)\|', ai_table, re.M)} - {'Incident type ', 'Incident type', '---'}
AI_TYPES = {t for t in AI_TYPES if not t.startswith('-')}

# (2) Packets.
prog = EX.get('program') or {}
packets = {p['id']: p for p in EX.get('packets') or []}
for pid, p in packets.items():
    types = [p.get('incident_type')] + list(p.get('also_types') or [])
    for t in types:
        if t not in AI_TYPES and t not in CONDITIONS:
            errors.append(f'{pid}: rehearses {t!r}, which the IRP lists as neither a severity condition nor an AI incident type')
    if p.get('kind') == 'ai' and len([t for t in types if t in AI_TYPES]) < 2:
        errors.append(f'{pid}: an AI packet pairs two AI incident types, so the room rehearses a cross-domain failure')
    for d in p.get('detections') or []:
        if d not in DETECTIONS:
            errors.append(f'{pid}: names the detection {d!r}, which does not exist')
    for r in p.get('runbooks') or []:
        if r not in RUNBOOKS:
            errors.append(f'{pid}: names the runbook {r}, which does not exist')
    if not (p.get('detections') or p.get('runbooks')):
        errors.append(f'{pid}: names no detection or runbook, so it rehearses nothing KESTREL has built')
    if not p.get('decisions'):
        errors.append(f'{pid}: forces no decision')
    if p.get('kind') not in prog.get('kinds_each_year', []):
        errors.append(f"{pid}: its kind {p.get('kind')!r} is not one the program runs")

# (1) Exercises.
by_year = {}
for c in EX.get('cycles') or []:
    cid = c.get('id', '?')
    p = packets.get(c.get('packet'))
    if not p:
        errors.append(f"{cid}: names the packet {c.get('packet')!r}, which does not exist")
        continue
    if not isinstance(c.get('opens'), datetime.date) or not isinstance(c.get('due'), datetime.date) or c['opens'] >= c['due']:
        errors.append(f'{cid}: needs an opening date before its due date')
        continue
    if c.get('held') != 'DATE-PENDING' and not isinstance(c.get('held'), datetime.date):
        errors.append(f'{cid}: held must be a date or DATE-PENDING')
    for role in prog.get('core_roles') or []:
        if role not in (c.get('roles') or []):
            errors.append(f'{cid}: does not seat the {role}')
    y = by_year.setdefault(c['due'].year, {'kinds': set(), 'roles': set()})
    y['kinds'].add(p['kind'])
    y['roles'] |= set(c.get('roles') or [])
for year, y in sorted(by_year.items()):
    for k in prog.get('kinds_each_year') or []:
        if k not in y['kinds']:
            errors.append(f'{year}: no tabletop runs a {k} scenario')
    for role in prog.get('yearly_roles') or []:
        if role not in y['roles']:
            errors.append(f'{year}: no tabletop seats {role}')
if not by_year:
    errors.append('the exercise program schedules no tabletop')

# (5) The functional exercise.
fx = EX.get('functional') or {}
if fx.get('environment') != TRAINING_ENV:
    errors.append(f"the functional exercise runs in {fx.get('environment')!r}, not the exercise environment team.yaml names")
for t in fx.get('tools') or []:
    if t not in CATALOG:
        errors.append(f'the functional exercise operates {t!r}, which the SIP catalog does not name')
if not fx.get('tools'):
    errors.append('the functional exercise operates no real tool')
owners = []
for o in fx.get('related_plan_owners') or []:
    if o.get('role') not in ROSTER:
        errors.append(f"the related plan owner {o.get('role')!r} is not a role in the contingency roster")
    if o.get('plan') not in WIKI:
        errors.append(f"the related plan {o.get('plan')!r} is not a wiki page")
    owners.append(o.get('role'))
if not owners:
    errors.append('the functional exercise seats no related plan owner')
if fx.get('fleet_participation') not in ('simulator', 'discussion'):
    errors.append('the fleet joins the functional exercise only by simulator or discussion')
into_cp = False
for h in fx.get('handoffs') or []:
    for end in (h.get('from'), h.get('to')):
        m = re.fullmatch(r'(IRP|CP) Section (\d+)', str(end))
        if not m or int(m.group(2)) not in (SECTIONS if m.group(1) == 'IRP' else CP_SECTIONS):
            errors.append(f'the handoff {end!r} is not a section of the IRP or the Contingency Plan')
    into_cp = into_cp or str(h.get('to', '')).startswith('CP ')
    if not h.get('does'):
        errors.append(f"the handoff from {h.get('from')} says nothing the responders do")
if not into_cp:
    errors.append('no functional handoff enters the Contingency Plan')
fpackets = {p['id']: p for p in EX.get('functional_packets') or []}
for pid, p in fpackets.items():
    t = p.get('incident_type')
    if t not in AI_TYPES and t not in CONDITIONS:
        errors.append(f'{pid}: rehearses {t!r}, which the IRP lists as neither a severity condition nor an AI incident type')
    for d in p.get('detections') or []:
        if d not in DETECTIONS:
            errors.append(f'{pid}: names the detection {d!r}, which does not exist')
    for r in p.get('runbooks') or []:
        if r not in RUNBOOKS:
            errors.append(f'{pid}: names the runbook {r}, which does not exist')
    for b in p.get('playbooks') or []:
        if b not in PLAYBOOKS:
            errors.append(f'{pid}: runs the playbook {b}, which does not exist')
        elif PLAYBOOKS[b].get('runbook') not in (p.get('runbooks') or []):
            errors.append(f'{pid}: runs {b}, which automates none of its runbooks')
    if not (p.get('detections') and p.get('runbooks') and p.get('playbooks')):
        errors.append(f'{pid}: a functional packet names detections, runbooks, and playbooks')
    if not (p.get('seeded') and p.get('mechanics')):
        errors.append(f'{pid}: a functional packet seeds injects and names the mechanics it tries')
fyears = set()
fcycles = {}
for c in EX.get('functional_cycles') or []:
    cid = c.get('id', '?')
    fcycles[cid] = c
    if c.get('packet') not in fpackets:
        errors.append(f"{cid}: names the functional packet {c.get('packet')!r}, which does not exist")
    if not isinstance(c.get('opens'), datetime.date) or not isinstance(c.get('due'), datetime.date) or c['opens'] >= c['due']:
        errors.append(f'{cid}: needs an opening date before its due date')
        continue
    if c.get('held') != 'DATE-PENDING' and not isinstance(c.get('held'), datetime.date):
        errors.append(f'{cid}: held must be a date or DATE-PENDING')
    for role in list(prog.get('core_roles') or []) + owners:
        if role not in (c.get('roles') or []):
            errors.append(f'{cid}: does not seat the {role}')
    fyears.add(c['due'].year)
for year in sorted(set(by_year) - fyears):
    errors.append(f'{year}: no functional exercise is scheduled')

# (3) The review.
rv = IM.get('review') or {}
for s in (1, 2):
    if s not in (rv.get('trigger_severities') or []):
        errors.append(f'the review must follow every severity {s} incident')
for s in rv.get('trigger_severities') or []:
    if s not in SEVERITIES:
        errors.append(f'the review names severity {s}, which the IRP does not define')
m = re.search(r'review within (\d+) business days', section(7))
if not m or rv.get('convene_within_business_days') != int(m.group(1)):
    errors.append(f"the review convenes within {rv.get('convene_within_business_days')} business days, which IRP Section 7 does not state")
if rv.get('format') != 'blameless':
    errors.append('the review must be blameless')
for t in ('detection', 'procedure', 'architecture'):
    if t not in (rv.get('finding_targets') or []):
        errors.append(f'the review must write findings against the {t}')
if rv.get('design_findings_to') != 'Program Office (PMO ISSE)':
    errors.append('design findings must go to the PMO ISSE')

# (4) Items.
held = {c['id']: c.get('held') for c in (EX.get('cycles') or []) + (EX.get('functional_cycles') or [])}
cycles = set(held)
seen = set()
for it in IM.get('items') or []:
    iid = it.get('id', '?')
    if iid in seen:
        errors.append(f'{iid}: two items share the id')
    seen.add(iid)
    src, ref = it.get('source'), str(it.get('source_ref', ''))
    if src == 'exercise' and ref not in cycles:
        errors.append(f'{iid}: comes from exercise {ref!r}, which exercises.yaml does not schedule')
    elif src == 'incident' and not re.fullmatch(r'INC-\d{4}-\d{4}', ref):
        errors.append(f'{iid}: comes from incident {ref!r}, which is not an incident record key')
    elif src not in ('exercise', 'incident'):
        errors.append(f'{iid}: its source must be exercise or incident')
    kind, target = it.get('target_kind'), str(it.get('target', ''))
    ok = {'runbook': target in RUNBOOKS, 'irp-section': target.isdigit() and int(target) in SECTIONS,
          'detection': target in DETECTIONS, 'procedure': target in WIKI,
          'architecture': re.fullmatch(r'[A-Z]{2}-\d+\.\d+', target) is not None}.get(kind)
    if not ok:
        errors.append(f'{iid}: its target {target!r} is not a {kind} that exists')
    if kind == 'architecture' and it.get('owner') != 'Program Office (PMO ISSE)':
        errors.append(f'{iid}: an architecture finding is owned by the PMO ISSE')
    if it.get('owner') not in TEAMS:
        errors.append(f"{iid}: its owner {it.get('owner')!r} is not a KESTREL team")
    if not it.get('finding'):
        errors.append(f'{iid}: states no finding')
    if it.get('opened') == 'DATE-PENDING' and src == 'exercise' and held.get(ref) == 'DATE-PENDING':
        if not isinstance(it.get('due'), datetime.date):
            errors.append(f'{iid}: needs a due date')
    elif not isinstance(it.get('opened'), datetime.date) or not isinstance(it.get('due'), datetime.date) or it['opened'] > it['due']:
        errors.append(f'{iid}: needs an opened date no later than its due date')
    if it.get('status') == 'closed':
        if not isinstance(it.get('closed'), datetime.date) or not it.get('closed_by'):
            errors.append(f'{iid}: a closed item needs its closing date and the change that closed it')
    elif it.get('status') != 'open':
        errors.append(f'{iid}: its status must be open or closed')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(packets)} scenario packets, {len(EX.get('cycles') or [])} tabletops, {len(fcycles)} functional exercises, "
      f"and {len(IM.get('items') or [])} improvement items, all consistent")
