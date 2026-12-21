"""Check KESTREL's incident response team register. RS-1.2.1 to RS-1.2.4, under IRP Section 1.

The rules:
  (1) Roles. The register lists exactly the roles in IRP Section 1's table, and each role's
      holder and authority match the table word for word.
  (2) Responders. The ISSM and every ISSO hold a current appointment in the appointment
      register under the same name and role, and every current appointment is listed. Each
      analyst holds the security-analyst bundle.
  (3) Facilities. Every facility a responder is admitted to is known, and each has at least
      its minimum number of admitted responders.
  (4) On call. Each rotation has its minimum members, the staffing in resourcing matches
      the responders, and IRP Section 1 states the same staffing.
  (5) Escalation. The AI board threshold is a severity the model defines and matches IRP
      Section 1, and each AI reporting trigger names an obligation in reporting.yaml.
  (6) Training. The curriculum exists, is due before the role, and repeats each year for the
      security-analyst bundle. Every responder role has a module. Each module names runbooks
      that exist, is aligned with an IRP version the history records, and is no older than
      any runbook it uses. Exercise pages reach the trainee only.
  (7) Resourcing. Each tooling line names a contract the Security Implementation Plan lists,
      and the program manager's endorsement is standing and reviewed each year.

Run from the repository root:
    python infra/response/check_team.py [team] [irp] [notification] [severity] [reporting]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 5


def y(path):
    return yaml.safe_load(open(path, encoding='utf-8'))


T = y(args[0] or os.path.join(HERE, 'team.yaml'))
IRP = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
N = y(args[2] or os.path.join(HERE, 'notification.yaml'))
S = y(args[3] or os.path.join(HERE, 'severity.yaml'))
REP = y(args[4] or os.path.join(HERE, 'reporting.yaml'))
APPT = y(os.path.join(ROOT, 'tools', 'appointments', 'register.yaml'))
TRAIN = y(os.path.join(ROOT, 'infra', 'identity', 'training.yaml'))
ENT = y(os.path.join(ROOT, 'infra', 'identity', 'entitlements.yaml'))
RB = {r['id']: r for r in y(os.path.join(HERE, 'runbooks.yaml'))['runbooks']}
SIP = open(os.path.join(ROOT, 'docs', '04-sip', 'index.md'), encoding='utf-8').read()
WORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight'}
errors = []


def ver(v):
    return tuple(int(x) for x in str(v).split('.'))


sec1 = re.search(r'^## 1\. .*?(?=^## |\Z)', IRP, re.S | re.M)
sec1 = sec1.group(0) if sec1 else ''
table = {}
for m in re.finditer(r'^\| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \|\s*$', sec1, re.M):
    if m.group(1) not in ('Role',) and not set(m.group(1)) <= {'-'}:
        table[m.group(1)] = (m.group(2), m.group(3))
history = IRP.split('### Version History', 1)[-1].split('\n\n**', 1)[0]
irp_versions = set(re.findall(r'^\| (\d+\.\d+) \|', history, re.M))

# (1) Roles.
roles = {r['role']: r for r in T.get('roles') or []}
for name in sorted(set(table) - set(roles)):
    errors.append(f'IRP Section 1 names the role {name!r}, which the register does not')
for name, r in roles.items():
    if name not in table:
        errors.append(f'{name}: not a role in IRP Section 1')
    elif table[name] != (r.get('holder'), r.get('authority')):
        errors.append(f'{name}: its holder or authority differs from IRP Section 1')

# (2) Responders.
people = T.get('responders') or []
current = {(a['holder'], a['role']): a['id'] for a in APPT['letters'] if a.get('status') == 'current' and a['role'] in ('ISSM', 'ISSO')}
listed = set()
bundles = {b['id'] for b in ENT['bundles']}
for p in people:
    if p['role'] in ('ISSM', 'ISSO'):
        if current.get((p['name'], p['role'])) != p.get('appointment'):
            errors.append(f"{p['name']}: holds no current {p['role']} appointment {p.get('appointment')} in the appointment register")
        listed.add((p['name'], p['role']))
    elif p['role'] == 'Security analyst':
        if p.get('bundle') != 'security-analyst' or 'security-analyst' not in bundles:
            errors.append(f"{p['name']}: an analyst holds the security-analyst bundle")
    else:
        errors.append(f"{p['name']}: role {p['role']!r} is not ISSM, ISSO, or Security analyst")
    if p.get('on_call') not in ('primary', 'backup', 'escalation'):
        errors.append(f"{p['name']}: on_call must be primary, backup, or escalation")
for key in sorted(set(current) - listed):
    errors.append(f'{key[0]}: holds a current {key[1]} appointment but is not a responder')

# (3) Facilities.
fac = T.get('facilities') or {}
for p in people:
    for f in p.get('admitted') or []:
        if f not in fac:
            errors.append(f"{p['name']}: admitted to unknown facility {f}")
for f, d in fac.items():
    n = sum(1 for p in people if f in (p.get('admitted') or []))
    if n < d.get('min_admitted', 1):
        errors.append(f"{f}: {n} responders can be admitted, fewer than its minimum of {d.get('min_admitted')}")

# (4) On call and staffing.
oc = T.get('on_call') or {}
for rot, need in (oc.get('min_members') or {}).items():
    have = sum(1 for p in people if p.get('on_call') == rot)
    if have < need:
        errors.append(f'the {rot} rotation has {have} members, fewer than {need}')
staff = (T.get('resourcing') or {}).get('staffing') or {}
counts = {'isso': sum(p['role'] == 'ISSO' for p in people), 'security_analyst': sum(p['role'] == 'Security analyst' for p in people)}
for k, v in counts.items():
    if staff.get(k) != v:
        errors.append(f'resourcing: staffs {staff.get(k)} for {k}, but the register lists {v}')
want = f"{WORDS.get(staff.get('isso'), '?')} ISSOs and {WORDS.get(staff.get('security_analyst'), '?')} security analysts"
if want not in sec1:
    errors.append(f"IRP Section 1 must state the staffing as '{want}'")
for rot in ('security-primary', 'security-backup', 'security-escalation'):
    src = str((N.get('rotations') or {}).get(rot, {}).get('from', ''))
    if not src.startswith('team.yaml on_call.') or src.split('.')[-1] not in oc:
        errors.append(f'notification.yaml: rotation {rot} must come from a rotation in team.yaml')

# (5) Escalation.
ai = T.get('ai_escalation') or {}
board = ai.get('board_at_severities') or []
if not board or not set(board) <= set(S['tiers']):
    errors.append('ai_escalation: the board threshold must be severities the model defines')
else:
    phrase = 'An AI incident of severity ' + ' or '.join(str(s) for s in board) + f" goes to the {ai.get('board')} within {ai.get('board_within')}"
    if phrase not in sec1:
        errors.append(f"IRP Section 1 must say: '{phrase}'")
obligations = {o['obligation'] for o in REP.get('obligations') or []}
for t in ai.get('external_triggers') or []:
    if t.get('obligation') not in obligations:
        errors.append(f"ai_escalation: trigger '{t.get('when')}' names {t.get('obligation')!r}, which is no obligation in reporting.yaml")
if not ai.get('model_owner') or not ai.get('use_case_owner'):
    errors.append('ai_escalation: names the model owner and the use case owner')

# (6) Training.
tr = T.get('training') or {}
cur = next((c for c in TRAIN['curricula'] if c['id'] == tr.get('curriculum')), None)
if not cur or 'security-analyst' not in cur['applies_to'].get('bundles', []) or cur.get('before') != 'role' or cur.get('cycle_months', 99) > 12:
    errors.append('training: the curriculum must exist, apply to the security-analyst bundle, be due before the role, and repeat each year')
if tr.get('cycle_months', 99) > 12 or tr.get('before') != 'on-call':
    errors.append('training: modules are taken before on call and repeated each year')
if (tr.get('environment') or {}).get('pages') != 'trainee only':
    errors.append('training: an exercise page must reach the trainee only, never a live rotation')
covered = set()
for m in tr.get('modules') or []:
    covered |= set(m.get('roles') or [])
    if not m.get('simulated'):
        errors.append(f"{m.get('id')}: a module runs as a simulated incident")
    av = str(m.get('aligned_irp_version'))
    if av not in irp_versions:
        errors.append(f"{m.get('id')}: aligned with IRP {av}, which the history does not record")
        continue
    for rid in m.get('runbooks') or []:
        if rid not in RB:
            errors.append(f"{m.get('id')}: names runbook {rid}, which does not exist")
        elif ver(RB[rid]['irp_version']) > ver(av):
            errors.append(f"{m.get('id')}: older than runbook {rid}, revised with IRP {RB[rid]['irp_version']}")
for role in sorted({p['role'] for p in people} - covered):
    errors.append(f'training: no module covers the {role} role')

# (7) Resourcing.
res = T.get('resourcing') or {}
contracts = set(re.findall(r'^\| (C\d+) \|', SIP, re.M))
for t in res.get('tooling') or []:
    if t.get('contract') not in contracts:
        errors.append(f"resourcing: {t.get('item')} names contract {t.get('contract')}, which the Security Implementation Plan does not list")
e = res.get('endorsement') or {}
if e.get('kind') != 'standing' or not str(e.get('review', '')).startswith('annual') or 'program manager' not in str(e.get('by')):
    errors.append("resourcing: the program manager's endorsement is standing and reviewed each year")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(roles)} response roles, {len(people)} responders across {len(fac)} facilities, "
      f"{len(tr.get('modules') or [])} training modules, and the staffing match IRP Section 1")
