"""Check the ground segment's passive sensors and fingerprints. DI-1.2.1 and DI-1.2.2.

The rules:
  (1) No sensor can query a device: Smart Polling is disabled, no endpoint agent runs, and
      capture ports hold no address. The security profile shows every learned-behavior
      alert the zone model watches.
  (2) Every sensor listens on a SPAN session or a tap, never inline, and every zone at
      every operating site is watched by that site's sensor, or is reserved and recorded
      as not watched. The bench sensor is built in Phase 2, and its management port is a
      registered device's port in the OT device register.
  (3) Every control system application has a decoder, built from a source that exists.
  (4) Every connected OT device class has a fingerprint for identity, type, and firmware.
      Identity always comes from the traffic, and an attribute from a record names how.
  (5) The sensors report every Guardian alert type the conduit detection reads, and the
      inventory schema has the ground segment device and aircraft types discovery feeds.
  (6) DI-1.2.4. The coverage detection the register names exists, reads the sensors'
      records, and leaves out exactly the reserved zones, so every live zone is checked.

Run from the repository root: python infra/network/check_ot_sensors.py [ot-sensors.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'ot-sensors.yaml'), encoding='utf-8'))
zones = load('infra', 'network', 'ot-zones.yaml')
otd = load('infra', 'identity', 'ot-devices.yaml')
schema = load('infra', 'inventory', 'assets-schema.yaml')
errors = []

# (1) Passive only.
s = reg['settings']
if s.get('smart_polling') != 'disabled' or s.get('arc_agents') != 'none' or s.get('capture_ports_addressed') is not False:
    errors.append('a sensor could query devices: Smart Polling must be disabled, no Arc agent may run, and capture ports hold no address')
if s.get('security_profile') not in ('HIGH', 'PARANOID'):
    errors.append('the security profile must be HIGH or PARANOID, or the learned-behavior alerts are hidden')

# (2) Placement and coverage.
sites = {x['id'] for x in zones['sites']}
live = [z for z, v in zones['zones'].items() if not v.get('reserved')]
nw = reg.get('not_watched') or {}
for z in nw:
    if not zones['zones'].get(z, {}).get('reserved'):
        errors.append(f'{z}: only a reserved zone may go unwatched')
for x in reg['sensors']:
    if x.get('placement') not in ('span', 'tap'):
        errors.append(f"{x['id']}: listens {x.get('placement')!r}, but a sensor must listen on a SPAN session or a tap")
    if x['site'] not in sites | {'bench'}:
        errors.append(f"{x['id']}: sits at {x['site']}, which is neither an operating site nor the bench")
    for z in x['watches']:
        if z not in zones['zones']:
            errors.append(f"{x['id']}: watches {z}, which the zone model lacks")
for site in sorted(sites):
    watched = {z for x in reg['sensors'] if x['site'] == site for z in x['watches']}
    for z in live:
        if z not in watched and z not in nw:
            errors.append(f'{site}: zone {z} is watched by no sensor')
bench = [x for x in reg['sensors'] if x['site'] == 'bench']
ports = {d['switch_port']: d for d in otd['devices']}
if not bench or bench[0].get('phase') != 2:
    errors.append('the spares bench needs its sensor in Phase 2')
elif ports.get(bench[0].get('management'), {}).get('class') != 'Operating site services':
    errors.append(f"{bench[0]['id']}: its management port is no registered site services device's port in the OT device register")

# (3) Decoders.
dec = {d['application']: d for d in reg['decoders']['scripted']}
for app in zones['applications']['control_system']:
    if app not in dec:
        errors.append(f'{app}: no decoder lets the sensors read it')
for d in dec.values():
    src = d.get('source', '')
    if src.startswith('evidence/') and not os.path.exists(os.path.join(ROOT, src)):
        errors.append(f"{d['application']}: its decoder's source {src} is not filed")

# (4) Fingerprints.
fp = reg['fingerprints']
for c in otd['classes']:
    if c.get('excluded') or c.get('connected') is False:
        continue
    f = fp.get(c['class'])
    if not f:
        errors.append(f"{c['class']}: no fingerprint for a connected OT device class")
        continue
    for a in ('identity', 'type', 'firmware'):
        v = f.get(a) or {}
        if v.get('from') not in ('passive', 'record') or not v.get('how'):
            errors.append(f"{c['class']}: its {a} comes from neither the traffic nor a named record")
    if (f.get('identity') or {}).get('from') != 'passive':
        errors.append(f"{c['class']}: its identity must come from the traffic, or discovery cannot find it")
for k in set(fp) - {c['class'] for c in otd['classes']}:
    errors.append(f'{k}: a fingerprint for a class the OT device register lacks')

# (5) Alerts and the inventory.
for a in zones['monitoring']['guardian_alerts']:
    if a not in reg['alerts']:
        errors.append(f'{a}: the conduit detection reads it, but the sensors do not report it')
types = schema['object_types']
if 'Guardian' not in str(types.get('Ground segment device', {}).get('source')):
    errors.append('the inventory schema has no Ground segment device type fed by the Guardian sensors')
if 'tail number' not in str(types.get('Aircraft', {}).get('key')):
    errors.append('the inventory schema has no Aircraft type keyed by tail number')

# (6) Coverage validation.
cov = reg['coverage']
det_path = os.path.join(ROOT, cov.get('detection_file', ''))
dets = yaml.safe_load(open(det_path, encoding='utf-8'))['detections'] if os.path.isfile(det_path) else []
det = next((d for d in dets if d['name'] == cov.get('detection')), None)
if not det:
    errors.append('coverage: the detection the register names does not exist')
else:
    q = det['search']
    reserved = {z for z, v in zones['zones'].items() if v.get('reserved')}
    left_out = set(re.findall(r'NOT segment="\*-([a-z-]+)"', q))
    if 'index=ot' not in q or left_out != reserved:
        errors.append(f'coverage: the detection must read index=ot and leave out exactly the reserved zones {sorted(reserved)}, not {sorted(left_out)}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(reg['sensors'])} passive sensors watching every live zone at {len(sites)} sites and the bench, "
      f"{len(dec)} decoders, and fingerprints for {len(fp)} device classes")
