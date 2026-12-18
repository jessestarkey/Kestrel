"""Check the AI/ML Governance Review Board's register. GV-4.4.1 to GV-4.4.3.

The rules, from the GV-4.4 design and the AI/ML Governance Charter's Section 4:
  (1) The board was chartered by the program manager on or before the demo clock, every
      standing position the charter names has a holder, and the chair is the chief
      engineer the appointment register names.
  (2) The path and turnaround for each tier match the charter's review path table.
  (3) Every decision names a use case in the inventory and that use case's current tier,
      follows its tier's path, and came within the turnaround in business days of the
      intake request reaching the board, on or before the demo clock.
  (4) Every full board decision met quorum, and a partner-release use case's review had
      the foreign disclosure officer present. A desk review was the PMO ISSE's.
  (5) An approval with conditions names each condition's owner and due date. A rejection
      states its basis and the route back. A replacing decision names one that exists.
  (6) A use case the inventory marks approved names a decision that approved it, and every
      platform model names the decision that admitted it.
  (7) A certified use case had every condition closed, with its evidence, on or before
      the certification date.
  (8) A condition past its due date and still open has been escalated to the steering
      committee, and every escalation names a decision that exists.
  (9) Every approval carries the standing condition of a finished threat model, with its
      due date, which counts as a condition under rules 7 and 8.
  (10) No use case submitted to the board from its intake record waits undecided beyond
      its tier's turnaround. AI-1.1.3.
  (11) Every catalog decision met quorum without a sponsor, came within the full board's
      turnaround, on or before the demo clock, and names the entries it decided. Its ID
      is not one a use case decision uses. AI-1.4.1.

Run from the repository root: python tools/ai/check_board.py [board.yaml [use-cases.yaml]]
The test points AI_CHECK_RECORDS at sample intake records.
"""
import datetime, json, os, re, sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'tools', 'ai')
BOARD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'board.yaml')
REG = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'use-cases.yaml')
RECORDS = os.environ.get('AI_CHECK_RECORDS', os.path.join(ROOT, 'infra', 'jira', 'records'))
board = yaml.safe_load(open(BOARD, encoding='utf-8'))
reg = yaml.safe_load(open(REG, encoding='utf-8'))
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
charter = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Governance-Charter.md'), encoding='utf-8').read()
officials = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'appointments', 'register.yaml'), encoding='utf-8'))['officials']
STANDING = ('chair', 'pmo-isse', 'privacy', 'counsel', 'ml-lead', 'fdo')
OUTCOMES = ('approved', 'conditions', 'rejected')
errors = []


def day(v):
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def conditions(d):
    """A decision's conditions, with the standing threat model condition of an approval."""
    tm = d.get('threat_model')
    return list(d.get('conditions') or []) + ([dict(tm, text='the finished threat model')] if tm else [])


def business_days(a, b):
    return sum(1 for n in range(1, (b - a).days + 1) if (a + datetime.timedelta(days=n)).weekday() < 5)


# (1) Charter and membership.
ch = board.get('chartered') or {}
if 'program manager' not in str(ch.get('by', '')) or not ch.get('date') or day(ch['date']) > clock:
    errors.append('(1) the board was not chartered by the program manager on or before the demo clock')
members = {m.get('position'): m for m in board.get('members') or []}
for p in STANDING:
    if not (members.get(p) or {}).get('holder'):
        errors.append(f'(1) standing position {p} has no holder')
if (members.get('chair') or {}).get('holder') != officials.get('chief engineer'):
    errors.append(f'(1) the chair is {(members.get("chair") or {}).get("holder")}, not the chief engineer {officials.get("chief engineer")}')

# (2) Turnaround against the charter's review path table.
section4 = charter.split('## 4.', 1)[1].split('\n## ', 1)[0]
table = {t: int(d) for t, d in re.findall(r'^\| (Low|Moderate|High) \| [^|]+\| (\d+) business days \|', section4, re.M)}
turn = board.get('turnaround') or {}
for t in ('Low', 'Moderate', 'High'):
    if (turn.get(t) or {}).get('days') != table.get(t):
        errors.append(f'(2) {t} turnaround is {(turn.get(t) or {}).get("days")} business days, but the charter says {table.get(t)}')
if (turn.get('Low') or {}).get('path') != 'desk' or any((turn.get(t) or {}).get('path') != 'board' for t in ('Moderate', 'High')):
    errors.append('(2) the paths differ from the charter: a desk review for Low, the full board otherwise')

