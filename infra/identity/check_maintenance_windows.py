"""Check KESTREL's fleet maintenance windows. ID-4.5.1 to ID-4.5.7.

The rules:
  (1) The window is the zone model's schedule, and the firewall's brokered maintenance
      rule, the launcher's maintenance commands, the fleet fixes, and the rotation platform
      all use it. The register covers every operating site and the bench, and each piece
      of work that rides the window names a file that exists. ID-4.5.1.
  (2) Requests are decided by a safe approver group, never by the requester, and a vendor
      also needs the vendor support request type. ID-4.5.2.
  (3) The safe exists, its only users are the maintainer group, it records every session,
      and the group holds no one standing. The playbook calls the decision script, adds
      and removes the group's members, and ends live sessions. ID-4.5.3.
  (4) Every detection goes to the fleet watch and tests the hours the window and its
      extension span, on the right day. ID-4.5.4.
  (5) An extension needs two approvers, starts where the window ends and lasts its
      schedule, comes once per window, and the ground-segment root takes the site that
      has one. ID-4.5.5.
  (6) Every window record names a known site, tools from the inspection list each passed
      for its maintainer, and a review by an appointed ISSO whose recorded deviations are
      the ones the review script finds. ID-4.5.6 and ID-4.5.7.
  (7) Every inspection tool says how it is checked for modification and how its media is
      scanned. ID-4.5.7.
  (8) AMP Section 10 states the rules.

Run from the repository root: python infra/identity/check_maintenance_windows.py [maintenance-windows.yaml] [detections.yaml] [records-dir]
"""
import datetime, glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import maintenance_window

load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
text = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read().replace('\r\n', '\n')
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'maintenance-windows.yaml'), encoding='utf-8'))
dets = yaml.safe_load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, reg['sessions']['detections']), encoding='utf-8'))['detections']
rec_dir = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, reg['review']['records'])
zones = load('infra', 'network', 'ot-zones.yaml')
cmds = load('infra', 'network', 'ot-commands.yaml')
otd = load('infra', 'identity', 'ot-devices.yaml')
fleet = load('infra', 'vpmp', 'fleet-patches.yaml')
priv = load('infra', 'identity', 'privileged.yaml')
roles = load('infra', 'identity', 'roles.yaml')
vendor = load('infra', 'identity', 'vendor-support.yaml')
appts = load('tools', 'appointments', 'register.yaml')
playbook = text(*reg['enablement']['playbook'].split('/'))
root_vars = text('infra', 'network', 'ground-segment', 'variables.tf')
amp = text('tools', 'github', 'wiki', 'Account-Management-Plan.md')
DAYS = ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']
errors = []


def hours(schedule):
    """(day, start hour, end hour) of a one-day weekly schedule."""
    w = (zones.get('schedules') or {}).get(schedule, {}).get('weekly') or {}
    if len(w) != 1 or len(next(iter(w.values()))) != 1:
        return None
    d, (r,) = next(iter(w.items()))
    a, b = r.split('-')
    return DAYS.index(d.lower()), int(a[:2]), int(b[:2])


# (1)
sc = reg['schedule']
win = hours(sc['firewall_schedule'])
if not win:
    errors.append(f"{sc['firewall_schedule']}: the zone model has no one-day weekly schedule by that name")
maint = next((r for c in zones['conduits'] for r in c['rules'] if r['name'] == 'c5-brokered-maintenance'), {})
if maint.get('schedule') != sc['firewall_schedule']:
    errors.append('the brokered maintenance rule does not run on the window')
if cmds.get('maintenance_schedule') != sc['firewall_schedule'] or fleet.get('window') != sc['firewall_schedule']:
    errors.append('the launcher maintenance commands and the fleet fixes must use the window')
plat = otd['rotation']['platform']
if plat['name'] != sc['rotation_platform'] or otd['rotation']['window'] != sc['firewall_schedule']:
    errors.append('the rotation platform is not bound to the window')
elif win and ([d.lower()[:3] for d in plat['execution_days']] != [DAYS[win[0]][:3]] or (plat['from_hour'], plat['to_hour']) != (win[1], win[2])):
    errors.append("the rotation platform's days and hours differ from the window")
if set(sc['sites']) != {s['id'] for s in zones['sites']} | {'bench'}:
    errors.append('the schedule covers every operating site and the bench')
for r in sc['rides']:
    if r.get('file') and not os.path.exists(os.path.join(ROOT, r['file'])):
        errors.append(f"{r['work']}: {r['file']} does not exist")

# (2)
rq = reg['request']
approvers = {g['group'] for g in roles['groups'] if 'cyberark/Safe approver' in (g.get('roles') or [])}
if rq['approver_group'] not in approvers:
    errors.append(f"{rq['approver_group']} is not a safe approver group")
if rq['self_approval'] is not False:
    errors.append('no one approves their own request')
