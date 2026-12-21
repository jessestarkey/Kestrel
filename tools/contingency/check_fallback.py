"""Check the manual and degraded-mode fallback register. RC-3.5.1 to RC-3.5.3.

The rules:
  (1) Procedures. Every process has an author, a mode, what it cannot do, the inputs
      captured by hand, the approvals that stand in for automated ones, how long it can
      be sustained and what limits that, a reconciliation and its order, and at least one
      step. Every fallback the business impact analysis names is a process here.
  (2) The CP's Section 5 fallback table lists the same processes, modes, limits, and
      reconciliations, in the same order, and states how long each can be sustained.
  (3) Triggers. Each is observable: it names who observes it, the signal, and a duration,
      and each process falls back under at least one trigger. A trigger an incident starts
      names the IRP severities. The CP's Section 5 lists every trigger's condition.
  (4) Authority. The declaring and ending roles are the roster's fallback authority, with
      the same primary and backup, the immediate decision is confirmed by the program
      manager, a fallback ends only on stated conditions, and the CP states both.
  (5) Training. Every roster role trains, within 30 days at most, on change, and each year,
      and content is reviewed after every drill and activation. The CP states the period.
  (6) Drills. Every trigger is drilled each year, no drill runs on a live station, and the
      first drill opens after Phase 2 ends.

Run from the repository root: python tools/contingency/check_fallback.py [fallback.yaml] [cp-page]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'fallback.yaml'), encoding='utf-8'))
cp = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
plan = yaml.safe_load(open(os.path.join(HERE, 'plan.yaml'), encoding='utf-8'))
bia = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'business-impact.yaml'), encoding='utf-8'))
errors = []


def section(title):
    m = re.search(rf'^## {re.escape(title)}.*?(?=^## |\Z)', cp, re.S | re.M)
    return m.group(0) if m else ''


def flat(text):
    return ' '.join(text.split())


sec5 = section('5. ')
sec5_flat = flat(sec5)

# (1) Procedures.
procs = reg.get('processes') or []
names = [p.get('process') for p in procs]
for p in procs:
    for k in ('author', 'mode', 'cannot', 'hand_inputs', 'substitute_approvals', 'limit', 'reconcile', 'reconcile_order', 'steps'):
        if not p.get(k):
            errors.append(f"(1) {p.get('process')}: needs {k}")
    s = p.get('sustain_hours')
    if s != 'indefinite' and not (isinstance(s, int) and s > 0):
        errors.append(f"(1) {p.get('process')}: sustain_hours must be a number of hours or indefinite")
    for st in p.get('steps') or []:
        if not st.get('by') or not st.get('do'):
            errors.append(f"(1) {p.get('process')}: every step names who performs it and what they do")
for b in bia.get('processes') or []:
    if b.get('fallback') and b['fallback'] not in names:
        errors.append(f"(1) the business impact analysis names fallback {b['fallback']!r}, which has no procedure")

# (2) The CP's fallback table.
table = [tuple(c.strip() for c in m) for m in re.findall(r'^\| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \|$', sec5, re.M)]
table = [r for r in table if r[0] not in ('Process',) and not set(r[0]) <= {'-'}]
want = [(p['process'], p['mode'], p['cannot'], p['reconcile']) for p in procs]
if table != want:
    errors.append("(2) the CP's Section 5 fallback table must match the register's processes, in order")
for p in procs:
    s = p.get('sustain_hours')
    phrase = 'without limit' if s == 'indefinite' else f'{s} hours'
    if not re.search(rf'\| {re.escape(p["process"])} \| {re.escape(phrase)} \|', sec5):
        errors.append(f"(2) the CP's Section 5 must state that {p['process']} can be sustained {phrase}")

# (3) Triggers.
trigs = reg.get('triggers') or []
covered = set()
for t in trigs:
    m = t.get('measure') or {}
    if not t.get('observed_by') or not m.get('signal') or not isinstance(m.get('minutes'), int):
        errors.append(f"(3) {t.get('id')}: a trigger names who observes it, its signal, and a duration")
    if 'incident' in str(t.get('condition', '')).lower() and not m.get('severity'):
        errors.append(f"(3) {t.get('id')}: a trigger an incident starts names the IRP severities that invoke it")
    for p in t.get('processes') or []:
        if p not in names:
            errors.append(f"(3) {t.get('id')}: names {p!r}, which has no procedure")
        covered.add(p)
    if flat(str(t.get('condition'))) not in sec5_flat:
        errors.append(f"(3) the CP's Section 5 must list the trigger '{t.get('condition')}'")
for n in names:
    if n not in covered:
        errors.append(f'(3) {n}: no trigger starts its fallback')

# (4) Authority.
au = reg.get('authority') or {}
roster = {r['role']: r for r in plan.get('roster') or []}
role = roster.get(au.get('roster_role'))
if not role:
    errors.append(f"(4) the roster has no role {au.get('roster_role')!r}")
else:
    for k in ('declare', 'end'):
        a = au.get(k) or {}
        if a.get('primary') != role['primary'] or a.get('backup') != role['backup']:
            errors.append(f"(4) the {k} authority must be the roster's {role['primary']}, backed by {role['backup']}")
imm = au.get('immediate') or {}
if imm.get('confirmed_by') != (role or {}).get('primary') or not imm.get('confirm_within_hours'):
    errors.append('(4) the immediate decision is confirmed by the fallback authority, within a stated time')
if len(au.get('end_when') or []) < 2:
    errors.append('(4) a fallback ends only on stated conditions')
if 'declares fallback and ends it' not in sec5_flat or 'Ending a fallback' not in sec5_flat:
    errors.append("(4) the CP's Section 5 must state who declares and ends a fallback, and when one ends")

# (5) Training.
tr = reg.get('training') or {}
trained = {r.get('role') for r in tr.get('roles') or []}
for r in roster:
    if r not in trained:
        errors.append(f'(5) the roster role {r!r} takes no contingency training')
if not isinstance(tr.get('due_days'), int) or tr['due_days'] > 30 or tr.get('cycle_months') != 12 or not tr.get('retrain_on') or not tr.get('content_review'):
    errors.append('(5) training is due within 30 days of a role, on change, and each year, with its content reviewed')
if f"within {tr.get('due_days')} days of assignment" not in sec5_flat:
    errors.append("(5) the CP's Section 5 must state the training period")

# (6) Drills.
dr = reg.get('drills') or {}
drilled = {s.get('trigger') for s in dr.get('scenarios') or []}
for t in trigs:
    if t.get('id') not in drilled:
        errors.append(f"(6) {t.get('id')}: no drill exercises it")
for s in dr.get('scenarios') or []:
    if s.get('run') not in (dr.get('where') or []) or 'live' in str(s.get('run')):
        errors.append(f"(6) {s.get('id')}: runs as {s.get('run')!r}, not a tabletop, the simulator, or the spare station")
if dr.get('cadence') != 'Periodic (Annual)' or str(dr.get('first', '')) <= '2028-12':
    errors.append('(6) drills run each year, and the first opens after Phase 2 ends')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(procs)} manual procedures, {len(trigs)} triggers, {len(trained)} trained roles, and '
      f'{len(dr.get("scenarios") or [])} drills, matched in the Contingency Plan.')
