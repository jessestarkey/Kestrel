"""Check how KESTREL watches its PNT signals for spoofing and jamming. NE-3.9.1 to NE-3.9.3.

The rules:
  (1) The records travel on a Splunk source in the ot index with the register's
      sourcetype, and the manufacturer's delivery that defines them is filed.
  (2) NE-3.9.1. Every indicator reads a low percentile when it alerts below and a high one
      when it alerts above. The profile report computes each, keeps profile_days, leaves
      out days with an unexplained finding, and writes the lookup the signal detection
      reads. The detection applies every margin and default exactly, falls back to the
      defaults below min_records, and raises the receiver's own flags.
  (3) NE-3.9.2. The divergence detection compares each GNSS solution with the bound the
      aircraft reports. The time detection applies each reference's tolerance, and the
      references exist in the time register and the zone model. The silence detection
      waits the register's minutes.
  (4) NE-3.9.3. Every detection the register names exists in its file, and every rule in
      that file is named. Each goes to the fleet watch, reads the ot index, and writes
      nothing, and no automated action is recorded.
  (5) Every bench case has a unique ID, runs on registered devices, and has a result that
      is a date or pending. The contingency case the register names exists.
  (6) CMP Section 11 describes the monitoring and that nothing commands a receiver.

Run from the repository root: python infra/network/check_pnt.py [pnt.yaml] [detections-dir] [reports-dir]
"""
import datetime, glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 3
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'pnt.yaml'), encoding='utf-8'))
DET = args[1] or os.path.join(ROOT, 'infra', 'splunk', 'detections')
REP = args[2] or os.path.join(ROOT, 'infra', 'splunk', 'reports')
sources = {s['id']: s for s in load('infra', 'splunk', 'sources.yaml')['sources']}
time_reg = load('infra', 'network', 'time.yaml')
zones = load('infra', 'network', 'ot-zones.yaml')
otd = load('infra', 'identity', 'ot-devices.yaml')
cmp_ = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
det_files = {os.path.basename(f): yaml.safe_load(open(f, encoding='utf-8'))['detections'] for f in sorted(glob.glob(os.path.join(DET, '*.yaml')))}
dets = {d['name']: d for ds in det_files.values() for d in ds}
reps = {r['name']: r for f in sorted(glob.glob(os.path.join(REP, '*.yaml'))) for r in yaml.safe_load(open(f, encoding='utf-8'))['reports']}
flat = lambda q: ' '.join(q.split())
WRITES = re.compile(r'\|\s*(collect|outputlookup|sendalert|sendemail|delete|outputcsv)\b')
errors = []

# (1) Source and delivery.
src = sources.get(reg['source'])
if not src or src.get('index') != 'ot' or src.get('parser', {}).get('sourcetype') != reg['sourcetype']:
    errors.append(f"source: {reg['source']} must be a Splunk source in the ot index with the sourcetype {reg['sourcetype']}")
if not os.path.isfile(os.path.join(ROOT, reg['delivery'])):
    errors.append(f"source: the delivery {reg['delivery']} is not filed")
st = f'sourcetype="{reg["sourcetype"]}"'

# (2) Signal profiling and indicators.
pf = reg['profile']
ids = [i['id'] for i in reg['indicators']]
for i in sorted({x for x in ids if ids.count(x) > 1}):
    errors.append(f'{i}: two indicators share the ID')
rep = reps.get(pf['report'])
sig = dets.get(reg['alerting']['detections'][0]['name'])
rq = flat(rep['search']) if rep else ''
sq = flat(sig['search']) if sig else ''
if not rep:
    errors.append(f"profile: the report {pf['report']} does not exist")
else:
    if f"outputlookup {pf['lookup']}" not in rq or rep.get('earliest') != f"-{pf['profile_days']}d@d":
        errors.append(f"profile: the report must keep {pf['profile_days']} days and write {pf['lookup']}")
    if 'NOT status_label="Closed - Explained"' not in rq or st not in rq:
        errors.append('profile: the report must read the PNT records and leave out days with an unexplained finding')
if not sig:
    errors.append('the signal detection does not exist')
elif f"lookup {pf['lookup']} tail_number" not in sq or f"profiled=if(records>={pf['min_records']}, 1, 0)" not in sq:
    errors.append(f"the signal detection must read {pf['lookup']} and fall back to the defaults below {pf['min_records']} records")
