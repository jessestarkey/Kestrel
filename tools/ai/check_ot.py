"""Check OT and safety-critical AI governance. AI-1.8.1 to AI-1.8.4.

The rules:
  (1) Prohibited use cases. The charter's Section 4 lists the register's prohibited use
      cases, in order, the board approved the list in a recorded decision, and every
      curriculum that teaches it exists.
  (2) No use case in the inventory, other than a rejected or retired one, matches a
      prohibited use case's criteria.
  (3) Assessments. Every OT-adjacent use case (its output can affect a flight, and it runs
      aboard the fleet or an operator approves its drafts) has an assessment. Each names a
      threat model gate record that exists, its robustness requirements, and a safety-impact
      determination with its delivery record, and names the model's registry state as the
      inventory does. Each finding cites a risk in that threat model or the safety
      determination, and a High finding is escalated to the board and the ISSO. Each is due
      again within 400 days of the clock and after it.
  (4) Boundary. Every OT-adjacent use case has a path, every path ends at a mediation point,
      and no hop is an actuator. AISP Section 5's diagram draws every hop.
  (5) The agent's namespaces reach no IT/OT DMZ or operating site range, so a plan reaches
      a station only through the approval queue's release.
  (6) The ISSO and Fleet Operations' OT security lead sign the boundary.
  (7) Gate. The OPA policy and its data exist, the data matches the register, the approver
      group is the UAS operators' group, and no agent identity can approve. AISP Section 5
      states the validity window.

Run from the repository root: python tools/ai/check_ot.py [ot-governance.yaml] [charter] [aisp]
"""
import datetime, ipaddress, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 3
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))  # noqa: E731
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'ot-governance.yaml'), encoding='utf-8'))
wiki = os.path.join(ROOT, 'tools', 'github', 'wiki')
charter = open(args[1] or os.path.join(wiki, 'AI-ML-Governance-Charter.md'), encoding='utf-8').read().replace('\r\n', '\n')
aisp = open(args[2] or os.path.join(wiki, 'AI-ML-Security-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
uc = load('tools', 'ai', 'use-cases.yaml')
board = load('tools', 'ai', 'board.yaml')
rob = load('tools', 'ai', 'robustness.yaml')
training = load('infra', 'identity', 'training.yaml')
ent = load('infra', 'identity', 'entitlements.yaml')
segs = load('infra', 'network', 'segments.yaml')
hybrid = load('infra', 'network', 'hybrid-connectivity.yaml')
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json')))['as_of'])
errors = []


def section(text, num):
    m = re.search(rf'^## {num}\. .*?(?=^## |\Z)', text, re.S | re.M)
    return m.group(0) if m else ''


# (1) The prohibited list.
proh = reg.get('prohibited') or []
sec4 = section(charter, 4)
m = re.search(r'\*\*Prohibited use cases\.\*\*[^\n]*\n\n((?:- [^\n]+\n)+)', sec4)
listed = [x[2:].strip() for x in m.group(1).splitlines()] if m else []
if listed != [p.get('text') for p in proh]:
    errors.append("(1) the charter's Section 4 must list the register's prohibited use cases, in order")
pol = {d.get('id'): d for d in board.get('policy_decisions') or []}
dec = pol.get((reg.get('approval') or {}).get('decision'))
if not dec or dec.get('outcome') != 'approved' or dec.get('policy') != 'tools/ai/ot-governance.yaml':
    errors.append('(1) the board must approve the prohibited list in a recorded policy decision')
curricula = {c['id'] for c in training.get('curricula') or []}
for c in reg.get('communicated_through') or []:
    if c not in curricula:
        errors.append(f'(1) {c} is not a curriculum in the training register')
if not reg.get('communicated_through'):
    errors.append('(1) the list must be taught through at least one curriculum')

# (2) No live use case matches a prohibited criterion.
live = [u for u in uc['use_cases'] if u.get('status') not in ('rejected', 'retired')]
for p in proh:
    crit = {k: v for k, v in (p.get('matches') or {}).items() if k != 'boundary'}
    for u in live:
        if crit and all((u.get('criteria') or {}).get(k) == v for k, v in crit.items()):
            errors.append(f"(2) {u['id']} matches the prohibited use case {p['id']}")

# (3) Assessments.
operator_approves = {a['use_case'] for b in ent.get('bundles') or ent.get('entitlements') or []
                     if b.get('id') == 'uas-operator' for a in b.get('agent_approvals') or []}
adjacent = {u['id'] for u in live if (u.get('criteria') or {}).get('affects_flight')
            and ('onboard-detection' in (u.get('models') or []) or u['id'] in operator_approves)}
assessed = {a.get('use_case'): a for a in reg.get('assessments') or []}
robust = {r['id'] for r in rob.get('use_cases') or []}
cases = {u['id']: u for u in uc['use_cases']}
for uid in sorted(adjacent - set(assessed)):
    errors.append(f'(3) {uid} is OT-adjacent and has no OT-adjacent AI risk assessment')
for uid, a in assessed.items():
    aid = a.get('id')
    if uid not in adjacent:
        errors.append(f'(3) {aid} assesses {uid}, which is not OT-adjacent')
        continue
    tm = os.path.join(ROOT, a.get('threat_model') or '')
    risks = {r['id'] for r in json.load(open(tm, encoding='utf-8'))['risks']} if os.path.isfile(tm) else None
    if risks is None:
        errors.append(f'(3) {aid}: its threat model gate record {a.get("threat_model")} does not exist')
    if a.get('robustness') not in robust:
        errors.append(f'(3) {aid}: names no robustness requirements for {uid}')
    s = a.get('safety') or {}
    if not s.get('determination') or not os.path.isfile(os.path.join(ROOT, s.get('delivery') or '')):
        errors.append(f'(3) {aid}: needs a safety-impact determination with its delivery record')
    runs = set((cases[uid].get('runs_on') or {}).values())
    if a.get('registry') not in runs:
        errors.append(f"(3) {aid}: names registry state {a.get('registry')}, while the inventory shows {sorted(runs)}")
    for f in a.get('findings') or []:
        if f.get('source') != 'safety determination' and risks is not None and f.get('source') not in risks:
            errors.append(f"(3) {f.get('id')}: cites {f.get('source')}, which is not a risk in its threat model")
        esc = f.get('escalated') or {}
        if f.get('rating') == 'High' and not (esc.get('board') and esc.get('isso')):
            errors.append(f"(3) {f.get('id')}: a High finding is escalated to the board and the ISSO")
    due = a.get('next_due')
    if not isinstance(due, datetime.date) or due <= clock or (due - clock).days > 400:
        errors.append(f'(3) {aid}: is due again {due}, which must fall after the clock and within 400 days of it')
if len(reg.get('triggers') or []) < 4:
    errors.append('(3) the assessment names its re-assessment triggers')

# (4) The boundary.
med, act = set(reg.get('mediation_points') or []), set(reg.get('actuators') or [])
pathed = set()
diagram = ' '.join(section(aisp, 5).split())
for p in reg.get('paths') or []:
    hops = p.get('hops') or []
    pathed.add(p.get('use_case'))
    if not hops or hops[-1] != p.get('ends') or p.get('ends') not in med:
        errors.append(f"(4) {p.get('use_case')}: its path must end at a mediation point")
    if set(hops) & act:
        errors.append(f"(4) {p.get('use_case')}: its path reaches an actuator, {sorted(set(hops) & act)}")
    for h in hops:
        if f'[{h}]' not in diagram.lower():
            errors.append(f"(4) AISP Section 5's diagram does not draw {h}")
for uid in sorted(adjacent - pathed):
    errors.append(f'(4) {uid} is OT-adjacent and has no recorded path to the fleet')

# (5) The agent's namespaces reach nothing on the OT side.
ot_nets = [ipaddress.ip_network(hybrid['address_ranges']['operating_sites'])]
ot_nets += [ipaddress.ip_network(s['range']) for s in segs.get('segments') or segs.get('data_center') or [] if s.get('id') == 'it-ot-dmz']
if len(ot_nets) < 2:
    errors.append('(5) the IT/OT DMZ range was not found in the segment plan')
for f in reg.get('agent_namespaces') or []:
    path = os.path.join(ROOT, f)
    if not os.path.isfile(path):
        errors.append(f'(5) {f} does not exist')
        continue
    for doc in yaml.safe_load_all(open(path, encoding='utf-8')):
        if not doc or doc.get('kind') != 'NetworkPolicy':
            continue
        for rule in (doc.get('spec') or {}).get('egress') or []:
            for to in rule.get('to') or []:
                cidr = (to.get('ipBlock') or {}).get('cidr')
                if cidr and any(ipaddress.ip_network(cidr).overlaps(n) for n in ot_nets):
                    errors.append(f"(5) {f}: {doc['metadata']['name']} lets the agent reach {cidr}, on the OT side")

# (6) Sign-off.
so = reg.get('signoff') or {}
if set(so.get('by') or []) != {'ISSO', "Fleet Operations' OT security lead"} or not so.get('signed'):
    errors.append("(6) the ISSO and Fleet Operations' OT security lead sign the boundary")

# (7) The gate.
g = reg.get('gate') or {}
if not os.path.isfile(os.path.join(ROOT, g.get('policy') or '')):
    errors.append(f"(7) the gate's policy {g.get('policy')} does not exist")
dpath = os.path.join(ROOT, g.get('data') or '')
data = json.load(open(dpath, encoding='utf-8')).get('ot_actuation', {}) if os.path.isfile(dpath) else {}
if data.get('approver_group') != g.get('approver_group') or data.get('approval_valid_minutes') != g.get('approval_valid_minutes') \
        or set(data.get('agent_identities') or []) != set(g.get('never_approves') or []):
    errors.append("(7) the gate's data must match the register's approver group, validity window, and agent identities")
groups = {b.get('id'): b.get('group') for b in ent.get('bundles') or ent.get('entitlements') or []}
if g.get('approver_group') != groups.get('uas-operator'):
    errors.append("(7) the approver group must be the UAS operators' group")
if not {'approver', 'approved_at'} <= set(g.get('logged') or []):
    errors.append('(7) every decision logs the approver and the time')
if f"{g.get('approval_valid_minutes')} minutes" not in diagram:
    errors.append("(7) AISP Section 5 must state the approval's validity window")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(proh)} prohibited use cases, {len(assessed)} OT-adjacent assessments, {len(reg.get("paths") or [])} '
      'boundary paths, and the release gate, matched in the charter and the AISP.')
