"""Check KESTREL's data service threat detection. DA-1.4.1 to DA-1.4.3.

The rules:
  (1) Every store in stores.yaml has one entry, and every entry names a real store.
  (2) Each entry is native, log-based, or both, or is watched elsewhere with the outcome
      that watches it. A native entry names a Defender plan this file lists and every
      spoke subscription enables. A log-based entry names Splunk detections that exist.
      Every data lake zone in the storage baselines is log-based and named by each
      StorageGRID detection.
  (3) Every store watched here names its data owner, who joins each investigation.
  (4) The thresholds are the same in this file, the DMP, the detections, and the baseline
      report.
  (5) The investigation workflow names who triages, that the data owner joins, the
      evidence collected, and when a finding escalates, and the IRP states it.

Run from the repository root: python infra/catalog/check_threat_detection.py [register]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SPLUNK = os.path.join(ROOT, 'infra', 'splunk')
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'threat-detection.yaml'), encoding='utf-8'))
stores = {s['id'] for s in yaml.safe_load(open(os.path.join(HERE, 'stores.yaml'), encoding='utf-8'))['stores']}
zones = [z['bucket'] for z in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'storage', 'baselines.yaml'), encoding='utf-8'))['on_premises_storage']['zones']]
defender = open(os.path.join(ROOT, 'infra', 'landing-zone', 'spoke', 'defender.tf'), encoding='utf-8').read()
dmp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Data-Management-Plan.md'), encoding='utf-8').read()
irp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read()
dets = {}
for p in glob.glob(os.path.join(SPLUNK, 'detections', '*.yaml')):
    for d in yaml.safe_load(open(p, encoding='utf-8'))['detections']:
        dets[d['name']] = d['search']
report = open(os.path.join(SPLUNK, 'reports', 'data-access.yaml'), encoding='utf-8').read()
errors = []
WORDS = {2: 'twice', 3: 'three times', 4: 'four times', 5: 'five times', 10: 'ten times', 20: 'twenty times'}
STORAGEGRID = ['Bulk read from a data lake zone', 'Data lake zone reached from a segment it does not admit',
               'Data lake zone reached by a new identity or segment', 'Data store detection gone quiet']

# (1) Coverage of the discovery scope.
entries = reg.get('stores') or []
named = [e.get('store') for e in entries]
for s in sorted(stores - set(named)):
    errors.append(f'{s}: a store in the discovery scope with no threat detection entry')
for s in sorted(set(named) - stores):
    errors.append(f'{s}: not a store in stores.yaml')
for s in sorted({s for s in named if named.count(s) > 1}):
    errors.append(f'{s}: listed more than once')

# (2) What watches each store.
m = re.search(r'for_each\s*=\s*toset\(\[([^\]]*)\]\)', defender.split('data_services', 1)[-1])
enabled = set(re.findall(r'"([A-Za-z]+)"', m.group(1))) if m else set()
plans = reg.get('defender_plans') or {}
for p in sorted(set(plans) - enabled):
    errors.append(f'{p}: a Defender plan the spoke subscriptions do not enable')
for e in entries:
    s, kinds = e.get('store'), set(e.get('detection') or [])
    if not kinds or kinds - {'native', 'log-based', 'elsewhere'} or ('elsewhere' in kinds and len(kinds) > 1):
        errors.append(f'{s}: detection must be native, log-based, both, or elsewhere alone')
    if 'elsewhere' in kinds and not re.search(r'\([A-Z]{2}-\d+(\.\d+)?\)', e.get('covered_by', '')):
        errors.append(f'{s}: watched elsewhere, but names no outcome that watches it')
    if 'native' in kinds and e.get('plan') not in plans:
        errors.append(f"{s}: native, but its plan {e.get('plan')!r} is not one the subscriptions enable")
    if 'log-based' in kinds:
        if not e.get('detections'):
            errors.append(f'{s}: log-based, but names no detection')
        for d in e.get('detections') or []:
            if d not in dets:
                errors.append(f'{s}: names the detection {d!r}, which does not exist')
    # (3) The data owner.
    if kinds & {'native', 'log-based'} and not e.get('data_owner'):
        errors.append(f'{s}: names no data owner to join its investigations')
by_store = {e.get('store'): e for e in entries}
for z in zones:
    e = by_store.get(z, {})
    if 'log-based' not in (e.get('detection') or []) or set(STORAGEGRID) - set(e.get('detections') or []):
        errors.append(f'{z}: a data lake zone must carry every StorageGRID access detection')

# (4) Thresholds.
t = reg.get('thresholds') or {}
n, days = t.get('volume_multiple'), t.get('baseline_days')
if WORDS.get(n) and f'more than {WORDS[n]} its usual daily volume' not in dmp:
    errors.append(f'the DMP does not state the {n} times volume threshold')
if f'average over the last {days} days' not in dmp or f'first {days} days' not in dmp:
    errors.append(f'the DMP does not state the {days} day baseline')
bulk = dets.get('Bulk read from a data lake zone', '')
if f'multiple > {n}' not in bulk or f'days_seen >= {days}' not in bulk:
    errors.append('the bulk read detection does not enforce the register' + chr(39) + 's thresholds')
if f'earliest: -{days}d@d' not in report:
    errors.append(f'the baseline report does not look back {days} days')

# (5) The investigation workflow.
inv = reg.get('investigation') or {}
if inv.get('joined_by') != 'data owner' or not inv.get('triaged_by') or len(inv.get('evidence') or []) < 3 or not inv.get('escalate_when'):
    errors.append('the investigation names who triages, that the data owner joins, the evidence, and when to escalate')
if '**Data service threat findings.**' not in irp or 'data owner joins the investigation' not in irp:
    errors.append('the IRP does not state the data service investigation workflow')
for w in inv.get('escalate_when') or []:
    if w.rstrip('.') not in irp.replace(', and the bucket policy admitted it', ' and the bucket policy admitted it'):
        errors.append(f'the IRP does not list the escalation trigger: {w}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(entries)} stores watched for threats, {sum('native' in e['detection'] for e in entries)} by Defender plans and "
      f"{sum('log-based' in e['detection'] for e in entries)} by Splunk detections, at {n} times a {days}-day baseline")
