"""Check the OT/legacy backup workstream. RC-1.4.1 to RC-1.4.3, under the Contingency
Plan's Section 4.

The rules:
  (1) Where captures go. The register names its delivery, its owner, and a window the zone
      model defines. Captures land in the staging share, in the path the dc-ot-captures
      Veeam job copies, and that job and an in-place export both protect the ground
      segment's configuration.
  (2) Capture methods. Every connected OT class in the secure baselines has a read-only
      capture method with its triggers, or a stated reason it is protected elsewhere.
  (3) What no capture may do. No agent, no polling of a loaded device, nothing outside the
      window, and no datalink key material.
  (4) The archive. Each capture records its asset, version, change, hash, and whether it
      is known good. Every captured class keeps at least three prior versions, and a
      version leaves only when its asset is decommissioned.
  (5) Restoration. The operations lead agreed the rules in writing, and only that role,
      which the contingency roster holds, may authorize an emergency restore, never to a
      station with an aircraft airborne under its control. Every captured class has a
      state to reach before its restore, and the fleet patch register's post-window checks
      cover it. An incident's restore passes the clean-state gate first, and the rules
      name when they are revisited.
  (6) The Contingency Plan describes the workstream and links this register.

Run from the repository root:
    python infra/backup/check_ot_captures.py [ot-captures.yaml] [Contingency-Plan.md]
"""
import datetime, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
R = yaml.safe_load(open(args[0] or os.path.join(HERE, 'ot-captures.yaml'), encoding='utf-8'))
CP = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read()


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


BASELINES = y('infra', 'network', 'ot-baselines.yaml')['classes']
SCHEDULES = y('infra', 'network', 'ot-zones.yaml')['schedules']
JOBS = {j['id']: j for j in y('infra', 'backup', 'jobs.yaml')['jobs']}
EXPORTS = y('infra', 'backup', 'exports.yaml')
CHECKS = y('infra', 'vpmp', 'fleet-patches.yaml')['post_window_checks']
ROSTER = {r['role'] for r in y('tools', 'contingency', 'plan.yaml')['roster']}
LEAD = "Fleet Operations' operations lead"
errors = []

# (1) Where captures go.
if not R.get('delivery') or not os.path.exists(os.path.join(ROOT, R['delivery'])):
    errors.append(f"(1) the delivery record {R.get('delivery')} is missing")
if R.get('owner') != 'Fleet Operations':
    errors.append('(1) Fleet Operations owns the OT captures')
if R.get('window') not in SCHEDULES:
    errors.append(f"(1) the window {R.get('window')!r} is not a schedule in ot-zones.yaml")
share = (EXPORTS.get('share') or {}).get('path', '')
if not str(R.get('lands_in', '')).startswith(share + '\\'):
    errors.append(f"(1) captures land in {R.get('lands_in')!r}, outside the staging share")
job = JOBS.get(R.get('job')) or {}
if R.get('lands_in') not in (job.get('paths') or []) or job.get('system') != 'Ground segment configuration':
    errors.append(f"(1) the job {R.get('job')} must copy {R.get('lands_in')} for the ground segment's configuration")
if not any(e.get('lands_in') == R.get('lands_in') and e.get('status') == 'in-place' and e.get('system') == 'Ground segment configuration'
           for e in EXPORTS.get('exports') or []):
    errors.append('(1) no in-place export in exports.yaml lands the captures for the ground segment configuration')

# (2) Capture methods.
captured = {}
for c in R.get('captures') or []:
    cls = c.get('class')
    captured[cls] = c
    if c.get('access') != 'read-only':
        errors.append(f'(2) {cls}: a capture only reads the device')
    for f in ('method', 'captures', 'triggers'):
        if not c.get(f):
            errors.append(f'(2) {cls}: names no {f}')
connected = {b['class'] for b in BASELINES}
skipped = R.get('not_captured') or {}
for cls in sorted(connected):
    if cls not in captured and not str(skipped.get(cls, '')).strip():
        errors.append(f'(2) {cls}: has neither a capture method nor a reason it is protected elsewhere')
for cls in sorted(set(captured) | set(skipped)):
    if cls not in connected:
        errors.append(f'(2) {cls}: is not a class in the secure baselines')

# (3) What no capture may do.
never = ' '.join(R.get('never') or []).lower()
for word in ('agent', 'poll', 'outside the maintenance window', 'key material'):
    if word not in never:
        errors.append(f'(3) the rules must forbid a capture that involves {word}')

# (4) The archive.
for f in ('asset', 'version', 'change', 'sha256', 'known_good', 'captured'):
    if f not in (R.get('record_fields') or []):
        errors.append(f'(4) each capture must record {f}')
ar = R.get('archive') or {}
depth = ar.get('depth') or {}
for cls in captured:
    if not isinstance(depth.get(cls), int) or depth[cls] < 3:
        errors.append(f'(4) {cls}: keeps fewer than three prior versions')
if not str(ar.get('remove_when')).startswith('The asset is decommissioned'):
    errors.append('(4) a version leaves the archive only when its asset is decommissioned')
if not str(ar.get('index', '')).startswith(str(R.get('lands_in')) + '\\'):
    errors.append('(4) the index sits beside the captures, so the job copies both')
if not os.path.exists(os.path.join(ROOT, str(ar.get('tool')))):
    errors.append(f"(4) the archive tool {ar.get('tool')} is missing")

# (5) Restoration.
rs = R.get('restoration') or {}
if LEAD not in (rs.get('agreed_by') or []):
    errors.append('(5) the operations lead must agree the restoration rules')
if rs.get('agreed') != 'DATE-PENDING' and not isinstance(rs.get('agreed'), datetime.date):
    errors.append('(5) the agreement carries its date')
if rs.get('in_window') != 'all' or rs.get('present') != 'Fleet Operations':
    errors.append('(5) every restore runs in a window with Fleet Operations present')
em = rs.get('emergency') or {}
if em.get('authorized_by') != LEAD or em.get('roster_role') not in ROSTER:
    errors.append('(5) only the operations lead, a role in the contingency roster, authorizes an emergency restore')
if 'airborne' not in str(em.get('never')):
    errors.append('(5) no emergency restore reaches a station with an aircraft airborne under its control')
states = rs.get('states') or {}
for cls in captured:
    if not str(states.get(cls, '')).strip():
        errors.append(f'(5) {cls}: names no state to reach before its restore')
    # A check for every class, such as the sensor profile, proves nothing about this one.
    if not any(isinstance(ch.get('applies_to'), list) and cls in ch['applies_to'] for ch in CHECKS):
        errors.append(f'(5) {cls}: no post-window check in fleet-patches.yaml names it')
if rs.get('verify') != 'post-window-checks':
    errors.append("(5) a restore is verified by the fleet patch register's post-window checks")
if not os.path.exists(os.path.join(ROOT, str(rs.get('after_incident')))):
    errors.append('(5) an incident restore passes the clean-state gate, which must exist')
if not rs.get('revisit_when'):
    errors.append('(5) the agreement names when it is revisited')

# (6) The Contingency Plan.
para = re.search(r'^\*\*Fleet equipment captures\.\*\* \*Traces to RC-1\.4\.1 to RC-1\.4\.3\.\*.*$', CP.replace('\r\n', '\n'), re.M)
if not para or 'ot-captures.yaml' not in para.group(0):
    errors.append('(6) the Contingency Plan must describe the fleet equipment captures and link this register')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(captured)} OT classes captured read-only in the window, {len(skipped)} protected elsewhere, '
      f'archive depths {sorted(depth.values())}, and a restoration agreement with {len(states)} safe states')
