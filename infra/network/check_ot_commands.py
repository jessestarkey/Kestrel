"""Check the ground segment's command inspection. NE-2.11.1 to NE-2.11.4.

The rules:
  (1) The protocol's parent is a control system application in the zone model, carried by
      the conduit rule named. Every command has a unique opcode and an application name
      PAN-OS accepts, in a known class and mode. A command under tuning names the review
      that settles it, and no review is overdue on the demo clock.
  (2) No role is allowed a maintenance or prohibited command outside the maintenance
      window, a maintenance command is allowed only through the schedule the zone model
      defines, and the role blocks fit inside the stations zone without overlapping.
  (3) Every control system application the zone model lists is either inspected at a
      point here or named as not inspected with a reason. Every inspection point records
      its failure disposition and who decided it, and a fail-open point names its
      fallback rule and the detections that compensate. Content inspection overflow
      forwards only because a fallback rule exists to admit it.
  (4) The detections name every rule the root builds for C2 and the DMZ deny, and the
      file sits in the human-only list, so no playbook acts on a fleet finding.
  (5) CMP Sections 8 and 11 describe the inspection, the fallback, and the tuning rule.

Run from the repository root: python infra/network/check_ot_commands.py [ot-commands.yaml]
"""
import datetime, glob, ipaddress, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'ot-commands.yaml'), encoding='utf-8'))
zones = load('infra', 'network', 'ot-zones.yaml')
auto = load('infra', 'splunk', 'automation.yaml')
cmp = ' '.join(open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read().split())
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
CLASSES = {'status', 'launch', 'recovery', 'maintenance', 'prohibited'}
errors = []

# (1) The protocol and its commands.
proto = reg['protocol']
control = zones['applications']['control_system']
rules = {r['name']: (c['id'], r) for c in zones['conduits'] for r in c['rules']}
if proto['parent'] not in control:
    errors.append(f"{proto['parent']}: is not a control system application in the zone model")
if proto['conduit_rule'] not in rules or proto['parent'] not in rules[proto['conduit_rule']][1]['applications']:
    errors.append(f"{proto['conduit_rule']}: is not the zone model rule carrying {proto['parent']}")
parts = re.split(r'\\x(.*?)\\x', proto['parent_pattern'])
if sum(len(x.split()) if i % 2 else len(x) for i, x in enumerate(parts)) < 7:
    errors.append('the parent pattern carries fewer than seven fixed bytes')
cmds = reg['commands']
for k in ('app', 'opcode'):
    vals = [c[k] for c in cmds]
    for v in sorted({v for v in vals if vals.count(v) > 1}):
        errors.append(f'{v}: two commands share this {k}')
q = (clock.month - 1) // 3 + 1
for c in cmds:
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,30}', c['app']) or c['app'] in control:
        errors.append(f"{c['app']}: is not a PAN-OS object name of at most 31 characters, or clashes with the parent")
    if not re.fullmatch(r'[0-9a-f]{4}', str(c['opcode'])):
        errors.append(f"{c['app']}: its opcode is not two bytes in hex")
    if c.get('class') not in CLASSES or c.get('mode') not in ('block', 'detect'):
        errors.append(f"{c['app']}: class {c.get('class')!r} or mode {c.get('mode')!r} is not one this file defines")
    if c.get('mode') == 'detect':
        m = re.fullmatch(r'(\d{4})-Q([1-4])', str(c.get('review', '')))
        if c.get('class') in ('maintenance', 'prohibited'):
            errors.append(f"{c['app']}: a {c['class']} command is never left under tuning")
        if not m:
            errors.append(f"{c['app']}: is under tuning but names no review quarter")
        elif (int(m.group(1)), int(m.group(2))) < (clock.year, q):
            errors.append(f"{c['app']}: its tuning review {c['review']} has passed without settling it")
    if not c.get('does'):
        errors.append(f"{c['app']}: says nothing about what it does")
first_due = reg['tuning']['first_due']
filed = sorted(glob.glob(os.path.join(ROOT, reg['tuning']['reviews'], '[0-9]*.yaml')))
if clock > first_due and not filed:
    errors.append(f'no tuning review has been filed, and the first was due {first_due}')
if reg['tuning'].get('cadence') != 'Periodic (Quarterly)':
    errors.append('the tuning cadence must be Periodic (Quarterly), as NE-2.11.4 sets')

