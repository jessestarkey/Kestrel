"""Check recovery and return-to-operations validation. RS-3.6.1 and RS-3.6.2, under IRP
Section 5 and the Contingency Plan's Section 3.

The rules:
  (1) The gate. The incident lead decides it and records it before restoration begins,
      both rules are stated, every source kind says how it is scanned, and a missing clean
      source means a rebuild. The CP's known-state checks wait for the gate.
  (2) Depth. Every system in the backup coverage baseline whose deepest copy is shallower
      than the plausible dwell time is listed with its answer, and nothing listed is
      deep enough already or missing from the baseline.
  (3) The watch. It lasts 30 days, as the SIP's tailoring says, through a playbook that
      exists, with detections that exist, and it ends only on a recorded decision.
  (4) The IRP. Section 5 describes the gate and the watch.

Run from the repository root: python infra/response/check_recovery.py [register] [irp] [cp]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
args = sys.argv[1:] + [None] * 3
REG = yaml.safe_load(open(args[0] or os.path.join(HERE, 'recovery.yaml'), encoding='utf-8'))
IRP = open(args[1] or os.path.join(WIKI, 'Incident-Response-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
CP = open(args[2] or os.path.join(WIKI, 'Contingency-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


COVERAGE = y('infra', 'backup', 'coverage.yaml')
PB = {p['id']: p for p in y('infra', 'splunk', 'playbooks.yaml')['playbooks']}
DETS = {d['name'] for p in glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'detections', '*.yaml'))
        for d in yaml.safe_load(open(p, encoding='utf-8'))['detections']}
SIP = open(os.path.join(ROOT, 'tools', 'sip', 'selections.py'), encoding='utf-8').read()
errors = []


def depth_days(text):
    s = str(text).lower()
    if any(k in s for k in ('life of', 'every committed', 'every model version', 'every signed release', 'every fielded')):
        return 10 ** 6
    return max([int(n) * {'day': 1, 'month': 30, 'year': 365}[u] for n, u in re.findall(r'(\d+)\s*(day|month|year)', s)] or [0])


# (1) The gate.
g = REG.get('gate') or {}
if g.get('decided_by') != 'The incident lead' or 'before' not in str(g.get('recorded_on')):
    errors.append('gate: the incident lead decides, on the record, before restoration begins')
rules = ' '.join(g.get('rules') or [])
if 'before the earliest confirmed adversary activity' not in rules or 'scan' not in rules:
    errors.append('gate: a source must predate the earliest activity and pass the indicator scan')
if not isinstance(g.get('margin_hours'), int) or g['margin_hours'] < 1:
    errors.append('gate: needs a margin for uncertainty in the earliest activity')
for k, s in (g.get('sources') or {}).items():
    if not s.get('scan'):
        errors.append(f'gate source {k}: says how it is scanned')
if 'Rebuild' not in str(g.get('no_clean_source')):
    errors.append('gate: with no clean source, the system is rebuilt')
cp3 = re.search(r'^## 3\. .*?(?=^## |\Z)', CP, re.S | re.M)
cp3 = cp3.group(0) if cp3 else ''
if 'clean-state gate' not in cp3:
    errors.append("the CP's Section 3 must make restoration wait for the IRP's clean-state gate")

# (2) Depth.
d = REG.get('dwell') or {}
plausible = d.get('plausible_days', 0)
if plausible < 90:
    errors.append('dwell: the plausible dwell time must be at least 90 days')
listed = {s['system']: s for s in d.get('shallow') or []}
systems = {s['name']: s for s in COVERAGE['systems']}
for n, s in systems.items():
    shallow = depth_days(s.get('retention')) < plausible
    if shallow and n not in listed:
        errors.append(f'{n}: keeps copies shallower than {plausible} days, so it needs its answer under dwell')
    if not shallow and n in listed:
        errors.append(f'{n}: is listed as shallow, but keeps copies {plausible} days or longer')
for n in sorted(set(listed) - set(systems)):
    errors.append(f'{n}: is not in the backup coverage baseline')
for n, s in listed.items():
    if not s.get('answer'):
        errors.append(f'{n}: needs its answer')

# (3) The watch.
w = REG.get('watch') or {}
if w.get('days') != 30 or not re.search(r"'RS-3\.6'.*?closely for 30 days", SIP, re.S):
    errors.append("watch: lasts the 30 days the SIP's tailoring sets")
if 'recovery-watch' not in (PB.get(w.get('playbook')) or {}).get('steps', []):
    errors.append('watch: its playbook must exist and take the recovery-watch step')
for det in w.get('detections') or []:
    if det not in DETS:
        errors.append(f'watch: no detection is named {det}')
if len(w.get('detections') or []) < 2:
    errors.append('watch: needs a detection for activity and one for a lapsed watch')
if 'records the decision' not in str(w.get('stand_down')) or 'reopens the original incident' not in str(w.get('reinfection')):
    errors.append('watch: ends only on a recorded decision, and a return reopens the original incident')
if not os.path.isfile(os.path.join(ROOT, str(w.get('durable_indicators_to')))):
    errors.append('watch: durable indicators go through the indicator vetting tool, which must exist')

# (4) The IRP.
for need in ('**Returning to service.**', 'Traces to RS-3.6.1 and RS-3.6.2', 'clean-state gate', '30-day watch'):
    if need not in IRP:
        errors.append(f'IRP Section 5 must hold {need!r}')

if errors:
    sys.exit('Recovery check failed:\n  ' + '\n  '.join(errors))
print(f"Recovery: the gate scans {len(g['sources'])} source kinds, {len(listed)} shallow systems answered against "
      f"{plausible} days of dwell, and a {w['days']}-day watch with {len(w['detections'])} detections")
