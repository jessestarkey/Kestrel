"""Check the interim authorization to test. GV-5.7.3 and GV-5.7.4.

The rules:
  (1) The decision was requested and granted on or before the demo clock, and it ends
      after the grant and no later than the ATO decision.
  (2) Every flow the record names exists in the system description, and no flow is both
      connected and excluded.
  (3) Every flow that reaches an aircraft or a ground control station is limited to the
      test assets or excluded, so the test never touches a fielded aircraft.
  (4) Every condition has an owner the SIP assigns work to, a due date within the
      authorization, and a status of Open or Closed.
  (5) A condition that rests on a POA&M item names one that exists, and that item is
      scheduled to finish by the condition's due date.
  (6) No open condition is past its due date on the demo clock, and a closed condition
      has its closing date and, where it rests on one, a completed POA&M item. The one
      exception is a condition due when the authorization ends that an extension request
      carries: the request is in the adjudication log, under review, and was sent on or
      before the end date. It stays open until the AO decides.

Run from the repository root: python tools/authorization/check.py [path-to-record]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
rec = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'iatt.yaml'), encoding='utf-8'))
adjudication = {x['id']: x for x in yaml.safe_load(open(os.path.join(HERE, 'adjudication.yaml'), encoding='utf-8'))['decisions']}
poam = {i['id']: i for i in (yaml.safe_load(open(os.path.join(ROOT, 'tools', 'poam', 'poam.yaml'), encoding='utf-8')).get('items') or [])}
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
table = open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read()
deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
teams = {re.split(r',| \(', o['team'])[0] for o in deps['outcomes']}


def day(v):
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


flows, aircraft = set(), set()
for m in re.finditer(r'^\| (F\d+) \| ([^|]*) \| ([^|]*) \|', table, re.M):
    flows.add(m.group(1))
    if re.search(r'\b(Aircraft|Ground control stations?)\b', m.group(2) + ' ' + m.group(3)):
        aircraft.add(m.group(1))

errors = []
d, sc = rec['decision'], rec['scope']
if not (day(d['requested']) <= day(d['granted']) <= clock):
    errors.append('decision: requested and granted must come in order, on or before the demo clock')
if not (day(d['granted']) < day(d['ends']) <= day(d['ato_decision'])):
    errors.append('decision: it must end after the grant and no later than the ATO decision')

connected = [c['flow'] for c in rec['connections']]
excluded = [x['flow'] for x in rec['excluded']]
limited = sc['limited_to_test_assets']
for f in connected + excluded + limited:
    if f not in flows:
        errors.append(f'{f}: not a flow in the system description')
for f in set(connected) & set(excluded):
    errors.append(f'{f}: both connected and excluded')
if not sc.get('test_assets'):
    errors.append('scope: names no test assets')
for f in sorted(aircraft - set(limited) - set(excluded), key=lambda x: int(x[1:])):
    errors.append(f'{f}: reaches an aircraft or ground control station but is not limited to the test assets')

ids = set()
for c in rec['conditions']:
    cid = c['id']
    if cid in ids:
        errors.append(f'{cid}: condition IDs must be unique')
    ids.add(cid)
    if c['owner'] not in teams:
        errors.append(f"{cid}: {c['owner']} is not a team the SIP assigns work to")
    if c['status'] not in ('Open', 'Closed'):
        errors.append(f'{cid}: status is Open or Closed')
    if day(c['due']) > day(d['ends']):
        errors.append(f'{cid}: due after the authorization ends')
    item = poam.get(c['poam']) if c.get('poam') else None
    if c.get('poam') and not item:
        errors.append(f"{cid}: {c['poam']} is not in the POA&M")
    if item and day(item['scheduled_completion']) > day(c['due']):
        errors.append(f"{cid}: {c['poam']} is scheduled to finish after the condition is due")
    carried = adjudication.get(c.get('carried_by')) if c.get('carried_by') else None
    if c.get('carried_by'):
        if not carried:
            errors.append(f"{cid}: carried by {c['carried_by']}, which is not in the adjudication log")
        elif carried.get('status') != 'under review' or not carried.get('submitted') or day(carried['submitted']) > day(d['ends']):
            errors.append(f"{cid}: {c['carried_by']} is not an extension request under review, sent by the end date")
        elif day(c['due']) != day(d['ends']):
            errors.append(f'{cid}: only a condition due when the authorization ends can be carried')
    if c['status'] == 'Open' and day(c['due']) < clock and not (carried and carried.get('status') == 'under review'
                                                                  and day(c['due']) == day(d['ends'])):
        errors.append(f'{cid}: past due with no closure')
    if c['status'] == 'Closed' and (not c.get('closed') or (item and item['status'] != 'Completed')):
        errors.append(f'{cid}: a closed condition needs its closing date and a completed POA&M item')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
open_ = sum(c['status'] == 'Open' for c in rec['conditions'])
print(f"Interim authorization to test: granted {d['granted']}, ends {d['ends']}, {len(connected)} connections and "
      f"{len(excluded)} exclusions, {len(limited)} aircraft flows limited to the test assets, "
      f"{open_} of {len(rec['conditions'])} conditions open, none past due"
      + (f", {sum(bool(c.get('carried_by')) for c in rec['conditions'])} carried by an extension request under review"
         if any(c.get('carried_by') for c in rec['conditions']) else ''))
