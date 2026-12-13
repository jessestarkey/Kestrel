"""Check KESTREL's backup coverage baseline. RC-1.1.1.

The rules:
  (1) Every resource type the OpenTofu creates is covered by a system, rebuilt from
      code, or held as logs, and each type is listed once.
  (2) Every data center and alternate site segment is covered by a system or by
      another entry, and every segment a system names exists.
  (3) Every system carries a recovery objective and states why, and its objective is
      never slower than its landing zone segment's.
  (4) Every system's frequency is one the baseline defines, and runs at least as
      often as its objective's recovery point in the business impact analysis.
  (5) HSM key material never goes into Veeam, and the PKI entry names where it goes.
  (6) Every status is in-place, planned, or gap. A gap has an owner, a disposition of
      protect, accept, or retire, and a due date not yet passed. An in-place entry the
      code can show names the setting, and the file holds it.
  (7) The Contingency Plan's Section 1 points to this baseline.

Run from the repository root: python infra/backup/check.py [baseline]
"""
import datetime, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INFRA = os.path.join(ROOT, 'infra')
base = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'coverage.yaml'), encoding='utf-8'))
bia = yaml.safe_load(open(os.path.join(INFRA, 'inventory', 'business-impact.yaml'), encoding='utf-8'))
fw = yaml.safe_load(open(os.path.join(INFRA, 'inventory', 'tagging.yaml'), encoding='utf-8'))
segments = yaml.safe_load(open(os.path.join(INFRA, 'network', 'segments.yaml'), encoding='utf-8'))['segments']
# The test points BACKUP_CP at an edited copy of the Contingency Plan.
cp = open(os.environ.get('BACKUP_CP') or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read()
today = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
# The objectives in the tagging framework's order, fastest first.
ORDER = {k: i for i, k in enumerate(fw['tags']['recovery-objective']['allowed'])}
FLEET = 'Fleet operating sites'
errors = []
systems = base.get('systems') or []

# (1) Resource types.
created = set()
for f in glob.glob(os.path.join(INFRA, '**', '*.tf'), recursive=True):
    if '.terraform' not in f:
        created |= set(re.findall(r'^resource "(azurerm_[a-z0-9_]+)"', open(f, encoding='utf-8').read(), re.M))
listed = {}
for where, types in [(s['name'], s.get('resource_types') or []) for s in systems] + \
                    [('rebuilt from code', base.get('rebuilt_from_code') or []), ('logs', base.get('logs') or [])]:
    for t in types:
        if t in listed:
            errors.append(f'{t}: listed under both {listed[t]} and {where}')
        listed[t] = where
for t in sorted(created - set(listed)):
    errors.append(f'{t}: the OpenTofu creates it, but no system covers it and it is not rebuilt from code or logs')
for t in sorted(set(listed) - created):
    errors.append(f'{t}: listed under {listed[t]}, but the OpenTofu creates no such resource')

# (2) Segments.
site = {s['id'] for s in segments}
zones = set(fw['segment_recovery'])
named = set()
for s in systems:
    for seg in [x.strip() for x in str(s.get('segment', '')).split(',')]:
        if seg not in site | zones | {FLEET}:
            errors.append(f"{s['name']}: segment {seg!r} is not a landing zone, data center, or alternate site segment")
        named.add(seg)
covered = named | set(base.get('covered_elsewhere') or {})
for seg in sorted(site - covered):
    errors.append(f'{seg}: no system covers it, and no entry says what covers it')
for seg in sorted(set(base.get('covered_elsewhere') or {}) - site):
    errors.append(f'{seg}: covered_elsewhere names a segment that does not exist')

# (3) Recovery objectives.
for s in systems:
    objective = s.get('recovery_objective')
    if objective not in ORDER:
        errors.append(f"{s['name']}: recovery objective {objective!r} is not one the tagging framework allows")
        continue
    if not str(s.get('why_objective') or '').strip():
        errors.append(f"{s['name']}: states no reason for its recovery objective")
    for seg in [x.strip() for x in str(s.get('segment', '')).split(',')]:
        floor = fw['segment_recovery'].get(seg)
        if floor and ORDER[objective] > ORDER[floor]:
            errors.append(f"{s['name']}: has objective {objective}, slower than its segment {seg}, which has {floor}")

# (4) Frequencies.
freq = base.get('frequencies') or {}
for s in systems:
    got = freq.get(s.get('frequency'))
    rpo = bia['objectives'].get(s.get('recovery_objective'), {}).get('rpo')
    if got is None:
        errors.append(f"{s['name']}: frequency {s.get('frequency')!r} is not one the baseline defines")
    elif rpo is not None and got > rpo:
        errors.append(f"{s['name']}: backed up {s['frequency']}, which cannot meet its objective's {rpo}-minute recovery point")
    if s.get('full') is not None and s['full'] not in freq:
        errors.append(f"{s['name']}: full backup {s['full']!r} is not a frequency the baseline defines")

# (5) HSM keys.
for s in systems:
    if 'HSM' in s['name'] and 'nShield' not in str(s.get('hsm_keys', '')):
        errors.append(f"{s['name']}: names no standby nShield for the HSM key material")
    m = str(s.get('mechanism', ''))
    for sentence in re.split(r'(?<=\.)\s+', m):
        if re.search(r'\bkey material\b|\bHSM key', sentence) and 'Veeam' in sentence and 'never into Veeam' not in sentence:
            errors.append(f"{s['name']}: sends HSM key material to Veeam")

# (6) Status.
for s in systems:
    st = s.get('status')
    if st not in ('in-place', 'planned', 'gap'):
        errors.append(f"{s['name']}: status {st!r} is not in-place, planned, or gap")
    if st == 'gap':
        g = s.get('gap') or {}
        if not g.get('owner') or g.get('disposition') not in ('protect', 'accept', 'retire') or not g.get('due'):
            errors.append(f"{s['name']}: a gap needs an owner, a disposition of protect, accept, or retire, and a due date")
        elif datetime.date.fromisoformat(str(g['due'])) < today:
            errors.append(f"{s['name']}: its gap was due {g['due']} and is still open")
    elif s.get('gap'):
        errors.append(f"{s['name']}: carries a gap but its status is {st}")
    v = s.get('verify')
    if v:
        path = os.path.join(ROOT, v['file'])
        text = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
        for h in v.get('has') or []:
            if h not in text:
                errors.append(f"{s['name']}: claims in-place, but {v['file']} does not hold {h!r}")
        if st != 'in-place':
            errors.append(f"{s['name']}: names a setting to verify but is not in-place")

# (7) The Contingency Plan.
sec1 = re.search(r'^## 1\. Essential Functions.*?(?=^## )', cp, re.M | re.S)
if not sec1 or 'blob/main/infra/backup/coverage.yaml)' not in sec1.group(0):
    errors.append("the Contingency Plan's Section 1 does not point to the coverage baseline")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
count = {k: sum(1 for s in systems if s['status'] == k) for k in ('in-place', 'planned', 'gap')}
print(f"{len(systems)} systems in the coverage baseline ({count['in-place']} in place, {count['planned']} planned, "
      f"{count['gap']} gap), {len(created)} resource types and {len(site)} site segments accounted for, "
      f"each frequency meeting its objective's recovery point")
