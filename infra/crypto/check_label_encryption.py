"""Check the label-to-encryption mapping and its zone keys. DA-2.1.1 to DA-2.1.3.

The rules:
  (1) Tiers. Every CCSD row but 13 falls in a tier, every tier names an algorithm the
      KMP allows, a granularity, and a mechanism, and every row a tier encrypts with its
      own key carries the customer-managed tier in the key ownership mapping.
  (2) Zone keys. Every data lake zone and the shared reports bucket has a key, every key
      sits in a zone the storage baselines build, its prefix is one the bucket's grants
      use, its labels are label set values, and its holders are principals the baselines
      define. No two keys in a bucket can be selected by the same labels.
  (3) Columns. Every column whose content the column tier names is encrypted in the
      column register.
  (4) Scan. The scanner is the read-only catalog-scan principal, reads only lists and
      heads, and its output reaches Splunk through a configured source.
  (5) The DMP's encryption table names every tier with its granularity.

Run from the repository root: python infra/crypto/check_label_encryption.py [mapping] [dmp-page]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INFRA = os.path.join(ROOT, 'infra')
args = sys.argv[1:] + [None] * 2


def y(*p):
    return yaml.safe_load(open(os.path.join(*p), encoding='utf-8'))


reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'label-encryption.yaml'), encoding='utf-8'))
dmp = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Data-Management-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
own = y(HERE, 'keys', 'ownership.yaml')
labels = y(INFRA, 'catalog', 'labels.yaml')
stores = {s['id'] for s in y(INFRA, 'catalog', 'stores.yaml')['stores']}
cols = y(INFRA, 'catalog', 'columns.yaml')
base = y(INFRA, 'storage', 'baselines.yaml')['on_premises_storage']
sources = y(INFRA, 'splunk', 'sources.yaml')['sources']
errors = []
ALGORITHMS = {'AES-256', 'AEAD_AES_256_CBC_HMAC_SHA_256'}

# (1) Tiers.
covered = set()
for t in reg['tiers']:
    for f in ('applies_to', 'algorithm', 'granularity', 'mechanism', 'keys', 'rows'):
        if not t.get(f):
            errors.append(f"{t.get('id')}: a tier names its {f}")
    if t.get('algorithm') not in ALGORITHMS:
        errors.append(f"{t['id']}: {t.get('algorithm')} is not an algorithm the KMP allows at rest")
    covered |= set(t.get('rows') or [])
    if isinstance(t.get('stores'), list):
        for s in t['stores']:
            if s not in stores:
                errors.append(f"{t['id']}: {s} is not a store in the discovery scope")
    if t['id'] != 'default':
        for r in t.get('rows') or []:
            if own['classes'].get(r, {}).get('tier') != 'customer-managed':
                errors.append(f"{t['id']}: row {r} is not customer-managed in the key ownership mapping")
missing = set(range(1, 19)) - {13} - covered
if missing:
    errors.append(f'rows {sorted(missing)} fall in no encryption tier')
if 13 in covered:
    errors.append('row 13 is held only in the HSMs, so no store tier may claim it')

# (2) Zone keys.
zones = {z['bucket']: z for z in base['zones']}
principals = base['principals']
keys = reg['zone_keys']
for b in zones:
    if not any(k['bucket'] == b for k in keys):
        errors.append(f'{b}: a data lake zone with no zone key')
for k in keys:
    z = zones.get(k['bucket'])
    if not z:
        errors.append(f"{k['id']}: {k['bucket']} is not a zone the storage baselines build")
        continue
    prefixes = {g.get('prefix') for g in z['grants'] if g.get('prefix')}
    # A key's prefix is one a grant names, or one a holder that writes the whole bucket uses.
    whole = {g['principal'] for g in z['grants'] if g['access'] == 'write' and not g.get('prefix')}
    if k.get('prefix') and k['prefix'] not in prefixes and not whole & set(k.get('holders') or []):
        errors.append(f"{k['id']}: {k['prefix']} is not a prefix the bucket's grants use")
    for a, v in (k.get('selects') or {}).items():
        allowed = labels['keys'].get(a, {}).get('values')
        if not isinstance(allowed, list) or v not in allowed:
            errors.append(f"{k['id']}: selects {a}={v}, which the label set does not allow")
    for h in k.get('holders') or []:
        if h not in principals:
            errors.append(f"{k['id']}: holder {h} is not a principal the storage baselines define")
for b in {k['bucket'] for k in keys}:
    seen = {}
    for k in (k for k in keys if k['bucket'] == b):
        sig = tuple(sorted((k.get('selects') or {}).items()))
        if sig in seen:
            errors.append(f"{b}: {seen[sig]} and {k['id']} are selected by the same labels")
        seen[sig] = k['id']
d = reg.get('delivery') or {}
if d.get('generated_in') != 'nshield' or int(d.get('rotation_days') or 0) > own['tiers']['customer-managed']['rotation_days']:
    errors.append('zone keys come from the nShield security world and rotate at least as often as the customer-managed tier')

# (3) Columns.
col_tier = next((t for t in reg['tiers'] if t['id'] == 'column'), {})
for db in cols['databases']:
    for table, cs in (db.get('tables') or {}).items():
        for c, v in cs.items():
            if v.get('content') in (col_tier.get('content') or []) and not v.get('encrypt'):
                errors.append(f"{db['store']}.{table}.{c}: holds {v['content']} content, which the column tier encrypts")

# (4) Scan.
sc = reg['scan']
if sc.get('identity') != 'catalog-scan' or not principals.get('catalog-scan', {}).get('read_only'):
    errors.append('the scan runs as the read-only catalog-scan principal')
if set(sc.get('reads') or []) - {'s3:ListBucket', 's3:HeadObject'}:
    errors.append('the scan reads only lists and heads, never an object body')
src = next((s for s in sources if any('encryption-scan' in p for p in (s.get('forward') or {}).get('inputs', {}))), None)
if not src or src.get('status') != 'configured' or sc.get('output') not in ''.join((src.get('forward') or {}).get('inputs', {})):
    errors.append('the scan output reaches Splunk through no configured source')

# (5) The DMP.
sec = re.search(r'\*\*Encryption by label\.\*\*.*?(?=\n---)', dmp, re.S)
for t in reg['tiers']:
    if not sec or f"| {t['applies_to']} | {t['granularity'].capitalize()} |" not in sec.group(0):
        errors.append(f"DMP Section 5's encryption table does not state the {t['id']} tier as the mapping does")
if not sec or 'infra/crypto/label-encryption.yaml' not in sec.group(0):
    errors.append("DMP Section 5's encryption table does not point to the mapping")

if errors:
    sys.exit('\n'.join(errors))
print(f"{len(reg['tiers'])} encryption tiers cover CCSD rows 1 to 18 but 13, with {len(keys)} zone keys across "
      f"{len({k['bucket'] for k in keys})} buckets, every labeled column encrypted, and the scan reading heads only")
