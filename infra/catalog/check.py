"""Check KESTREL's discovery scope and label set. DA-1.1.1.

The rules:
  (1) The label set's rows are exactly CCSD Section 2's rows, and the DMP's retention
      schedule covers the same rows. Every row names its CUI categories and a default
      dissemination control the label set allows.
  (2) Every CCSD row is held by at least one store, and every store's rows exist.
  (3) Every store names how discovery reads it. A content store names its OpenMetadata
      connector and a read-only identity. A store read by content or by object labels
      names a connector or says how its labels are read.
  (4) Every data lake zone in the storage baselines is a store, read by the catalog-scan
      group, and that group holds read access alone in the zone's bucket policy.
  (5) Every cloud storage and database service in the storage baselines, and every store
      in the customer-managed key register, is a store or an exclusion. A store's rows
      include every row its key register entry protects.
  (6) Every store is in-place or planned. A planned store names its phase and what it
      waits on. A content store stays report-only until it names who tuned it.
  (7) Every exclusion gives its reason and what covers it instead.
  (8) render.py's workflows match this file.

Run from the repository root: python infra/catalog/check.py [stores]
"""
import json, os, re, subprocess, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'stores.yaml'), encoding='utf-8'))
# The test points CATALOG_LABELS at an edited copy of the label set.
labels = yaml.safe_load(open(os.environ.get('CATALOG_LABELS') or os.path.join(HERE, 'labels.yaml'), encoding='utf-8'))
ccsd = open(os.path.join(ROOT, 'docs', '02-ccsd.md'), encoding='utf-8').read()
dmp = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'dmp', 'dmp.yaml'), encoding='utf-8'))
base = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'storage', 'baselines.yaml'), encoding='utf-8'))
cmk = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'crypto', 'keys', 'cmk-register.yaml'), encoding='utf-8'))
errors = []
stores = reg.get('stores') or []
excluded = {x['id']: x for x in reg.get('excluded') or []}
by_id = {s['id']: s for s in stores}
METHODS = {'content', 'object-label', 'store'}
CONNECTORS = {'Datalake', 'Postgres', 'AzureSQL'}

# (1) The label set against the CCSD and the DMP.
sec2 = re.search(r'^## 2\. .*?(?=^## )', ccsd, re.M | re.S)
rows = {int(n) for n in re.findall(r'^\| (\d+) \| ', sec2.group(0) if sec2 else '', re.M)}
if not rows:
    errors.append('CCSD Section 2 lists no information types')
lrows = {int(k) for k in (labels.get('rows') or {})}
if lrows != rows:
    errors.append(f'the label set has rows {sorted(lrows ^ rows)} that CCSD Section 2 does not, or lacks them')
if {r['row'] for r in dmp['retention']} != rows:
    errors.append("the DMP's retention schedule and CCSD Section 2 list different rows")
allowed = set(labels['keys']['kestrel-dissemination']['values'])
for n, r in (labels.get('rows') or {}).items():
    if not r.get('categories'):
        errors.append(f'row {n}: names no CUI category')
    if r.get('dissemination') not in allowed and r.get('dissemination') != 'As its source record':
        errors.append(f"row {n}: dissemination {r.get('dissemination')!r} is not a control the label set allows")
for k, v in (labels.get('keys') or {}).items():
    if not v.get('attribute') or 'required' not in v:
        errors.append(f'{k}: a label key names its DMP attribute and whether it is required')

# (2) Every row is held somewhere.
held = set()
for s in stores:
    bad = set(s.get('rows') or []) - rows
    if bad or not s.get('rows'):
        errors.append(f"{s['id']}: holds rows {sorted(bad) or 'none'} that CCSD Section 2 does not list")
    held |= set(s.get('rows') or [])
for n in sorted(rows - held):
    errors.append(f'row {n}: no store in the register holds it, so discovery never looks for it')

# (3) How each store is read.
for s in stores:
    m = set(s.get('methods') or [])
    if not m or m - METHODS:
        errors.append(f"{s['id']}: methods must be among {sorted(METHODS)}")
    if 'content' in m:
        if s.get('connector') not in CONNECTORS:
            errors.append(f"{s['id']}: a content store names its OpenMetadata connector")
        if (s.get('identity') or {}).get('access') != 'read':
            errors.append(f"{s['id']}: discovery reads a store with a read-only identity")
    if m & {'object-label', 'store'} and 'content' not in m and not (s.get('connector') or s.get('note')):
        errors.append(f"{s['id']}: says how its labels are read")

# (4) The data lake zones.
zones = base['on_premises_storage']['zones']
read_only = set(base['on_premises_storage']['access']['read'])
for z in zones:
    s = by_id.get(z['bucket'])
    if not s:
        errors.append(f"{z['bucket']}: a data lake zone missing from the discovery scope")
        continue
    p = (s.get('identity') or {}).get('principal')
    grant = next((g for g in z['grants'] if g['principal'] == p), None)
    if p != 'catalog-scan' or not grant or grant['access'] != 'read':
        errors.append(f"{z['bucket']}: discovery reads the zone as catalog-scan, which its bucket policy admits with read access")
if not base['on_premises_storage']['principals'].get('catalog-scan', {}).get('read_only'):
    errors.append('the catalog-scan group must be read-only in the storage baselines')

# (5) Cloud services and keyed stores.
named = set(by_id) | set(excluded)
for svc in base['cloud_storage']['services'] + base['cloud_databases']['services']:
    if svc not in named:
        errors.append(f'{svc}: a cloud storage or database service missing from the discovery scope')
for k in cmk['keys']:
    for c in k.get('consumers') or []:
        if c not in named:
            errors.append(f"{c}: protected by {k['spoke']}/{k['name']}, but missing from the discovery scope")
        elif c in by_id:
            want = {x for x in k.get('classes') or [] if isinstance(x, int)}
            if want - set(by_id[c].get('rows') or []):
                errors.append(f"{c}: its key protects rows {sorted(want)}, which the store does not list")

# (6) Status and mode.
mode = (reg.get('catalog') or {}).get('default_mode')
if mode != 'report-only':
    errors.append('every content store starts in report-only mode')
for s in stores:
    if s.get('status') not in ('in-place', 'planned'):
        errors.append(f"{s['id']}: status must be in-place or planned")
    if s.get('status') == 'planned' and not (s.get('phase') and s.get('note')):
        errors.append(f"{s['id']}: a planned store names its phase and what it waits on")
    if s.get('mode', mode) == 'labeling' and not s.get('tuned_by'):
        errors.append(f"{s['id']}: writes labels before anyone recorded its tuning")

# (7) Exclusions.
for x in excluded.values():
    if not x.get('reason') or not x.get('covered_by'):
        errors.append(f"{x['id']}: an exclusion gives its reason and what covers it")

# (8) The rendered workflows.
if len(sys.argv) == 1 and not os.environ.get('CATALOG_LABELS'):
    r = subprocess.run([sys.executable, os.path.join(HERE, 'render.py'), '--check'], capture_output=True, text=True)
    if r.returncode:
        errors.append('the OpenMetadata workflows differ from stores.yaml: run python infra/catalog/render.py')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
live = [s for s in stores if s['status'] == 'in-place']
print(f'{len(stores)} stores ({len(live)} in place) cover all {len(rows)} CCSD information types, '
      f"{sum('content' in s['methods'] for s in live)} read by the content classifier in report-only mode, "
      f'and {len(excluded)} exclusions')