if rq['vendor_needs'] != vendor['request']['request_type']:
    errors.append('a vendor engineer needs the vendor support request type')
if set(rq['jira_fields']) - {'window', 'site', 'change', 'maintainer', 'devices', 'tools', 'inspections', 'vendor_case', 'approver'}:
    errors.append('a request field the decision script does not read')

# (3)
en = reg['enablement']
safe = next((s for s in priv['cyberark']['safes'] if s['name'] == en['safe']), None)
if not safe or safe['users'] != en['group'] or safe['approvers'] != rq['approver_group']:
    errors.append(f"{en['safe']}: its users must be {en['group']} and its approvers {rq['approver_group']}")
if priv['cyberark']['master_policy'].get('record_and_save_session_activity') is not True:
    errors.append('the vault must record every session')
if en['standing_members'] != 'none':
    errors.append('the maintainer group holds no one outside a window')
for need in (en['decides'].split('/')[-1], 'Add-ADGroupMember', 'Remove-ADGroupMember', '/Terminate', 'sweep'):
    if need not in playbook:
        errors.append(f'the window playbook does not use {need}')
if en['backstop_schedule'] != 'hourly':
    errors.append('the backstop sweep runs every hour')

# (4)
ext = reg['extension']
eh = hours(ext['schedule'])
if win and eh:
    span = (win[0], win[1], eh[2])
    for d in dets:
        q = ' '.join(d['search'].split())
        m = re.search(r'utc_day=(\d) AND utc_hour>=(\d+) AND utc_hour<(\d+)', q)
        if not m or tuple(int(x) for x in m.groups()) != span:
            errors.append(f"{d['name']}: does not test the window's day and hours {span}")
        if d.get('queue') != 'fleet-operations-watch':
            errors.append(f"{d['name']}: goes to the fleet watch")
if not dets:
    errors.append('no detection watches maintenance outside the window')

# (5)
if len(ext['approvers']) != 2 or ext['per_window'] != 1:
    errors.append('an extension needs two approvers and comes once per window')
if not eh or not win or eh[0] != win[0] or eh[1] != win[2] or (eh[2] - eh[1]) * 60 != ext['max_minutes']:
    errors.append('the extension starts where the window ends and lasts its schedule')
if 'variable "extended_sites"' not in root_vars:
    errors.append('the ground-segment root takes no extended site')

# (6) and (7)
tools = {t['id']: t for t in reg['inspection']['tools']}
for t in tools.values():
    if not t.get('modification') or not t.get('media'):
        errors.append(f"{t['id']}: says how it is checked for modification and how its media is scanned")
isso = {l['holder'] for l in appts['letters'] if l['role'] == 'ISSO' and l['status'] == 'current'}
records = sorted(glob.glob(os.path.join(rec_dir, '*.yaml')))
if not records:
    errors.append('no window record is filed')
for p in records:
    r = yaml.safe_load(open(p, encoding='utf-8'))
    i = r.get('id', os.path.basename(p))
    if r.get('site') not in sc['sites']:
        errors.append(f"{i}: site {r.get('site')} has no window")
    day = (r.get('window') or {}).get('date')
    if isinstance(day, datetime.date) and win and (day.weekday() + 1) % 7 != win[0]:
        errors.append(f'{i}: {day} is not a day of the window')
    passed = {(x['maintainer'], x['tool']) for x in r.get('inspections') or [] if x.get('result') == 'passed'}
    for q in r.get('requests') or []:
        for t in q.get('tools') or []:
            if t not in tools:
                errors.append(f"{i}: {q['id']} brings {t}, which the inspection list lacks")
            elif (q['maintainer'], t) not in passed:
                errors.append(f"{i}: {q['id']} brings {t} without a passed inspection")
        if q.get('approver') == q.get('maintainer'):
            errors.append(f"{i}: {q['id']} was approved by its own maintainer")
    rv = r.get('review') or {}
    if str(rv.get('by', '')).replace('ISSO ', '') not in isso:
        errors.append(f'{i}: reviewed by someone who is not an appointed ISSO')
    found = maintenance_window.review(r)
    if sorted(found) != sorted(rv.get('findings') or []):
        errors.append(f'{i}: the review records {rv.get("findings")}, but the record shows {found}')

# (8)
sec = re.search(r'^## 10\. .*?(?=^## |\Z)', amp, re.S | re.M)
sec = sec.group(0) if sec else ''
for phrase in ('Fleet Maintenance Access', 'no one approves their own', 'holds no one outside a window', 'at most two hours',
               'within one business day after it closes', 'tool inspection station', 'Tuesday from 02:00 to 06:00 UTC'):
    if phrase not in sec:
        errors.append(f'AMP Section 10 does not say: {phrase}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(sc['sites'])} sites on one weekly window, {len(tools)} inspected tools, {len(dets)} detections, "
      f"and {len(records)} window record reviewed")
