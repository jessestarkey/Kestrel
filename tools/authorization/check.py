"""Check the interim authorization to test. GV-5.7.3 and GV-5.7.4.

The rules:
  (1) The decision was requested and granted on or before the demo clock, and it ends
      after the grant. The ATO decision falls on or before the end, since the
      authorization ends at that decision if it comes first. A deferred ATO decision is
      one the adjudication log shows deferred on the same date, on or before the clock,
      with its addendum due by the new decision date.
  (2) Every flow the record names exists in the system description, and no flow is both
      connected and excluded.
  (3) Every flow that reaches an aircraft or a ground control station is limited to the
      test assets or excluded, so the test never touches a fielded aircraft.
  (4) Every condition has an owner the SIP assigns work to, a due date within the
      authorization, and a status of Open or Closed.
  (5) A condition that rests on a POA&M item names one that exists, and that item is
      scheduled to finish by the condition's due date.
  (6) No open condition is past its due date on the demo clock, and a closed condition
      has its closing date and, where it rests on one, a completed POA&M item. A request
      the AO has not decided carries no condition past its date, so a condition may not
      name one (condition C10 of IATT-2028-EXT).
  (7) Each extension is a decision the adjudication log shows determined, on the same
      date and to the same end, on or before the clock. The extensions run on from each
      other to the record's end date. Where the AO decided an extension after the end
      it extends, a lapse covers every day between, recorded on or after the decision.
  (8) Each step in an open condition's plan names its action, an owner the SIP assigns
      work to, and a date by the condition's own. A step done has its date on or before
      the clock, and an open step is not past its date.
  (9) A condition that watches POA&M items names items that exist. No open milestone
      of theirs falls after the limit, and no completion after the later of the limit
      and the item's completion on the decision date, unless an AO decision for that
      item is recorded. Then the latest such decision names the date it allows, and no
      open milestone or completion of the item falls after it. Each rebaseline of a
      watched item made on or after the watch's since date has a written report to the
      AO, dated on or before the rebaseline and before the date it moved.
  (10) A reopened condition is open, or closed after the day it reopened. It names that
      day, the closure it withdraws, which came before it, and the AO decision that
      reopened it, which the adjudication log holds, dated on or before the clock.
  (11) A breach of a condition names its date, on or before the clock, the term
      breached, what happened, and the AO's record of it, which exists. Where the
      decision ends on the AO's notice at a second breach, the record holds no second
      breach while the authorization stands.
  (12) An open condition past its due date passes only while it awaits the AO. That
      state holds when every step of its plan is done, it names what the AO is to answer,
      the date the program sent it, on or before the clock and the condition's due date,
      and the record sent, which exists. The AO's answer falls due on or after the date
      sent and by the authorization's end, and the state lapses once that date passes. A
      watched item may then carry the date the program asked the AO to allow, where the
      watch records that request in writing, sent before the date it would move.

Run from the repository root:
    python tools/authorization/check.py [path-to-record] [path-to-adjudication-log]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:]
rec = yaml.safe_load(open(args[0] if args else os.path.join(HERE, 'iatt.yaml'), encoding='utf-8'))
adjudication = {x['id']: x for x in yaml.safe_load(open(args[1] if len(args) > 1 else os.path.join(HERE, 'adjudication.yaml'),
                                                        encoding='utf-8'))['decisions']}
poam = {i['id']: i for i in (yaml.safe_load(open(os.path.join(ROOT, 'tools', 'poam', 'poam.yaml'), encoding='utf-8')).get('items') or [])}
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
table = open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read()
deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
teams = {re.split(r',| \(', o['team'])[0] for o in deps['outcomes']}
ONE = dt.timedelta(days=1)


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
if not (day(d['granted']) < day(d['ends'])) or not (day(d['granted']) < day(d['ato_decision']) <= day(d['ends'])):
    errors.append('decision: it must end after the grant, and the ATO decision must fall on or before the end')
df = d.get('ato_deferred')
if df:
    log = adjudication.get(df.get('decision')) or {}
    if log.get('status') != 'deferred' or day(log.get('decided') or '1900-01-01') != day(df['decided']) \
            or day(df['decided']) > clock or day(log.get('expected') or '1900-01-01') != day(d['ato_decision']):
        errors.append('decision: the adjudication log does not show the ATO decision deferred on this date to this decision date')
    if not df.get('addendum_due') or day(df['addendum_due']) > day(d['ato_decision']):
        errors.append('decision: a deferred ATO decision needs its addendum due by the new decision date')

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

# (7) Extensions and lapses.
exts, lapses = rec.get('extended_by') or [], rec.get('lapses') or []
prev_end = None
for e in exts:
    eid, log = e.get('id'), adjudication.get(e.get('id'))
    if not log:
        errors.append(f'{eid}: an extension the adjudication log does not hold')
    elif log.get('status') != 'determined' or not log.get('determined') or day(log['determined']) != day(e['determined']) \
            or day(log.get('ends') or '1900-01-01') != day(e['to_end']):
        errors.append(f'{eid}: the adjudication log does not show the AO determined this extension, on this date, to this end')
    if day(e['determined']) > clock:
        errors.append(f'{eid}: determined after the demo clock')
    if prev_end and day(e['from_end']) != prev_end:
        errors.append(f"{eid}: extends {e['from_end']}, not the end the last extension set, {prev_end}")
    if day(e['to_end']) <= day(e['from_end']):
        errors.append(f'{eid}: it must end after the end it extends')
    prev_end = day(e['to_end'])
    if day(e['determined']) > day(e['from_end']):
        gap = (day(e['from_end']) + ONE, day(e['determined']) - ONE)
        cover = [x for x in lapses if (day(x['from']), day(x['to'])) == gap]
        if not cover:
            errors.append(f"{eid}: decided after {e['from_end']}, so a lapse from {gap[0]} to {gap[1]} must be recorded")
        for x in cover:
            if not x.get('reason') or not x.get('recorded') or not (day(e['determined']) <= day(x['recorded']) <= clock):
                errors.append(f'{eid}: the lapse needs its reason and a recording date between the decision and the clock')
            if x.get('ratified_by') and x['ratified_by'] != eid:
                errors.append(f"{eid}: the lapse is ratified by {x['ratified_by']}, not the decision that ended it")
if exts and prev_end != day(d['ends']):
    errors.append(f"decision: ends {d['ends']}, but the last extension ends {prev_end}")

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
    # (6)
    if c.get('carried_by'):
        errors.append(f"{cid}: names {c['carried_by']} as carrying it, but a pending request carries no condition past its date")
    # (12) The state a condition holds once the program has done every step and sent the
    # AO what the condition asks, while the AO's answer is still within its window.
    aw, waiting = c.get('awaiting_ao'), False
    if aw:
        steps = c.get('plan') or []
        sent = day(aw['sent']) if aw.get('sent') else None
        answer = day(aw['answer_due']) if aw.get('answer_due') else None
        if c['status'] != 'Open' or not steps or any(s.get('status') != 'done' for s in steps):
            errors.append(f'{cid}: awaiting the AO needs an open condition with every plan step done')
        elif not sent or sent > clock or sent > day(c['due']) or not aw.get('awaits') or not aw.get('record') \
                or not os.path.exists(os.path.join(ROOT, aw['record'])):
            errors.append(f"{cid}: awaiting the AO needs what the AO is to answer, the date sent, on or before the clock "
                          f"and {c['due']}, and the record sent, which exists")
        elif not answer or answer < sent or answer > day(d['ends']):
            errors.append(f"{cid}: awaiting the AO needs the date the AO's answer falls due, after it was sent and by {d['ends']}")
        elif answer < clock:
            errors.append(f"{cid}: awaiting the AO since {aw['sent']}, but the answer fell due on {aw['answer_due']}, so record it")
        else:
            waiting = True
    if c['status'] == 'Open' and day(c['due']) < clock and not waiting:
        errors.append(f'{cid}: past due with no closure')
    if c['status'] == 'Closed' and (not c.get('closed') or day(c['closed']) > clock or (item and item['status'] != 'Completed')):
        errors.append(f'{cid}: a closed condition needs its closing date, on or before the clock, and a completed POA&M item')
    # (8)
    for s in (c.get('plan') or []) if c['status'] == 'Open' else []:
        if not s.get('action') or s.get('owner') not in teams or not s.get('due') or day(s['due']) > day(c['due']):
            errors.append(f"{cid}: each plan step needs its action, an owner the SIP assigns work to, and a date by {c['due']}")
        elif s.get('status') == 'done':
            if not s.get('done') or day(s['done']) > clock:
                errors.append(f'{cid}: a plan step done needs its date, on or before the clock')
        elif s.get('status') != 'open':
            errors.append(f'{cid}: a plan step is open or done')
        elif day(s['due']) < clock:
            errors.append(f"{cid}: the plan step due {s['due']} is past its date and not done")
    # (9)
    w = c.get('watch')
    if w:
        decided = {}
        for x in sorted(w.get('ao_decisions') or [], key=lambda x: day(x.get('date') or '1900-01-01')):
            if x.get('date'):
                decided[x.get('poam')] = x
                if day(x['date']) > clock or not x.get('record'):
                    errors.append(f"{cid}: the AO decision on {x.get('poam')} needs its record and a date on or before the clock")
        for x in w.get('items') or []:
            it = poam.get(x['poam'])
            if not it:
                errors.append(f"{cid}: watches {x['poam']}, which is not in the POA&M")
                continue
            ceiling = max(day(w['limit']), day(x['completion_at_decision']))
            late = [m['due'] for m in it['milestones'] if not m.get('done') and day(m['due']) > day(w['limit'])]
            if day(it['scheduled_completion']) > ceiling:
                late.append(it['scheduled_completion'])
            if late and x['poam'] not in decided and it['status'] != 'Completed':
                errors.append(f"{cid}: {x['poam']} has a date after {ceiling} with no AO decision recorded")
            dec = decided.get(x['poam'])
            # (12) While the condition awaits the AO, a written request for this item lets it
            # carry the date asked for, and no later one.
            req = [r for r in w.get('requests') or [] if r.get('poam') == x['poam']]
            for r in req:
                if not r.get('sent') or day(r['sent']) > clock or not r.get('asks') or not r.get('record') \
                        or not os.path.exists(os.path.join(ROOT, r['record'])):
                    errors.append(f"{cid}: the request on {x['poam']} needs the date sent, on or before the clock, the date it asks for, and its record")
            req = [r for r in req if r.get('asks')]
            if dec and req and waiting:
                dec = dict(dec, allows=max(day(r['asks']) for r in req))
            if dec and it['status'] != 'Completed':
                allows = day(dec['allows']) if dec.get('allows') else None
                past = [m['due'] for m in it['milestones'] if not m.get('done') and (not allows or day(m['due']) > allows)]
                if not allows or day(it['scheduled_completion']) > allows or past:
                    errors.append(f"{cid}: {x['poam']} has a date after {dec.get('allows')}, the latest the AO's decision of {dec['date']} allows")
            since = day(w['since']) if w.get('since') else None
            for r in it.get('rebaselines') or []:
                if since and day(r['date']) >= since:
                    rep = [p for p in w.get('reports') or [] if p.get('poam') == x['poam'] and p.get('field') == r['field']
                           and day(p.get('from')) == day(r['from']) and p.get('record')]
                    if not rep or not all(day(p['reported']) <= day(r['date']) and day(p['reported']) < day(r['from']) for p in rep):
                        errors.append(f"{cid}: {x['poam']}'s {r['field']} moved on {r['date']} with no written report to the AO before {r['from']}")
    # (10)
    ro = c.get('reopened')
    if ro:
        log = adjudication.get(ro.get('by')) or {}
        when = day(log.get('determined') or log.get('decided') or '1900-01-01')
        if not ro.get('from') or not ro.get('closure_withdrawn') or not ro.get('decided') \
                or not day(ro['closure_withdrawn']) < day(ro['from']) <= day(ro['decided']) <= clock or when != day(ro['decided']):
            errors.append(f'{cid}: a reopened condition names the day it reopened, the earlier closure it withdraws, and the AO decision the log holds')
        if c['status'] == 'Closed' and (not c.get('closed') or day(c['closed']) <= day(ro['from'])):
            errors.append(f'{cid}: reopened on {ro.get("from")}, so it is open, or closed after that day')
    # (11)
    for b in c.get('breaches') or []:
        if not b.get('date') or day(b['date']) > clock or not b.get('term') or not b.get('what') or not b.get('record') \
                or not os.path.exists(os.path.join(ROOT, b['record'])):
            errors.append(f'{cid}: a breach names its date, on or before the clock, the term, what happened, and the AO record that exists')
breaches = [b for c in rec['conditions'] for b in c.get('breaches') or []]
if d.get('ends_on_notice') and len(breaches) > 1:
    errors.append(f"decision: {len(breaches)} breaches recorded, but a second ends the authorization on the AO's notice, so record the end")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
open_ = sum(c['status'] == 'Open' for c in rec['conditions'])
awaiting = sum(c['status'] == 'Open' and bool(c.get('awaiting_ao')) for c in rec['conditions'])
print(f"Interim authorization to test: granted {d['granted']}, ends {d['ends']}, {len(connected)} connections and "
      f"{len(excluded)} exclusions, {len(limited)} aircraft flows limited to the test assets, "
      f"{open_} of {len(rec['conditions'])} conditions open, {awaiting} of them awaiting the AO, none past due otherwise"
      + (f", {len(exts)} extensions and {len(lapses)} lapse recorded" if exts else '')
      + (f", the ATO decision deferred on {df['decided']} to {d['ato_decision']}" if df else '')
      + (f", {len(breaches)} breach recorded" if breaches else ''))
