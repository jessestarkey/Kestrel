"""Check the points of use that verify provenance. DA-1.3.3, under DMP Section 2.

The rules:
  (1) Every point of use names where its check runs, the stores it reads, a phase, and
      an action of block or flag, and every store is in the store register.
  (2) A point that reads the ML training zone, or releases to a partner or the IL6
      enclave, blocks. Data of unknown origin must never train a model or leave KESTREL.
  (3) The DMP's Section 2 table lists exactly these points, each with the same action,
      and names this register and verify_use.py.
  (4) The verifier grant in the ledger may read entries and nothing else.

Run from the repository root: python infra/catalog/check_consumers.py [consumers.yaml] [dmp.md]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None, None]
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'consumers.yaml'), encoding='utf-8'))
dmp = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Data-Management-Plan.md'), encoding='utf-8').read()
stores = {s['id'] for s in yaml.safe_load(open(os.path.join(HERE, 'stores.yaml'), encoding='utf-8'))['stores']}
ledger = yaml.safe_load(open(os.path.join(HERE, 'ledger.yaml'), encoding='utf-8'))
errors = []
MUST_BLOCK = ('partner', 'cds', 'federated')

# (1) and (2)
for c in reg['consumers']:
    cid = c['id']
    if not c.get('runs_in') or not c.get('stores') or c.get('phase') not in (2, 3):
        errors.append(f'{cid}: names where it runs, its stores, and its phase')
    if c.get('on_unverified') not in ('block', 'flag'):
        errors.append(f'{cid}: on_unverified must be block or flag')
    for s in c.get('stores', []):
        if s not in stores:
            errors.append(f'{cid}: reads {s}, which is not in the store register')
    if ('kestrel-ml-training' in c.get('stores', []) or cid.startswith(MUST_BLOCK)) and c.get('on_unverified') != 'block':
        errors.append(f'{cid}: feeds a model, a partner, or the IL6 enclave, so it must block')

# (3)
sec = dmp.replace('\r\n', '\n').split('## 2. Provenance and Anomaly Detection')[1].split('\n## ')[0]
rows = dict(re.findall(r'^\| ([^|]+?) \| (Blocks|Flags)[^|]*\|', sec, re.M))
want = {c['point']: 'Blocks' if c.get('on_unverified') == 'block' else 'Flags' for c in reg['consumers']}
for point in sorted(set(rows) | set(want)):
    if rows.get(point) != want.get(point):
        errors.append(f'{point}: the DMP says {rows.get(point)}, and the register says {want.get(point)}')
for name in ('consumers.yaml', 'verify_use.py'):
    if name not in sec:
        errors.append(f'the DMP Section 2 does not name {name}')

# (4)
grant = next((g for g in ledger['store']['grants'] if g['principal'] == reg['verifier_principal']), None)
if not grant or set(grant['actions']) - {'s3:GetObject', 's3:GetObjectVersion', 's3:ListBucket'}:
    errors.append(f"{reg['verifier_principal']}: must hold a read-only grant on the ledger")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
blocks = sum(c['on_unverified'] == 'block' for c in reg['consumers'])
print(f"Points of use: {len(reg['consumers'])} verify provenance, {blocks} block and {len(reg['consumers']) - blocks} flag, matching DMP Section 2")
