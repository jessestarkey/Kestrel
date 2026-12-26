"""Check how the data lake's and the training zone's buckets protect their objects. RC-1.2.1
and RC-1.3.1, under SAR-2030-004.

The rules:
  (1) Every zone bucket the storage baseline defines has one entry, and the file names no
      other bucket.
  (2) Each entry names a system in the coverage baseline, and that system's segments
      include the zone's segment.
  (3) Each bucket keeps every version under compliance-mode S3 Object Lock, for at least
      as long as its system's policy keeps copies, up to a year.
  (4) Each bucket's ILM rule keeps at least two copies, one on each site's storage nodes.
  (5) The file says what a restore reads for a deleted object, a lost site, and a lost
      grid, and the Contingency Plan's Section 4 links it.

Run from the repository root: python infra/backup/check_object_store.py [object-store.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda p: yaml.safe_load(open(p, encoding='utf-8'))
reg = load(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'object-store.yaml'))
# The test points these at edited copies.
storage = load(os.environ.get('BACKUP_STORAGE') or os.path.join(ROOT, 'infra', 'storage', 'baselines.yaml'))
cp = open(os.environ.get('BACKUP_CP') or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read()
systems = {s['name']: s for s in load(os.path.join(HERE, 'coverage.yaml'))['systems']}
policies = load(os.path.join(HERE, 'policies.yaml'))['policies']
DAYS = {'daily': 1, 'weekly': 7, 'monthly': 31}
errors = []

zones = {z['bucket']: z['segment'] for z in (storage.get('on_premises_storage') or {}).get('zones') or []}
entries = reg.get('buckets') or []
names = [b.get('bucket') for b in entries]

# (1) One entry per zone bucket.
for b in sorted(set(zones) - set(names)):
    errors.append(f'(1) {b}: a data lake zone bucket with no protection entry')
for b in sorted({n for n in names if names.count(n) > 1}):
    errors.append(f'(1) {b}: listed more than once')
for b in sorted(set(names) - set(zones)):
    errors.append(f'(1) {b}: not a zone bucket in the storage baseline')

for b in entries:
    name = b.get('bucket')
    # (2) Its system.
    s = systems.get(b.get('system'))
    if not s:
        errors.append(f"(2) {name}: protects {b.get('system')!r}, which is not a system in the coverage baseline")
        continue
    segs = [x.strip() for x in str(s.get('segment', '')).split(',')]
    if name in zones and zones[name] not in segs:
        errors.append(f"(2) {name}: sits in {zones[name]}, which {s['name']} does not cover")
    # (3) The lock.
    lock = b.get('object_lock') or {}
    pol = policies.get(str(s['recovery_objective'])) or {}
    need = min(max([n * DAYS[u] for u, n in (pol.get('retention') or {}).items()] or [0]), 365)
    if lock.get('mode') != 'compliance' or b.get('versioning') is not True:
        errors.append(f'(3) {name}: keeps every version under compliance-mode S3 Object Lock')
    if int(lock.get('default_retention_days') or 0) < need:
        errors.append(f"(3) {name}: locks versions {lock.get('default_retention_days')} days, shorter than its {s['recovery_objective']} policy's {need}")
    if not str(b.get('why') or '').strip():
        errors.append(f'(3) {name}: states no reason for its retention')
    # (4) Two sites.
    ilm = b.get('ilm') or {}
    places = ' '.join(ilm.get('placement') or []).lower()
    if int(ilm.get('copies') or 0) < 2 or 'data center' not in places or 'alternate site' not in places:
        errors.append(f'(4) {name}: its ILM rule must keep a copy on each site')

# (5) Restores and the plan.
for k in ('deleted_or_overwritten', 'lost_site', 'lost_grid'):
    if not str((reg.get('restore') or {}).get(k) or '').strip():
        errors.append(f'(5) the file does not say what a restore reads for {k.replace("_", " ")}')
sec4 = re.search(r'^## 4\. .*?(?=^## )', cp, re.M | re.S)
if not sec4 or 'infra/backup/object-store.yaml' not in sec4.group(0):
    errors.append("(5) the Contingency Plan's Section 4 does not link the object store protection")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(entries)} zone buckets, each keeping every version under compliance-mode Object Lock for its policy '
      f'and a copy on each site')
