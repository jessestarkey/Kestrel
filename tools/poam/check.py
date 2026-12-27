"""Check the Plan of Action and Milestones against its procedure. RK-1.8.1 to RK-1.8.3.

The rules, from the RK-1.8 design and the procedure on the Plan of Action and Milestones
wiki page:
  (1) Every item has a unique ID and the fields CA-5 names: the weakness, its source
      finding, the controls it bears on, its severity, an owning team, the resources the
      fix needs, dated milestones, and a scheduled completion date.
  (2) Each control is in the SCTM, each owner is a performer team with its own directory
      unit that the SIP assigns work to, and each
      source is one the procedure lists.
  (3) Milestones run in date order and end on or before the scheduled completion date.
  (4) A slip is escalated before it happens. No open milestone or completion date has
      passed, each rebaseline was recorded on or before the date it moved, and an item
      whose completion date moved is Delayed.
  (5) A VPMP finding that will miss its deadline was opened on or before that deadline.
  (6) A Completed item was verified by an ISSO whose appointment letter was in force that
      day, from outside the owning team, by the method that found the weakness, with its
      evidence filed in the evidence repository.
  (7) Each milestone holds only its due date, its action as text, and its done date, and
      each source only its kind, its reference as text, and a VPMP deadline, so a comma
      in an unquoted value cannot split it into keys (SAR-2030-003, ASR-2030-01-F07).
  (8) Every finding in the AI Cyber T&E registers whose due date has passed, unless it
      was validated by that date, has an item citing it as its AI Cyber T&E source, or a
      granted risk acceptance that names it (SAR-2030-003).
  (9) Every finding in each Security Assessment Report the program has received has an
      item citing it as its SAR source, or a granted risk acceptance that names it, so
      the OSCAL POA&M in the package holds every SAR weakness (RAR-2029-01 R-5).

Run from the repository root: python tools/poam/check.py [poam.yaml]
"""
import datetime, glob, json, os, re, sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tools', 'poam', 'poam.yaml')
reg = yaml.safe_load(open(REG, encoding='utf-8'))
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
units = open(os.path.join(ROOT, 'infra', 'identity', 'entra', 'kestrel.auto.tfvars'), encoding='utf-8').read().split('units = {')[1].split('\n}')[0]
teams = {u for u in re.findall(r'^  "([^"]+)"', units, re.M) if u in {re.split(r',| \(', o['team'])[0] for o in deps['outcomes']}}
sctm = set(re.findall(r'^\| ([A-Z]{2}-\d+(?:\(\d+\))?) \| ', open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read(), re.M))
SOURCES = {'SAR', 'Penetration test', 'Continuous monitoring', 'STIG', 'VPMP deadline', 'AI Cyber T&E', 'CSSP directive',
           'Inspection', 'Audit', 'Requirement gap'}
METHODS = {'scan', 'test', 'inspection', 'review'}
SEVERITIES = {'Critical', 'High', 'Medium', 'Low'}
FIELDS = ('id', 'weakness', 'source', 'method', 'controls', 'severity', 'owner', 'resources', 'opened', 'milestones', 'scheduled_completion', 'status')
# The AI Cyber T&E registers that record findings with due dates, and the SARs received.
# The test points both at its own samples through the environment.
TE = os.environ.get('POAM_TE_REGISTERS', os.pathsep.join(os.path.join(ROOT, 'tools', 'ai', f) for f in ('jailbreak.yaml', 'injection.yaml'))).split(os.pathsep)
SARS = os.environ.get('POAM_SARS', os.pathsep.join(sorted(glob.glob(os.path.join(ROOT, 'evidence', 'RK', 'RK-1', 'RK-1.6', 'RK-1.6.1', 'delivery-sar*.yaml'))))).split(os.pathsep)
TE, SARS = [f for f in TE if f], [f for f in SARS if f]
acceptances = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'risk', 'acceptances.yaml'), encoding='utf-8')).get('acceptances') or []
appointments = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'appointments', 'register.yaml'), encoding='utf-8'))['letters']
errors = []


def issos_on(date):
    """The ISSOs whose appointment letters were in force on a date, from the appointment register."""
    def ends(l):
        end = l.get('ended') or (l.get('change') or {}).get('date')
        return datetime.date.fromisoformat(str(end)) if end else datetime.date.max
    return {l['holder'] for l in appointments if l['role'] == 'ISSO' and datetime.date.fromisoformat(str(l['effective'])) <= date < ends(l)}


def day(v):
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


