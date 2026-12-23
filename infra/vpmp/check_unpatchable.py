"""Check the compensating controls for assets that cannot be patched. DI-4.9.1 to DI-4.9.3.

The rules:
  (1) Every asset is a class the compensating control baseline applies to, its zone holds
      that class alone, and every conduit rule touching the zone belongs to a conduit
      the asset names. Each of those rules carries one application. DI-4.9.1.
  (2) An asset's connection state matches its conduits, its sensor coverage, and its
      telemetry. A disconnected asset's conduits are built disabled, and a connected one's
      are active, watched by a sensor, and covered by a risk acceptance.
  (3) The virtual patching rule set resets every severity but informational, pins every
      flaw to reset both ends, and each flaw names at least one threat ID from a filed
      source. The ground-segment root builds the profiles from this file and gives the
      group to the rules touching the zone. DI-4.9.2.
  (4) Monitoring is tighter than the fleet's on every measure. Each detection in the named
      file goes to the fleet watch at high or critical severity, runs at the register's
      interval, and names the asset's zone or every one of its conduit rules. DI-4.9.3.
  (5) The pattern's validation ran on a bench device of the station class, through the
      bench firewall, and records a passed result for each of the three controls.

Run from the repository root: python infra/vpmp/check_unpatchable.py [unpatchable.yaml] [detections.yaml]
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'unpatchable.yaml'), encoding='utf-8'))
zones = load('infra', 'network', 'ot-zones.yaml')
base = load('infra', 'network', 'ot-baselines.yaml')
sensors = load('infra', 'network', 'ot-sensors.yaml')
telemetry = load('infra', 'network', 'ot-telemetry.yaml')
otd = load('infra', 'identity', 'ot-devices.yaml')
det_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, reg['monitoring']['detections'])
dets = yaml.safe_load(open(det_path, encoding='utf-8'))['detections']
root = open(os.path.join(ROOT, 'infra', 'network', 'ground-segment', 'main.tf'), encoding='utf-8').read()
SEVERITIES = ['informational', 'low', 'medium', 'high', 'critical']
CONTROLS = {'segmentation', 'virtual-patching', 'monitoring'}
errors = []

applies = set(base['compensating']['applies_to'])
classes = {c['class']: c for c in base['classes']}
conduits = {c['id']: c for c in zones['conduits']}
watched = {z for s in sensors['sensors'] for z in s['watches']}


def touches(rule, zone):
    ends = []
    for k in ('from', 'to'):
        v = rule.get(k)
        ends += v if isinstance(v, list) else [v]
    return zone in ends


for a in reg['assets']:
    i, z = a['id'], a.get('zone')
    # (1)
    if a.get('class') not in applies or classes.get(a.get('class'), {}).get('kind') != 'compensating':
        errors.append(f"{i}: {a.get('class')} is not a class the compensating control baseline applies to")
    zone = zones['zones'].get(z)
    if not zone:
        errors.append(f'{i}: zone {z} is not in the zone model')
        continue
    others = [c['class'] for c in otd['classes'] if c.get('zone') == z and c['class'] != a['class']]
    if reg['segmentation']['zone_holds_one_class'] and others:
        errors.append(f'{i}: zone {z} also holds {others}')
    for cid, c in conduits.items():
        for r in c['rules']:
            if touches(r, z) and cid not in a.get('conduits', []):
                errors.append(f"{i}: rule {r['name']} touches its zone through {cid}, which it does not name")
    for cid in a.get('conduits', []):
        c = conduits.get(cid)
        if not c:
            errors.append(f'{i}: conduit {cid} is not in the zone model')
            continue
        for r in c['rules']:
            if not touches(r, z):
                errors.append(f"{i}: {cid} rule {r['name']} does not reach its zone")
            if len(r.get('applications', [])) != reg['segmentation']['applications_per_rule']:
                errors.append(f"{i}: {cid} rule {r['name']} carries more than one application")
    # (2)
    active = {conduits[c].get('active', True) for c in a.get('conduits', []) if c in conduits}
    legacy = (telemetry.get('legacy') or {}).get(z, {})
    if a.get('connected'):
        if active != {True}:
            errors.append(f'{i}: a connected asset needs its conduits active')
        if z not in watched:
            errors.append(f'{i}: a connected asset needs a sensor watching its zone')
        if not str(a.get('risk_acceptance', '')).startswith('RA-'):
            errors.append(f'{i}: a connected asset needs a risk acceptance under VPMP Section 5')
    else:
        if active != {False}:
            errors.append(f'{i}: a disconnected asset keeps its conduits disabled')
        if zone.get('reserved') is not True:
            errors.append(f'{i}: a disconnected asset keeps its zone reserved')
    if legacy and legacy.get('connected') != bool(a.get('connected')):
        errors.append(f'{i}: its telemetry says connected {legacy.get("connected")}')
    # (3)
    if not a.get('flaws'):
        errors.append(f'{i}: an unpatchable asset names the flaws it carries')
    for f in a.get('flaws') or []:
        if not f.get('threat_ids') or not all(isinstance(t, int) for t in f['threat_ids']):
            errors.append(f"{i}: flaw {f.get('id')} names no threat ID to pin")
    if not os.path.exists(os.path.join(ROOT, a.get('flaws_source', ''))):
        errors.append(f'{i}: its flaws source is not filed')

# (3) The rule set and the root.
vp = reg['virtual_patching']
blocked = {s for r in vp['rules'] if r['action'] in ('reset-both', 'drop', 'block-ip') for s in r['severity']}
if blocked != set(SEVERITIES) - {'informational'}:
    errors.append(f'the virtual patching rule set must block every severity from low up, not {sorted(blocked)}')
if {s for r in vp['rules'] for s in r['severity']} != set(SEVERITIES):
    errors.append('the virtual patching rule set must name every severity')
if vp.get('pinned_action') != 'reset-both':
    errors.append('a pinned flaw resets both ends')
for need in ('vpmp/unpatchable.yaml', 'panos_security_profile_group" "virtual_patch', 'local.up_zones', 'threat_exception = [for t in local.pinned'):
    if need not in root:
        errors.append(f'the ground-segment root does not build the virtual patches ({need})')

# (4) Monitoring.
m = reg['monitoring']
fl, up = m['fleet'], m['unpatchable']
if not set(fl['threat_severities']) < set(up['threat_severities']):
    errors.append('an unpatchable asset raises more threat severities than the fleet')
if up['guardian_alerts'] != 'all' or fl['guardian_alerts'] == 'all':
    errors.append('an unpatchable asset raises every sensor alert, the fleet only the learned ones')
if not up['search_minutes'] < fl['search_minutes']:
    errors.append('an unpatchable asset is searched more often than the fleet')
if not dets:
    errors.append('no detection watches the unpatchable assets')
for d in dets:
    n = d.get('name')
    if d.get('queue') != m['queue'] or d.get('severity') not in ('high', 'critical'):
        errors.append(f'{n}: goes to {m["queue"]} at high or critical severity')
    if d.get('schedule') != f"*/{up['search_minutes']} * * * *" or d.get('earliest') != f"-{up['search_minutes']}m":
        errors.append(f'{n}: runs every {up["search_minutes"]} minutes over the same span')
    for a in reg['assets']:
        rules = [r['name'] for c in a['conduits'] for r in conduits.get(c, {}).get('rules', [])]
        if f'"{a["zone"]}"' not in d['search'] and not all(f'"{r}"' in d['search'] for r in rules):
            errors.append(f"{n}: names neither {a['id']}'s zone nor all its conduit rules")
    if 'pan:threat' in d['search'] and set(up['threat_severities']) == set(SEVERITIES) and 'severity IN' in d['search']:
        errors.append(f'{n}: filters threat severities, while the register raises every one')

# (5) Validation.
v = reg['validation']
bench = {x['id']: x['class'] for x in otd['devices']}
if bench.get(v.get('device')) != 'Ground control stations':
    errors.append(f"validation device {v.get('device')} is not a bench station")
if bench.get(v.get('firewall')) != 'Ground segment firewall':
    errors.append(f"validation firewall {v.get('firewall')} is not the bench firewall")
done = {c['control']: c.get('result') for c in v.get('controls') or []}
if set(done) != CONTROLS or any(r != 'passed' for r in done.values()):
    errors.append(f'the validation records a passed result for each of {sorted(CONTROLS)}')
if not os.path.exists(os.path.join(ROOT, v.get('record', ''))):
    errors.append('the validation record is not filed')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(reg['assets'])} unpatchable asset held to its own zone, {sum(len(a['flaws']) for a in reg['assets'])} pinned flaws, "
      f"{len(dets)} tighter detections, and a validated pattern")
