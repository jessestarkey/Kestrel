"""Check how the fleet's configuration is captured and compared. DI-4.7.1 and DI-4.7.2.

The rules:
  (1) Every connected class in the OT device register has an entry, and every entry is a
      connected class. Each attribute is one the comparison knows.
  (2) Capture is read-only. The sensors never query a device, an attribute captured
      passively is one the sensors fingerprint from the traffic, and an attribute the
      sensors take from a record is captured by the window export instead. The export
      rides the zone model's maintenance window, and its source is filed.
  (3) A class with settings names them, and only a class whose export carries settings
      does. A class whose firmware is captured has an approved version, or its model is
      not yet fixed.
  (4) Findings are written onto the OT schema as one of its event types, carrying the
      expected and observed fields the schema holds. Nothing is changed automatically.
  (5) The detections file holds a rule raising drift and one raising a device not read,
      each over the findings' event type, on the fleet watch, and never writing records.

Run from the repository root: python infra/network/check_ot_drift.py [ot-drift.yaml] [detections.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'ot-drift.yaml'), encoding='utf-8'))
det_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, reg['findings']['detections'])
dets = yaml.safe_load(open(det_path, encoding='utf-8'))['detections']
sensors = load('infra', 'network', 'ot-sensors.yaml')
base = load('infra', 'network', 'ot-baselines.yaml')
zones = load('infra', 'network', 'ot-zones.yaml')
otd = load('infra', 'identity', 'ot-devices.yaml')
tel = load('infra', 'network', 'ot-telemetry.yaml')
ATTRS = {'firmware', 'protocols', 'model_package', 'settings'}
WRITES = re.compile(r'\|\s*(collect|outputlookup|sendalert|sendemail|delete|outputcsv)\b')
errors = []

# (1)
connected = {c['class'] for c in otd['classes'] if not c.get('excluded') and c.get('connected') is not False}
if set(reg['classes']) != connected:
    errors.append(f"the drift classes must be the connected OT classes: missing {sorted(connected - set(reg['classes']))}, extra {sorted(set(reg['classes']) - connected)}")
for cls, e in reg['classes'].items():
    for a in (e.get('passive') or []) + (e.get('window_export') or []):
        if a not in ATTRS:
            errors.append(f'{cls}: {a} is not an attribute the comparison knows')

# (2)
if sensors['settings'].get('smart_polling') != 'disabled' or sensors['settings'].get('arc_agents') != 'none':
    errors.append('the sensors would query or install on a device, so capture is not read-only')
fp = sensors['fingerprints']
for cls, e in reg['classes'].items():
    how = (fp.get(cls) or {}).get('firmware', {}).get('from')
    if 'firmware' in (e.get('passive') or []) and how != 'passive':
        errors.append(f'{cls}: its firmware is not read from the traffic, so it cannot be captured passively')
    if how == 'record' and 'firmware' not in (e.get('window_export') or []) and not e.get('note'):
        errors.append(f'{cls}: the sensors take its firmware from a record, so the window export must capture it')
    if 'protocols' not in (e.get('passive') or []):
        errors.append(f'{cls}: every class has its protocols captured from the traffic')
w = reg['capture']['window_export']
if w.get('window') not in (zones.get('schedules') or {}):
    errors.append(f"the window export rides {w.get('window')}, which the zone model does not define")
if not os.path.exists(os.path.join(ROOT, reg['capture'].get('exports_source', ''))):
    errors.append('the manufacturers\' export formats are not filed')
if not reg['capture']['passive'].get('max_age_hours') or not w.get('max_age_days') or w['max_age_days'] < 7:
    errors.append('each path has an age limit, and the export limit spans a weekly window')

# (3)
models = {m['class']: str(m['approved']) for m in base['firmware']['models']}
for cls, e in reg['classes'].items():
    has = 'settings' in (e.get('window_export') or [])
    if has != bool(e.get('settings')):
        errors.append(f'{cls}: settings are named exactly when its export carries them')
    if 'firmware' in (e.get('passive') or []) + (e.get('window_export') or []) and cls not in models:
        errors.append(f'{cls}: its firmware is captured, but the baselines name no approved version')

# (4)
sch = tel['schema']
f = reg['findings']
if f.get('event_type') not in sch['event_types']:
    errors.append(f"findings are written as {f.get('event_type')}, which the OT schema lacks")
for k in ('expected', 'observed'):
    if k not in sch['optional']:
        errors.append(f'the OT schema has no {k} field for a finding')
if f.get('automatic_remediation') is not False:
    errors.append('nothing changes fleet equipment automatically')
if not any(i.get('normalized_by') == f.get('written_by') for i in tel['inputs'].values()):
    errors.append(f"no telemetry input carries {f.get('written_by')}'s findings")

# (5)
kinds = {'drift': False, 'unread': False}
for d in dets:
    q = ' '.join(d['search'].split())
    if f'event_type="{f["event_type"]}"' not in q or d.get('queue') != f['queue'] or WRITES.search(q):
        errors.append(f"{d['name']}: reads the findings, goes to {f['queue']}, and writes nothing")
    if 'NOT signature="capture.*"' in q:
        kinds['drift'] = True
    elif 'signature="capture.*"' in q:
        kinds['unread'] = True
for k, v in kinds.items():
    if not v:
        errors.append(f'no detection raises the {k} findings')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(reg['classes'])} fleet classes captured read-only and compared with their baselines, "
      f"with {len(dets)} detections on the fleet watch and no automatic change")
