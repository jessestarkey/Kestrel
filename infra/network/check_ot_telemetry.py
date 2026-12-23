"""Check how the ground segment's telemetry reaches Splunk. DE-2.8.1 to DE-2.8.3.

The rules:
  (1) Collection is passive. Every input listens, and the sensors it reads never query a
      device. Every input names a Splunk source of DE-2.8 in the schema's index, and the
      normalized sourcetype is one of those sources' and has its parsing stanza.
  (2) Every format an input or a legacy system names has a parser in ot_normalize.py,
      and every station event and result maps to a schema event type and action.
  (3) Every protocol the sensors cannot decode is a control system application of the zone
      model, and CMP Section 11 records that it is not counted as coverage.
  (4) A legacy system's layout is complete and ordered, its codes and results map onto the
      schema, its connection state matches the OT device register, its format source is
      filed, and the intermediary in its audit path rides a conduit the zone model holds.
  (5) Every detection that reads the normalized records compares only the schema's fields,
      names only its event types and actions, writes nothing, and goes to the fleet
      watch. The detection content file exists, and each of its rules reads a joined
      record beside the OT ones. DE-1.7.2.

Run from the repository root: python infra/network/check_ot_telemetry.py [ot-telemetry.yaml] [detections-dir]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'ot-telemetry.yaml'), encoding='utf-8'))
import ot_normalize
sensors = load('infra', 'network', 'ot-sensors.yaml')
zones = load('infra', 'network', 'ot-zones.yaml')
otd = load('infra', 'identity', 'ot-devices.yaml')
sources = {s['id']: s for s in load('infra', 'splunk', 'sources.yaml')['sources']}
props = open(os.path.join(ROOT, 'infra', 'splunk', 'apps', 'kestrel_parsing', 'default', 'props.conf'), encoding='utf-8').read()
cmp_ = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
errors = []
sch = reg['schema']

# (1) Passive collection into DE-2.8's sources.
if sensors['settings'].get('smart_polling') != 'disabled':
    errors.append('the sensors could query devices, so their records are not passive telemetry')
for k, i in reg['inputs'].items():
    if i.get('passive') is not True:
        errors.append(f'{k}: every input listens, never polls a device')
    s = sources.get(i.get('splunk_source'))
    if not s or s.get('outcome') != 'DE-2.8' or s.get('index') != sch['index']:
        errors.append(f"{k}: its Splunk source {i.get('splunk_source')} is not a DE-2.8 source in the {sch['index']} index")
    if i.get('normalized_by') == 'ot_normalize.py' and i.get('format') not in ot_normalize.FORMATS:
        errors.append(f"{k}: format {i.get('format')} has no parser")
own = [s for s in sources.values() if s.get('outcome') == 'DE-2.8' and s.get('parser', {}).get('sourcetype') == sch['sourcetype']]
if not own:
    errors.append(f"no DE-2.8 source carries the {sch['sourcetype']} sourcetype")
if f"[{sch['sourcetype']}]" not in props:
    errors.append(f"the parsing app has no stanza for {sch['sourcetype']}")

# (2) Mappings.
for v in reg['station_events'].values():
    if v not in sch['event_types']:
        errors.append(f'station event maps to {v}, which is not a schema event type')
for v in reg['station_results'].values():
    if v not in sch['actions']:
        errors.append(f'station result maps to {v}, which is not a schema action')
if set(sch['resolve_by']) - {'hostname', 'mac'} or 'ip' in sch['resolve_by']:
    errors.append('a device is resolved by host name or hardware address only, never by address')

# (3) Undecodable protocols.
apps = zones['applications']['control_system']
for u in reg.get('undecodable') or []:
    if u['application'] not in apps:
        errors.append(f"{u['application']}: recorded as undecodable, but it is no control system application")
sec11 = re.search(r'^## 11\. .*?(?=^## |\Z)', cmp_, re.S | re.M)
sec11 = sec11.group(0) if sec11 else ''
if (reg.get('undecodable') and 'not counted as coverage' not in sec11):
    errors.append('CMP Section 11 must record that undecodable payloads are not counted as coverage')

# (4) Legacy systems.
classes = {c['class']: c for c in otd['classes']}
conduits = {c['id']: c for c in zones['conduits']}
for k, l in (reg.get('legacy') or {}).items():
    if l.get('format') not in ot_normalize.FORMATS:
        errors.append(f"{k}: format {l.get('format')} has no parser")
    cols = list(l['columns'].values())
    if cols[0][0] != 0 or any(a[1] != b[0] for a, b in zip(cols, cols[1:])) or cols[-1][1] is not None:
        errors.append(f'{k}: its columns must start at 0 and run on without gaps to the end of the line')
    for need in ('time', 'host', 'code', 'result'):
        if need not in l['columns']:
            errors.append(f'{k}: its layout has no {need} column')
    if set(l['codes'].values()) - set(sch['event_types']) or set(l['results'].values()) - set(sch['actions']):
        errors.append(f'{k}: a code or result maps outside the schema')
    cls = next((c for c in classes.values() if c.get('zone') == k), None)
    if cls is None or bool(cls.get('connected', True)) != bool(l.get('connected')):
        errors.append(f'{k}: its connection state differs from the OT device register')
    if not os.path.exists(os.path.join(ROOT, l.get('source', ''))):
        errors.append(f"{k}: its format source {l.get('source')} is not filed")
    via = re.findall(r'conduit (C\d+)', l.get('intermediary', ''))
    if not via or any(c not in conduits for c in via):
        errors.append(f'{k}: the intermediary in its audit path must ride a conduit the zone model holds')

# (5) Detection content over the normalized records.
dc = reg.get('detection_content') or {}
DET = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'infra', 'splunk', 'detections')
fields = set(sch['required']) | set(sch['optional']) | {'index', 'sourcetype', 'earliest', 'latest'}
WRITES = re.compile(r'\|\s*(collect|outputlookup|sendalert|sendemail|delete|outputcsv)\b')
reads = {}
for f in sorted(glob.glob(os.path.join(DET, '*.yaml'))):
    for d in yaml.safe_load(open(f, encoding='utf-8'))['detections']:
        if f'sourcetype="{sch["sourcetype"]}"' in d['search']:
            reads.setdefault(os.path.basename(f), []).append(d)
for fname, ds in reads.items():
    for d in ds:
        q = ' '.join(d['search'].split())
        for seg in re.findall(r'index=ot sourcetype="kestrel:ot:event"([^|\]]*)', q):
            for name in re.findall(r'(\w+)\s*(?:!=|=|\s+IN\s*\()', seg):
                if name not in fields:
                    errors.append(f"{d['name']}: compares {name}, which is not a schema field")
        for v in re.findall(r'event_type(?:!=|=)"([^"]+)"', q) + [x for g in re.findall(r'event_type IN \(([^)]*)\)', q) for x in re.findall(r'"([^"]+)"', g)]:
            if v not in sch['event_types']:
                errors.append(f"{d['name']}: names event type {v}, which the schema lacks")
        for v in re.findall(r'\baction(?:!=|=)"([^"]+)"', q) + [x for g in re.findall(r'\baction IN \(([^)]*)\)', q) for x in re.findall(r'"([^"]+)"', g)]:
            if v not in sch['actions']:
                errors.append(f"{d['name']}: names action {v}, which the schema lacks")
        if WRITES.search(q):
            errors.append(f"{d['name']}: writes records, but OT detection content is read-only")
        if d.get('queue') != dc.get('queue') and fname == dc.get('file'):
            errors.append(f"{d['name']}: goes to {d.get('queue')}, not the fleet watch")
own = reads.get(dc.get('file')) if dc else None
if not own:
    errors.append(f"the detection content file {dc.get('file')} holds no rule over the normalized records")
for d in own or []:
    if not any(j in d['search'] for j in dc.get('joins') or []):
        errors.append(f"{d['name']}: reads no identity, network, or finding record beside the OT ones")
if 'OT anomaly content' not in sec11:
    errors.append('CMP Section 11 must describe the OT anomaly content')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(reg['inputs'])} passive inputs onto {sch['sourcetype']}, {len(ot_normalize.FORMATS)} formats, "
      f"{len(reg.get('legacy') or {})} legacy layout, and {len(reg.get('undecodable') or [])} undecodable payloads recorded")
