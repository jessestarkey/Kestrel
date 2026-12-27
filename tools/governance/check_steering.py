"""Check the security steering committee's charter terms and decision log. GV-1.4.1 to GV-1.4.3.

The rules:
  (1) The charter names its members by position, and its quorum, alternate chair, team
      leads, AO-retained authorities, and related forums are all present.
  (2) The committee accepts no risk. The risk tier defers to the acceptance ladder in
      tools/risk/appetite.yaml, which must still give some band to the AO, and the
      schedule and cost thresholds are positive numbers.
  (3) Every item has a sequential ID, a kind, a known source, a named owner and role, a
      due date, and a status. A closed item names the meeting that closed it and its
      outcome, and an item resolved into an accepted risk names a real acceptance.
  (4) Meetings run in date order, none after the demo clock, and each met quorum.
  (5) Each meeting carries forward every item still open when it met, and no other.
  (6) No open item is past its due date on the demo clock, unless it awaits the AO. An
      item awaits the AO while its request for a later date is on file: the request names
      the date it asks for, after the item's due date, what the AO is to answer, and its
      record, which exists. It was sent on or before the clock, and the AO's answer falls
      due on or after the day it was sent and has not passed. The due date stands until the
      AO answers, since the committee may not move a date that bears on the authorization.
  (7) Every escalation another register sends here has an item: each supplier finding
      with an escalation date, each AI/ML Governance Review Board escalation, and each
      risk register entry escalated to the steering committee.

A date still reading DATE-PENDING is allowed until the coordinator records it.
Run from the repository root: python tools/governance/check_steering.py [steering.yaml]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'steering.yaml')
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
s = yaml.safe_load(open(PATH, encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
PENDING = 'DATE-PENDING'
PERSON = re.compile(r"^[A-Z][a-zA-Z'À-ſ-]+( [A-Z][a-zA-Z'À-ſ-]+)+$")
errors = []


def day(v):
    """A date, None for the pending placeholder, or False when it is neither."""
    if v == PENDING:
        return None
    if isinstance(v, dt.date):
        return v
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        return False


# (1) The charter.
c = s.get('charter') or {}
positions = {m.get('position') for m in c.get('members') or []}
for f in ('purpose', 'chair', 'alternate_chair', 'members', 'team_leads', 'quorum', 'ao_retains', 'forums'):
    if not c.get(f):
        errors.append(f'charter: missing its {f}')
for m in c.get('members') or []:
    if PERSON.match(str(m.get('position'))) and m.get('position') not in ('PMO ISSE', 'ISSM'):
        errors.append(f"charter: member {m.get('position')!r} reads as a person, and membership is by position")
    if not m.get('role'):
        errors.append(f"charter: member {m.get('position')} has no role")
for p in [c.get('chair'), c.get('alternate_chair')] + list((c.get('quorum') or {}).get('one_of') or []) + list((c.get('quorum') or {}).get('all_of') or []):
    if p not in positions:
        errors.append(f'charter: {p} is named in the chair or quorum but is not a member position')
frac = (c.get('quorum') or {}).get('team_leads_fraction')
if not isinstance(frac, (int, float)) or not 0 < frac <= 1:
    errors.append('charter: the quorum needs a share of the team leads between 0 and 1')

# (2) Decision authority.
a = s.get('authority') or {}
risk = a.get('risk') or {}
if risk.get('accepts') != 'none':
    errors.append('authority: the committee accepts no risk, which belongs to the AO and the PMO ISSE')
ladder = load('tools', 'risk', 'appetite.yaml')['ladder']
if not any((v or {}).get('by') == 'AO' for row in ladder for k, v in row.items() if k != 'rating'):
    errors.append('authority: the acceptance ladder gives no band to the AO, so the committee has nothing to recommend')
if 'AO' not in str(risk.get('recommends_to_ao', '')):
    errors.append('authority: the risk tier must recommend AO-level acceptances to the AO')
for k, f in (('schedule', 'decides_up_to_days'), ('cost', 'decides_up_to_usd')):
    v = (a.get(k) or {}).get(f)
    if not isinstance(v, (int, float)) or v <= 0 or not (a.get(k) or {}).get('above'):
        errors.append(f'authority: the {k} tier needs a positive threshold and a path above it')
if not a.get('never_decides'):
    errors.append('authority: name what the committee may never decide')
if not (s.get('cadence') or {}).get('meets') or not (s.get('cadence') or {}).get('between_meetings'):
    errors.append('cadence: name the standing cadence and the path between meetings')

# (3) Items.
meetings = s.get('meetings') or []
order = {m['id']: i for i, m in enumerate(meetings)}
items = s.get('items') or []
accs = {x['id'] for x in load('tools', 'risk', 'acceptances.yaml')['acceptances']}
sources = set(s.get('sources') or [])
for i, it in enumerate(items, 1):
    iid = it.get('id', '?')
    m = re.match(r'^GOV-(\d{4})-(\d{3})$', str(iid))
    if not m or int(m.group(2)) != i:
        errors.append(f'{iid}: out of sequence, expected number {i:03d}')
    if it.get('kind') not in ('decision', 'action'):
        errors.append(f'{iid}: kind must be decision or action')
    if not it.get('title'):
        errors.append(f'{iid}: has no title')
    if (it.get('source') or {}).get('kind') not in sources or not (it.get('source') or {}).get('ref'):
        errors.append(f'{iid}: its source must be one of {sorted(sources)}, with a reference')
    if not PERSON.match(str(it.get('owner', ''))) or 'Team' in str(it.get('owner')):
        errors.append(f'{iid}: the owner must be a named person, never a team')
    if not it.get('owner_role'):
        errors.append(f'{iid}: has no owner role')
    if not day(it.get('due')):
        errors.append(f'{iid}: needs a due date')
    if it.get('opened') != 'interim' and it.get('opened') not in order:
        errors.append(f"{iid}: opened at {it.get('opened')}, which is neither interim nor a recorded meeting")
    if it.get('status') == 'closed':
        if it.get('closed') not in order or not it.get('outcome'):
            errors.append(f'{iid}: a closed item names the meeting that closed it and its outcome')
        elif it.get('opened') in order and order[it['closed']] < order[it['opened']]:
            errors.append(f'{iid}: closed before it was opened')
    elif it.get('status') != 'open':
        errors.append(f'{iid}: status must be open or closed')
    if it.get('acceptance') and it['acceptance'] not in accs:
        errors.append(f"{iid}: names acceptance {it['acceptance']}, which the acceptance register lacks")

# (4) Meetings in order, quorum.
q = c.get('quorum') or {}
prev = None
for mt in meetings:
    d = day(mt.get('date'))
    if d is False:
        errors.append(f"{mt.get('id')}: its date is not a date")
    elif d:
        if d > clock:
            errors.append(f"{mt['id']}: dated after the demo clock")
        if prev and d < prev:
            errors.append(f"{mt['id']}: meets before the meeting above it")
        prev = d
    present = set(mt.get('present') or [])
    leads = [t for t in c.get('team_leads') or [] if t in present]
    if not present & set(q.get('one_of') or []) or not set(q.get('all_of') or []) <= present \
            or len(leads) < (q.get('team_leads_fraction') or 1) * len(c.get('team_leads') or []):
        errors.append(f"{mt.get('id')}: did not meet quorum")

# (5) Carry forward.
for mt in meetings:
    k = order[mt['id']]
    expect = {it['id'] for it in items
              if (it.get('opened') == 'interim' or order.get(it.get('opened'), 1e9) < k)
              and not (it.get('status') == 'closed' and order.get(it.get('closed'), 1e9) < k)}
    got = set(mt.get('carried') or [])
    for x in sorted(expect - got):
        errors.append(f"{mt['id']}: did not carry forward open item {x}")
    for x in sorted(got - expect):
        errors.append(f"{mt['id']}: carries {x}, which was not open when it met")

# (6) Nothing open past due, unless the item awaits the AO's answer on a later date.
def awaiting(it):
    """True while the item's request to the AO is on file and its answer window is open."""
    aw = it.get('awaiting_ao')
    if not aw:
        return False
    sent, asks, answer = day(aw.get('sent')), day(aw.get('asks')), day(aw.get('answer_due'))
    due = day(it.get('due'))
    if not sent or sent > clock or not aw.get('awaits') or not aw.get('record') \
            or not os.path.exists(os.path.join(ROOT, str(aw['record']))):
        errors.append(f"{it['id']}: awaiting the AO needs what the AO is to answer, the date sent, on or before the clock, "
                      'and the record sent, which exists')
    elif not asks or not due or asks <= due:
        errors.append(f"{it['id']}: awaiting the AO needs the date the request asks for, after the due date of {it.get('due')}")
    elif not answer or answer < sent:
        errors.append(f"{it['id']}: awaiting the AO needs the date the AO's answer falls due, on or after the date sent")
    elif answer < clock:
        errors.append(f"{it['id']}: awaiting the AO since {aw['sent']}, but the answer fell due on {aw['answer_due']}, so record it")
    else:
        return True
    return False