for i in reg['indicators']:
    want = {'<': 'p1', '>': 'p99'}.get(i['op'])
    if i['profile'] != want:
        errors.append(f"{i['id']}: an indicator alerting {i['op']} reads the {want} percentile, not {i['profile']}")
    col = f"{i['field']}_{i['profile']}"
    if f"perc{i['profile'][1:]}({i['field']}) AS {col}" not in rq:
        errors.append(f"{i['id']}: the profile report does not compute {col}")
    sign = '-' if i['op'] == '<' else '+'
    for need in (f"{i['id']}=if(profiled=1, {col}{sign}{i['margin']}, {i['default']})", f"if({i['field']}{i['op']}{i['id']}, \"{i['id']}\", null())"):
        if need not in sq:
            errors.append(f"{i['id']}: the signal detection does not apply {need}")
    if col not in sq.split('| eval profiled')[0]:
        errors.append(f"{i['id']}: the signal detection does not read {col} from the profile")
for f, v in reg['receiver_flags'].items():
    if f'{f}="{v}"' not in sq:
        errors.append(f'receiver flag {f}: the signal detection does not raise {v}')

# (3) Cross-source checks.
cs = reg['cross_source']
names = [d['name'] for d in reg['alerting']['detections']]
div = dets.get(names[1])
tim = dets.get(names[2])
sil = dets.get(names[3])
for d in cs['divergence']:
    if not div or f"if({d['field']}>{d['bound']}," not in flat(div['search']):
        errors.append(f"{d['field']}: the divergence detection must compare it with the reported {d['bound']}")
servers = {s['name'] for s in time_reg['servers']}
for t in cs['time']:
    if not tim or f"abs({t['field']})>{t['tolerance_us']}," not in flat(tim['search']):
        errors.append(f"{t['field']}: the time detection must apply {t['tolerance_us']} us")
    if 'SyncServer holdover reference' in t['reference']:
        if 'holdover time reference' not in zones['zones']['site-services']['holds']:
            errors.append(f"{t['field']}: the zone model places no holdover time reference in site services")
    elif t['reference'] not in servers:
        errors.append(f"{t['field']}: its reference {t['reference']} is no server in the time register")
if not sil or f"-{cs['silent_minutes']}m" not in flat(sil['search']):
    errors.append(f"the silence detection must wait {cs['silent_minutes']} minutes")

# (4) Alerting.
al = reg['alerting']
fname = os.path.basename(al['file'])
in_file = {d['name'] for d in det_files.get(fname, [])}
for n in names:
    d = dets.get(n)
    if n not in in_file:
        errors.append(f'{n}: not in {al["file"]}')
        continue
    q = flat(d['search'])
    if d.get('queue') != al['queue']:
        errors.append(f"{n}: goes to {d.get('queue')}, not the {al['queue']}")
    if 'index=ot' not in q or st not in q:
        errors.append(f'{n}: must read the PNT records in the ot index, where SOAR takes no action')
    if WRITES.search(q):
        errors.append(f'{n}: writes records, but a PNT alert takes no action')
for n in sorted(in_file - set(names)):
    errors.append(f'{n}: a rule in {fname} the register does not name')
if al.get('automated_action') != 'none':
    errors.append('alerting: no automated action may answer a PNT indicator')

# (5) Bench cases.
devices = {d['id'] for d in otd['devices']}
for d in reg['bench']['devices']:
    if d not in devices:
        errors.append(f'bench: {d} is not in the OT device register')
cids = [c['id'] for c in reg['bench']['cases']]
for c in reg['bench']['cases']:
    if not re.fullmatch(r'PNT-\d{2}', c['id']) or cids.count(c['id']) > 1:
        errors.append(f"{c['id']}: a bench case needs a unique PNT-NN ID")
    if c.get('result') != 'DATE-PENDING' and not isinstance(c.get('result'), datetime.date):
        errors.append(f"{c['id']}: its result is neither a date nor pending")
for c in re.findall(r'PNT-\d{2}', al.get('contingency', '')):
    if c not in cids:
        errors.append(f'alerting: the contingency case {c} does not exist')

# (6) The CMP.
sec11 = re.search(r'^## 11\. .*?(?=^## |\Z)', cmp_, re.S | re.M)
sec11 = sec11.group(0) if sec11 else ''
for need in ('PNT integrity monitoring', 'Nothing commands a receiver', 'NE-3.9.1 to NE-3.9.3'):
    if need not in sec11:
        errors.append(f'CMP Section 11 must carry "{need}"')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(ids)} profiled signal indicators, {len(cs['divergence'])} inertial and {len(cs['time'])} time comparisons, "
      f"{len(names)} detections, and {len(cids)} bench cases")
