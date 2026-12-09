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

Run from the repository root: python tools/poam/check.py [poam.yaml]
"""
import datetime, json, os, re, sys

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

if errors:
    print('\n'.join(errors))
    sys.exit(1)
items = reg.get('items') or []
print(f"POA&M: {len(items)} items, {sum(i['status'] != 'Completed' for i in items)} open, each with its CA-5 fields, "
      'milestones in order, no unescalated slip, and every closure verified with its evidence filed')
