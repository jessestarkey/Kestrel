"""Check the authorization to operate record. GV-5.7.2 and GV-5.7.3.

The rules:
  (1) The decision was made on or before the demo clock, takes effect on or after that
      day, and ends after it. Its record exists, and the adjudication log holds the same
      decision as determined on that date and to that end.
  (2) The interim authorization record shows itself ended by this decision on its date,
      with every one of its conditions closed, since the decision ruled on each.
  (3) Every exclusion and hold point names what releases it and a condition of this
      record. A hold point released names the date and the AO's record, on or before the
      clock, and one requested names a date on or before the clock.
  (4) Every condition has a unique ID, an owner the SIP assigns work to, a due date by
      the authorization's end, and a status of Open or Closed. A closed condition has its
      closing date on or before the clock. One that rests on a POA&M item names an item
      that exists, and that item is scheduled to finish by the condition's due date.
  (5) Each step of an open condition names its action, an owner the SIP assigns work to,
      and a date by the condition's own. A step done has its date on or before the clock
      and a record that exists. An open step is not past its date.
  (6) Each risk the AO accepts by name sits in the risk register with the score the AO
      accepted, and its acceptance runs no later than the authorization. An acceptance
      whose date has passed on the clock names the record that ended it or extended it.

Run from the repository root:
    python tools/authorization/check_ato.py [ato.yaml] [adjudication.yaml] [iatt.yaml]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:]


def load(i, default):
    return yaml.safe_load(open(args[i] if len(args) > i else default, encoding='utf-8'))


rec = load(0, os.path.join(HERE, 'ato.yaml'))
adjudication = {x['id']: x for x in load(1, os.path.join(HERE, 'adjudication.yaml'))['decisions']}
iatt = load(2, os.path.join(HERE, 'iatt.yaml'))
poam = {i['id']: i for i in (yaml.safe_load(open(os.path.join(ROOT, 'tools', 'poam', 'poam.yaml'), encoding='utf-8')).get('items') or [])}
risks = {r['id']: r for r in yaml.safe_load(open(os.path.join(ROOT, 'tools', 'risk', 'register.yaml'), encoding='utf-8')).get('risks') or []}
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
teams = {re.split(r',| \(', o['team'])[0] for o in deps['outcomes']}


def day(v):
    try:
        return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))
    except ValueError:
        return None


def exists(p):
    return bool(p) and os.path.exists(os.path.join(ROOT, p))


errors = []
d = rec['decision']
decided, effective, ends = day(d.get('decided')), day(d.get('effective')), day(d.get('ends'))
# (1)
if not decided or not effective or not ends or not (decided <= effective < ends) or decided > clock:
    errors.append('(1) the decision is made on or before the clock, takes effect on or after that day, and ends after it')
if not exists(d.get('record')):
    errors.append(f"(1) the decision's record {d.get('record')} does not exist")
log = adjudication.get(d.get('id')) or {}
if log.get('status') != 'determined' or day(log.get('determined')) != decided or day(log.get('ends')) != ends:
    errors.append(f"(1) the adjudication log does not show {d.get('id')} determined on {d.get('decided')} to {d.get('ends')}")
# (2)
ended = (iatt.get('decision') or {}).get('ended') or {}
if ended.get('by') != d.get('id') or day(ended.get('date')) != decided:
    errors.append(f"(2) the interim authorization record does not show itself ended by {d.get('id')} on {d.get('decided')}")
still = [c['id'] for c in iatt.get('conditions') or [] if c.get('status') != 'Closed']
if still:
    errors.append(f"(2) the interim authorization ended, but its conditions {', '.join(still)} are still open")

conds = {c['id']: c for c in rec.get('conditions') or []}
# (3)
for x in (rec.get('exclusions') or []) + (rec.get('hold_points') or []):
    if not (x.get('until') or x.get('release')) or x.get('condition') not in conds:
        errors.append(f"(3) {x.get('id')}: names what releases it and a condition of this record")
    if x.get('released') and (not day(x['released']) or day(x['released']) > clock or not exists(x.get('release_record'))):
        errors.append(f"(3) {x.get('id')}: a release names its date, on or before the clock, and the AO's record")
    if x.get('requested') and (not day(x['requested']) or day(x['requested']) > clock):
        errors.append(f"(3) {x.get('id')}: a release request is dated on or before the clock")
# (4) and (5)
seen = set()
for c in rec.get('conditions') or []:
    cid = c.get('id')
    if cid in seen:
        errors.append(f'(4) {cid}: condition IDs are unique')
    seen.add(cid)
    due = day(c.get('due'))
    if c.get('owner') not in teams:
        errors.append(f"(4) {cid}: {c.get('owner')} is not a team the SIP assigns work to")
    if c.get('status') not in ('Open', 'Closed'):
        errors.append(f'(4) {cid}: status is Open or Closed')
    if not due or due > ends:
        errors.append(f'(4) {cid}: due after the authorization ends')
        continue
    if c.get('status') == 'Closed' and (not day(c.get('closed')) or day(c['closed']) > clock):
        errors.append(f'(4) {cid}: a closed condition needs its closing date, on or before the clock')
    if c.get('status') == 'Open' and due < clock:
        errors.append(f'(4) {cid}: past due with no closure')
    item = poam.get(c['poam']) if c.get('poam') else None
    if c.get('poam') and not item:
        errors.append(f"(4) {cid}: {c['poam']} is not in the POA&M")
    elif item and day(item['scheduled_completion']) > due:
        errors.append(f"(4) {cid}: {c['poam']} is scheduled to finish after the condition is due")
    for s in (c.get('plan') or []) if c.get('status') == 'Open' else []:
        sd = day(s.get('due'))
        if not s.get('action') or s.get('owner') not in teams or not sd or sd > due:
            errors.append(f"(5) {cid}: each plan step needs its action, an owner the SIP assigns work to, and a date by {c['due']}")
        elif s.get('status') == 'done':
            if not day(s.get('done')) or day(s['done']) > clock or not exists(s.get('record')):
                errors.append(f'(5) {cid}: a plan step done needs its date, on or before the clock, and a record that exists')
        elif s.get('status') != 'open':
            errors.append(f'(5) {cid}: a plan step is open or done')
        elif sd < clock:
            errors.append(f"(5) {cid}: the plan step due {s['due']} is past its date and not done")
# (6)
for a in (rec.get('accepted_risk') or {}).get('named') or []:
    r = risks.get(a.get('register'))
    m = re.fullmatch(r'(\d) x (\d)', str(a.get('score')))
    if not r or not m or (r['likelihood'], r['impact']) != (int(m.group(1)), int(m.group(2))):
        errors.append(f"(6) {a.get('risk')}: the register does not hold {a.get('register')} at the accepted score {a.get('score')}")
    to = day(a.get('accepted_to'))
    if not to or to > ends:
        errors.append(f"(6) {a.get('risk')}: accepted to a date after the authorization ends")
    elif to < clock and not exists(a.get('ended_record')):
        errors.append(f"(6) {a.get('risk')}: its acceptance ended on {a['accepted_to']}, so name the record that ended or extended it")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
open_ = [c for c in rec['conditions'] if c['status'] == 'Open']
print(f"Authorization to operate: {d['id']} decided {d['decided']}, ends {d['ends']}, {len(rec.get('exclusions') or [])} exclusions "
      f"and {len(rec.get('hold_points') or [])} hold point, {len(open_)} of {len(rec['conditions'])} conditions open and none past due, "
      f"{len((rec.get('accepted_risk') or {}).get('named') or [])} risks accepted by name at the register's scores, "
      f"and the interim authorization ended with every condition closed")