# (3) to (5) Each decision.
cases = {u['id']: u for u in reg['use_cases']}
decisions = {d.get('id'): d for d in board.get('decisions') or []}
quorum = board.get('quorum') or []
for d in board.get('decisions') or []:
    did = d.get('id', '?')
    u = cases.get(d.get('use_case'))
    if not u:
        errors.append(f'(3) {did} names use case {d.get("use_case")}, which the inventory does not hold')
        continue
    if d.get('tier') != u['tier']:
        errors.append(f'(3) {did} records tier {d.get("tier")}, but the inventory has {u["tier"]}')
    if d.get('path') != (turn.get(u['tier']) or {}).get('path') and not (d.get('path') == 'board' and u['tier'] == 'Low'):
        errors.append(f'(3) {did} followed the {d.get("path")} path, which a {u["tier"]} use case may not')
    received, decided = day(d['received']), day(d['date'])
    if decided > clock or received > decided:
        errors.append(f'(3) {did} is dated {decided}, before its intake request arrived or after the demo clock')
    elif business_days(received, decided) > (turn.get(u['tier']) or {}).get('days', 0):
        errors.append(f'(3) {did} took {business_days(received, decided)} business days, beyond the {u["tier"]} turnaround')
    present = set(d.get('present') or [])
    if d.get('path') == 'desk':
        if 'pmo-isse' not in present:
            errors.append(f'(4) {did} is a desk review without the PMO ISSE')
    else:
        for group in quorum:
            if not present & set(group):
                errors.append(f'(4) {did} lacked quorum: none of {", ".join(group)} was present')
        if u.get('partner_release') and 'fdo' not in present:
            errors.append(f'(4) {did} reviewed a partner-release use case without the foreign disclosure officer')
    if d.get('outcome') not in OUTCOMES:
        errors.append(f'(5) {did} has unknown outcome {d.get("outcome")}')
    if d.get('outcome') == 'conditions':
        conds = d.get('conditions') or []
        if not conds or any(not c.get('owner') or not c.get('due') or not c.get('text') for c in conds):
            errors.append(f'(5) {did} approves with conditions but a condition lacks its text, owner, or due date')
    if d.get('outcome') == 'rejected' and (not d.get('basis') or not d.get('route_back')):
        errors.append(f'(5) {did} rejects without its basis or the route back')
    if d.get('outcome') in ('approved', 'conditions') and not (d.get('threat_model') or {}).get('due'):
        errors.append(f'(9) {did} approves without the standing condition of a finished threat model and its due date')
    if d.get('replaces') and d['replaces'] not in decisions:
        errors.append(f'(5) {did} replaces {d["replaces"]}, which the register does not hold')

# (6) Inventory approvals and platform models.
for u in reg['use_cases']:
    if u.get('status') == 'approved':
        d = decisions.get(u.get('decision'))
        if not d or d.get('use_case') != u['id'] or d.get('outcome') not in ('approved', 'conditions'):
            errors.append(f'(6) {u["id"]} is approved in the inventory, but {u.get("decision")} is not a decision approving it')
for p in reg.get('platform_models') or []:
    if p.get('decision') not in decisions:
        errors.append(f'(6) platform model {p.get("model")} names no board decision admitting it')

# (7) Conditions closed before certification.
for u in reg['use_cases']:
    if not u.get('certified'):
        continue
    for d in decisions.values():
        if d.get('use_case') != u['id']:
            continue
        for c in conditions(d):
            if not c.get('closed') or not c.get('evidence') or day(c['closed']) > day(u['certified']):
                errors.append(f'(7) {u["id"]} was certified {u["certified"]} before condition "{c.get("text")}" of {d["id"]} closed with evidence')

# (8) Overdue conditions and escalations.
escalated = {e.get('decision') for e in board.get('escalations') or []}
for e in board.get('escalations') or []:
    if e.get('decision') not in decisions or not e.get('date') or not e.get('what'):
        errors.append(f'(8) an escalation names no decision in the register, or lacks its date or subject')
for d in decisions.values():
    for c in conditions(d):
        if not c.get('closed') and c.get('due') and day(c['due']) < clock and d['id'] not in escalated:
            errors.append(f'(8) condition "{c.get("text")}" of {d["id"]} was due {c["due"]}, is still open, and was not escalated')

# (10) Submissions waiting on the board.
decided = {d.get('use_case') for d in decisions.values()}
for u in reg['use_cases']:
    path = os.path.join(RECORDS, f"{u.get('intake')}.yaml")
    if u.get('status') != 'proposed' or u['id'] in decided or not os.path.exists(path):
        continue
    sub = (yaml.safe_load(open(path, encoding='utf-8')).get('ai') or {}).get('submitted')
    limit = (turn.get(u['tier']) or {}).get('days', 0)
    if sub and business_days(day(sub), clock) > limit:
        errors.append(f'(10) {u["id"]} was submitted to the board {sub} and is still undecided after {limit} business days')

# (11) Catalog decisions.
for d in board.get('catalog_decisions') or []:
    did = d.get('id', '?')
    if did in decisions:
        errors.append(f'(11) {did} is both a use case decision and a catalog decision')
    present = set(d.get('present') or [])
    for group in quorum:
        if group != ['sponsor'] and not present & set(group):
            errors.append(f'(11) {did} lacked quorum: none of {", ".join(group)} was present')
    received, decided_on = day(d['received']), day(d['date'])
    if decided_on > clock or received > decided_on:
        errors.append(f'(11) {did} is dated {decided_on}, before its request arrived or after the demo clock')
    elif business_days(received, decided_on) > (turn.get('High') or {}).get('days', 0):
        errors.append(f'(11) {did} took {business_days(received, decided_on)} business days, beyond the board turnaround')
    if d.get('outcome') not in ('approved', 'suspended', 'removed', 'rejected', 'reviewed') or not d.get('entries'):
        errors.append(f'(11) {did} names no entries, or has an unknown outcome')

if errors:
    sys.exit('AI/ML Governance Review Board check failed:\n  ' + '\n  '.join(errors))
print(f'The board has {len(members)} standing positions filled and {len(decisions)} decisions, '
      'each within its turnaround, with quorum, and with every condition tracked')