for it in items:
    d = day(it.get('due'))
    if it.get('awaiting_ao') and it.get('status') != 'open':
        errors.append(f"{it['id']}: only an open item awaits the AO")
    waits = it.get('status') == 'open' and awaiting(it)
    if it.get('status') == 'open' and d and d < clock and not waits:
        errors.append(f"{it['id']}: open past its due date of {d}")

# (7) Every escalation has an item.
refs = {(it.get('source') or {}).get('kind'): set() for it in items}
for it in items:
    refs[(it.get('source') or {}).get('kind')].add(str((it.get('source') or {}).get('ref')))
for sid, sup in load('tools', 'suppliers', 'suppliers.yaml')['suppliers'].items():
    for f in sup.get('findings') or []:
        if f.get('escalated') and f['id'] not in refs.get('supplier', set()):
            errors.append(f"supplier finding {f['id']}: escalated to the steering committee with no item")
for e in load('tools', 'ai', 'board.yaml').get('escalations') or []:
    if str(e.get('decision')) not in refs.get('ai-board', set()):
        errors.append(f"AI board escalation {e.get('decision')}: escalated to the steering committee with no item")
for r in load('tools', 'risk', 'register.yaml')['risks']:
    if 'steering' in str((r.get('escalated') or {}).get('to', '')).lower() and r['id'] not in refs.get('risk-register', set()):
        errors.append(f"{r['id']}: escalated to the steering committee with no item")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(items)} steering committee items across {len(meetings)} meetings, "
      f"{sum(it['status'] == 'open' for it in items)} open, "
      f"{sum(it['status'] == 'open' and bool(it.get('awaiting_ao')) for it in items)} of them awaiting the AO, every escalation tracked")
