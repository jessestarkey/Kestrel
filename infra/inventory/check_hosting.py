"""Check KESTREL's application hosting baselines. DI-3.4.2.

The rules, from the SADD's design for DI-3.4:
  (1) Every application record in applications.yaml has exactly one hosting baseline,
      first-party under first_party and third-party under third_party, and no baseline
      names an application without a record.
  (2) A first-party application states its hosting, and the runtime baseline it relies on
      exists and is approved.
  (3) A third-party product names its vendor guidance and a DISA STIG or SRG, unless it
      runs on an aircraft, and states its management interface, default content,
      built-in accounts, and diagnostics.
  (4) A product the SADD names without a record is listed as pending, with its reason.

Run from the repository root: python infra/inventory/check_hosting.py [path-to-baselines]
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
doc = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'hosting-baselines.yaml'), encoding='utf-8'))
apps = yaml.safe_load(open(os.path.join(HERE, 'applications.yaml'), encoding='utf-8'))['applications']
SETTINGS = ('management', 'defaults', 'accounts', 'diagnostics')
errors = []

first, third = doc.get('first_party') or {}, doc.get('third_party') or {}

# (1) One baseline per record.
for aid, a in apps.items():
    want = first if a['origin'] == 'first-party' else third
    other = third if a['origin'] == 'first-party' else first
    if aid not in want:
        errors.append(f"{aid}: a {a['origin']} application with no hosting baseline")
    if aid in other:
        errors.append(f"{aid}: listed as the wrong origin")
for aid in sorted(set(first) | set(third)):
    if aid not in apps:
        errors.append(f'{aid}: has a hosting baseline but no application record')

# (2) First-party hosting and the runtime baseline.
rb_path = os.path.join(ROOT, doc.get('runtime_baseline', ''))
if not os.path.isfile(rb_path):
    errors.append('the runtime baseline file does not exist')
else:
    rb = yaml.safe_load(open(rb_path, encoding='utf-8'))
    if not str(rb.get('approved', '')).startswith('CCB-'):
        errors.append('the runtime baseline has no board approval')
for aid, v in first.items():
    if not (v or {}).get('hosting'):
        errors.append(f'{aid}: states no hosting')

# (3) Third-party products.
for aid, v in third.items():
    v = v or {}
    guidance = v.get('guidance') or []
    if not any('DISA' in g for g in guidance):
        errors.append(f'{aid}: names no DISA STIG or SRG')
    if not any('DISA' not in g for g in guidance):
        errors.append(f"{aid}: names no vendor guidance")
    for f in SETTINGS:
        if not v.get(f):
            errors.append(f'{aid}: states nothing for {f}')

# (4) Pending records.
for pid, v in (doc.get('pending_records') or {}).items():
    if pid in apps:
        errors.append(f'{pid}: now has a record, so its baseline moves under first_party or third_party')
    if not (v or {}).get('reason') or not (v or {}).get('product'):
        errors.append(f'{pid}: a pending record needs its product and reason')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(first)} first-party and {len(third)} third-party applications on hosting baselines, '
      f"{len(doc.get('pending_records') or {})} awaiting a record.")