# (2) Roles and the maintenance window.
st = zones['zones']['stations']
blocks = []
for name, role in reg['roles'].items():
    if set(role['allowed']) & {'maintenance', 'prohibited'}:
        errors.append(f'{name}: is allowed maintenance or prohibited commands at all times')
    if 'prohibited' in role.get('maintenance', []) or set(role.get('maintenance', [])) - {'maintenance'}:
        errors.append(f'{name}: its maintenance window allows more than maintenance commands')
    if set(role['allowed']) - CLASSES:
        errors.append(f'{name}: names a class this file does not define')
    blocks.append((name, role['block']))
nums = [b for _, b in blocks]
if len(set(nums)) != len(nums) or any(not (1 <= b < 32) for b in nums):
    errors.append('each role needs its own /29 block inside the stations zone, other than the first')
for s in zones['sites']:
    zone = list(ipaddress.ip_network(s['range']).subnets(new_prefix=24))[st['octet']]
    for name, b in blocks:
        if not list(zone.subnets(new_prefix=29))[b].subnet_of(zone):
            errors.append(f"{s['id']}: the {name} block falls outside its stations zone")
if reg['maintenance_schedule'] not in (zones.get('schedules') or {}):
    errors.append(f"{reg['maintenance_schedule']}: the zone model defines no such schedule")
if 'operational' not in reg['roles']:
    errors.append('the operational role, whose block the fallback rule admits, is missing')

# (3) Inspection points and their failure dispositions.
points = reg['inspection_points']
inspected = {rules[proto['conduit_rule']][0]} if proto['conduit_rule'] in rules else set()
for p in points:
    if p.get('failure') not in ('open', 'closed') or not p.get('why') or not p.get('decided_with'):
        errors.append(f"{p['id']}: needs its failure disposition, why, and who decided it")
    if p.get('failure') == 'open' and (not p.get('fallback_rule') or not p.get('compensating')):
        errors.append(f"{p['id']}: fails open with no fallback rule or no compensating detection")
    if p.get('failure') == 'closed' and not p.get('deny_rule'):
        errors.append(f"{p['id']}: fails closed but names no rule that refuses the traffic")
for c in zones['conduits']:
    carried = {a for r in c['rules'] for a in r['applications'] if a in control}
    if carried and c['id'] not in inspected and c['id'] not in (reg.get('not_inspected') or {}):
        errors.append(f"{c['id']}: carries {sorted(carried)} but is neither inspected nor recorded as not inspected")
if reg['content_id'].get('forward_exceeding_appid_queue') and not any(p.get('failure') == 'open' for p in points):
    errors.append('inspection overflow is forwarded, but no fail-open point has a fallback rule to admit it')

# (4) Detections and automation.
det_file = reg['detections']
dets = yaml.safe_load(open(os.path.join(ROOT, det_file), encoding='utf-8'))['detections']
text = ' '.join(d['search'] for d in dets)
names = {d['name'] for d in dets} | {d['name'] for d in load('infra', 'splunk', 'detections', 'ot-conduits.yaml')['detections']}
c2 = proto['conduit_rule']
built = [f'{c2}-unapproved', f'{c2}-fallback'] + [p['deny_rule'] for p in points if p.get('deny_rule')]
if any(c['mode'] == 'detect' for c in cmds):
    built.append(f'{c2}-tuning')
for r in built:
    if f'"{r}"' not in text:
        errors.append(f'{r}: no detection in {det_file} raises it')
for p in points:
    for n in p.get('compensating', []):
        if n not in names:
            errors.append(f"{p['id']}: names compensating detection {n!r}, which does not exist")
if os.path.basename(det_file) not in auto['human_only']['files']:
    errors.append(f'{det_file}: is not in the human-only list, so a playbook could act on a fleet finding')

# (5) The CMP.
for phrase in ('ot-commands.yaml', 'fixed allow-list', 'fails closed', 'may never add a command'):
    if phrase not in cmp:
        errors.append(f'the CMP does not state the command inspection rule naming {phrase!r}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(cmds)} launch and recovery commands inspected on {c2} for {len(reg['roles'])} station roles, "
      f"{sum(c['mode'] == 'detect' for c in cmds)} under tuning, and {len(points)} inspection points with their failure dispositions")
