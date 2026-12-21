"""Check fleet containment's ratings, approval routing, and manual runbook. RS-3.3.1 to
RS-3.3.3, under IRP Section 5.

The rules:
  (1) Every rating is prohibited, operations approval, or Fleet Operations, and none is
      unattended. A station, launcher, datalink, or aircraft is never contained while an
      aircraft under its control is airborne. An unknown asset needs approval.
  (2) Every connected OT device class is rated by exactly one asset, and every class an
      asset names is in the OT device register.
  (3) Every asset has a runbook procedure, every step names who takes it and the safe
      state it needs, and every procedure names its degraded mode and how it is undone.
      Rehearsal is by discussion or simulator only, as the exercise plan allows.
  (4) The approval routing names its approvers, its path, its deadline, and what happens
      without an answer, and IRP Section 5 states the same deadline and time limit.
  (5) IRP Section 5's fleet table lists exactly the ratings here.
  (6) Every fleet device on the spares bench is prohibited in the containment register,
      so the SOAR guard refuses it, and names its runbook procedure instead.

Run from the repository root:
    python infra/response/check_fleet_containment.py [fleet-containment.yaml] [fleet-runbook.yaml] [irp-page]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 3
REG = yaml.safe_load(open(args[0] or os.path.join(HERE, 'fleet-containment.yaml'), encoding='utf-8'))
RUN = yaml.safe_load(open(args[1] or os.path.join(HERE, 'fleet-runbook.yaml'), encoding='utf-8'))
IRP = open(args[2] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read()
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
otd = load('infra', 'identity', 'ot-devices.yaml')
cont = load('infra', 'response', 'containment.yaml')
ex = load('infra', 'response', 'exercises.yaml')
WORD = {'prohibited': 'Prohibited', 'operations-approval': 'Operations approval', 'fleet-operations': 'Fleet Operations may act'}
NEVER_AIRBORNE = {'Ground control stations', 'Launch and recovery equipment', 'Command and payload datalinks', 'Aircraft'}
APPROVER = 'The operations lead or the shift lead at that site'
errors = []

# (1) Ratings.
assets = REG['assets']
for a in assets:
    for st in ('airborne', 'ground'):
        if a.get(st) not in WORD:
            errors.append(f"{a['row']}: its {st} rating {a.get(st)!r} is not one of {sorted(WORD)}")
    if set(a['classes']) & NEVER_AIRBORNE and a.get('airborne') != 'prohibited':
        errors.append(f"{a['row']}: may be contained while an aircraft under its control is airborne")
    if not a.get('consequence'):
        errors.append(f"{a['row']}: says nothing about what containing it would do")
if REG.get('default') != 'operations-approval':
    errors.append('an asset whose class is unknown must need operations approval')
if REG.get('review_cadence') != 'Periodic (Annual)' or RUN.get('review_cadence') != 'Periodic (Annual)':
    errors.append('the ratings and the runbook are each reviewed Periodic (Annual)')

# (2) Classes.
live = {c['class'] for c in otd['classes'] if not c.get('excluded') and c.get('connected') is not False}
named = [k for a in assets for k in a['classes']]
for k in sorted(live):
    if named.count(k) != 1:
        errors.append(f'{k}: rated by {named.count(k)} assets, not exactly one')
for k in sorted(set(named) - {c['class'] for c in otd['classes']}):
    errors.append(f'{k}: not a class in the OT device register')

# (3) The runbook.
procs = {p['id']: p for p in RUN['procedures']}
for a in assets:
    p = procs.get(a.get('procedure'))
    if not p or p.get('asset') != a['row']:
        errors.append(f"{a['row']}: names procedure {a.get('procedure')!r}, which the runbook lacks or gives another asset")
for p in procs.values():
    if not p.get('steps') or not p.get('degraded_mode') or not p.get('restore'):
        errors.append(f"{p['id']}: needs its steps, its degraded mode, and how it is undone")
    for i, s in enumerate(p.get('steps') or [], 1):
        if not s.get('by') or not s.get('do') or not s.get('safe_state'):
            errors.append(f"{p['id']} step {i}: needs who takes it, what they do, and the safe state it needs")
for p in sorted(set(procs) - {a.get('procedure') for a in assets}):
    errors.append(f'{p}: a runbook procedure no asset uses')
if not RUN.get('approved_by') or not RUN.get('approved'):
    errors.append('the runbook is not pre-approved by operations')
if set(RUN.get('rehearsal') or ['live']) - {'discussion', 'simulator'} or ex['program'].get('fleet_participation') != 'discussion':
    errors.append('fleet procedures are rehearsed only by discussion or on the simulator')

# (4) Routing.
r = REG['routing']
mins = r.get('answer_within_minutes')
if not r.get('approvers') or not r.get('path') or not r.get('no_answer') or not r.get('escalation') or not r.get('recorded'):
    errors.append('the routing needs its approvers, path, escalation, what happens without an answer, and its record')
if not isinstance(mins, int) or not 0 < mins <= 15:
    errors.append('an approval must be answered within 15 minutes at most')
sec5 = IRP.split('## 5. Containment Authorities', 1)[-1].split('\n## ', 1)[0]
fleet = sec5.split('**Fleet and ground segment actions.**', 1)[-1]
if f'within {mins} minutes' not in fleet:
    errors.append(f'IRP Section 5 does not give the {mins}-minute deadline')
for a in assets:
    if a.get('limit_hours') and f"limited to {a['limit_hours']} hours" not in fleet:
        errors.append(f"{a['row']}: IRP Section 5 does not limit it to {a['limit_hours']} hours")

# (5) The IRP's fleet table.
def cell(a, st):
    w = WORD.get(a.get(st), '?')
    return w + (f", limited to {a['limit_hours']} hours" if a.get('limit_hours') and a.get(st) != 'prohibited' else '')
want = {a['row']: (cell(a, 'airborne'), cell(a, 'ground')) for a in assets}
have = {}
for m in re.finditer(r'^\|([^|]+)\|([^|]+)\|([^|]+)\|\s*$', fleet, re.M):
    c = [x.strip() for x in m.groups()]
    if c[0] not in ('Asset', '---'):
        have[c[0]] = (c[1], c[2])
for k in sorted(set(want) | set(have)):
    if want.get(k) != have.get(k):
        errors.append(f'{k}: IRP Section 5 shows {have.get(k)}, the register rates it {want.get(k)}')

# (6) Bench devices in the containment register.
by_class = {k: a for a in assets for k in a['classes']}
held = {x['asset']: x for x in cont['assets']}
for d in otd['devices']:
    a = by_class.get(d['class'])
    if not a:
        continue
    x = held.get(d['id'])
    if not x or x.get('disposition') != 'prohibited' or a['procedure'] not in str(x.get('instead')) or x.get('approver') != APPROVER:
        errors.append(f"{d['id']}: the containment register must hold it as prohibited, with {a['procedure']} instead and {APPROVER!r} approving")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(assets)} fleet assets rated airborne and on the ground, {len(procs)} pre-approved manual procedures, "
      f"and approval within {mins} minutes, all matching IRP Section 5")