seen = set()
for it in reg.get('items') or []:
    iid = it.get('id', '?')
    missing = [f for f in FIELDS if not it.get(f)]
    if missing:
        errors.append(f"{iid}: missing {', '.join(missing)}")
        continue
    # (1) and (2)
    if not re.fullmatch(r'POAM-\d{4}-\d{3}', iid) or iid in seen:
        errors.append(f'{iid}: IDs are POAM-year-number and unique')
    seen.add(iid)
    src = it['source']
    if src.get('kind') not in SOURCES or not src.get('ref'):
        errors.append(f"{iid}: the source must be one the procedure lists, with the finding's reference")
    if it['method'] not in METHODS or it['severity'] not in SEVERITIES or it['status'] not in ('Ongoing', 'Delayed', 'Completed'):
        errors.append(f'{iid}: method, severity, or status is not one the procedure allows')
    for c in it['controls']:
        if c not in sctm:
            errors.append(f'{iid}: {c} is not in the SCTM')
    if it['owner'] not in teams:
        errors.append(f"{iid}: {it['owner']} is not a team the SIP assigns work to")
    opened = day(it['opened'])
    if opened > clock:
        errors.append(f'{iid}: opened after the demo clock')
    # (3)
    dues = [day(m['due']) for m in it['milestones']]
    end = day(it['scheduled_completion'])
    if dues != sorted(dues) or dues[-1] > end or dues[0] < opened:
        errors.append(f'{iid}: milestones must run in order, after the item opens and by its scheduled completion')
    # (4)
    done = it['status'] == 'Completed'
    for m in it['milestones']:
        if not m.get('done') and not done and day(m['due']) < clock:
            errors.append(f"{iid}: the milestone due {m['due']} has passed with no escalation")
    if not done and end < clock:
        errors.append(f'{iid}: the scheduled completion has passed with no escalation')
    for r in it.get('rebaselines') or []:
        if not (day(r['date']) <= day(r['from']) < day(r['to'])) or day(r['date']) > clock or not r.get('reason'):
            errors.append(f'{iid}: each rebaseline is recorded, with a reason, on or before the date it moves, and moves it later')
    if any(r.get('field') == 'scheduled_completion' for r in it.get('rebaselines') or []) and it['status'] == 'Ongoing':
        errors.append(f'{iid}: its completion date moved, so it is Delayed')
    # (5)
    if src.get('kind') == 'VPMP deadline' and (not src.get('deadline') or opened > day(src['deadline'])):
        errors.append(f'{iid}: a finding that will miss its VPMP deadline is opened on or before the deadline')
    # (6)
    if done:
        cl = it.get('closure') or {}
        ok = cl.get('date') and opened <= day(cl['date']) <= clock
        ok = ok and issos_on(day(cl['date'])) >= {cl.get('verified_by')} and cl.get('verifier_team') and cl['verifier_team'] != it['owner']
        ok = ok and cl.get('method') == it['method']
        ok = ok and str(cl.get('evidence', '')).startswith('evidence/') and os.path.exists(os.path.join(ROOT, cl['evidence']))
        if not ok:
            errors.append(f'{iid}: closure needs an ISSO appointed on the closure date and outside the owning team, the original method, and evidence in the repository')

# (7)
for it in reg.get('items') or []:
    for m in it.get('milestones') or []:
        if set(m) - {'due', 'action', 'done'} or not isinstance(m.get('action'), str) or None in m.values():
            errors.append(f"{it.get('id', '?')}: a milestone holds only due, action, and done, so quote an action that has a comma: {m}")
    src = it.get('source') or {}
    if set(src) - {'kind', 'ref', 'deadline'} or not isinstance(src.get('ref'), str) or None in src.values():
        errors.append(f"{it.get('id', '?')}: a source holds only kind, ref, and deadline, so quote a reference that has a comma: {src}")


def findings(x):
    """Every finding entry, a mapping with an ID and a due date, anywhere in a register."""
    if isinstance(x, dict):
        if x.get('id') and x.get('due') and ('state' in x or 'run' in x):
            yield x
        for v in x.values():
            yield from findings(v)
    elif isinstance(x, list):
        for v in x:
            yield from findings(v)


def cited(kind, fid):
    if any(i.get('source', {}).get('kind') == kind and re.search(rf'\b{re.escape(fid)}\b', str(i['source'].get('ref', '')))
           for i in reg.get('items') or []):
        return True
    return any(a.get('status') == 'granted' and re.search(rf'\b{re.escape(fid)}\b', yaml.safe_dump(a)) for a in acceptances)


# (8)
for f in TE:
    for x in findings(yaml.safe_load(open(f, encoding='utf-8'))):
        val = (x.get('validation') or {}).get('date')
        validated = val not in (None, 'DATE-PENDING') and day(val) <= day(x['due'])
        if day(x['due']) < clock and not validated and not cited('AI Cyber T&E', x['id']):
            errors.append(f"{x['id']}: passed its due date of {x['due']} with no POA&M item or risk acceptance")
# (9)
for f in SARS:
    sar = yaml.safe_load(open(f, encoding='utf-8'))
    for x in sar.get('findings') or []:
        if not cited('SAR', x['id']):
            errors.append(f"{x['id']}: a finding of {sar.get('record')} with no POA&M item or risk acceptance")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
items = reg.get('items') or []
print(f"POA&M: {len(items)} items, {sum(i['status'] != 'Completed' for i in items)} open, each with its CA-5 fields, "
      'milestones in order, no unescalated slip, every closure verified with its evidence filed, '
      'and every past-due T&E finding and SAR finding carried')
