"""Check each asset's containment disposition against IRP Section 5 and the threat models.
IRP Section 5, closing PLAT-1219.

The rules:
  (1) Every asset's disposition is automatic, approval, or prohibited, with its reason and
      approver. An automatic or approval asset names an IRP Section 5 action whose way
      of running matches: unattended for automatic, an approval for approval. A
      prohibited asset names the manual containment used instead.
  (2) IRP Section 5's asset table lists every asset with its disposition and approver,
      and nothing else.
  (3) Every threat model asset whose containment disposition finding is marked mitigated
      by this register has an entry here, so a mitigation never points at nothing.
  (4) Assets carries the disposition as a response attribute, so enrichment can copy it.

Run from the repository root:
    python infra/response/check_containment.py [containment.yaml] [irp-page]
"""
import glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
REG = yaml.safe_load(open(args[0] or os.path.join(HERE, 'containment.yaml'), encoding='utf-8'))
IRP = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read()
WORD = {'automatic': 'Automatic', 'approval': 'Approval', 'prohibited': 'Prohibited'}
errors = []

sec5 = IRP.split('## 5. Containment Authorities', 1)[-1].split('\n## ', 1)[0]
actions = {m.group(1).strip(): m.group(3).strip() for m in re.finditer(r'^\|([^|]+)\|([^|]+)\|([^|]+)\|\s*$', sec5, re.M)}
table = {}
for m in re.finditer(r'^\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|\s*$', sec5, re.M):
    cells = [c.strip() for c in m.groups()]
    if cells[1] in WORD.values():
        table[cells[0]] = cells

# (1) Each disposition.
assets = REG.get('assets') or []
names = [a.get('asset') for a in assets]
for a in assets:
    n, d = a.get('asset'), a.get('disposition')
    if names.count(n) != 1:
        errors.append(f'{n}: listed more than once')
    if d not in WORD:
        errors.append(f'{n}: disposition {d!r} is not automatic, approval, or prohibited')
        continue
    if not a.get('reason') or not a.get('approver') or not a.get('owner'):
        errors.append(f'{n}: needs its owner, the reason for its disposition, and its approver')
    if d == 'prohibited':
        if not a.get('instead'):
            errors.append(f'{n}: is prohibited from automated containment but names no manual containment instead')
    else:
        how = actions.get(a.get('irp_row', ''))
        if how is None:
            errors.append(f"{n}: names no IRP Section 5 action, or one the IRP lacks: {a.get('irp_row')!r}")
        elif d == 'automatic' and how != 'Unattended':
            errors.append(f'{n}: is automatic under an action that runs {how}, not unattended')
        elif d == 'approval' and 'approval' not in how:
            errors.append(f'{n}: needs approval under an action that runs {how}')
if not REG.get('agreed') or not REG.get('agreed_by'):
    errors.append('the dispositions name no agreement date or who agreed them')

# (2) The IRP's table.
for a in assets:
    row = table.get(a.get('asset'))
    if not row or row[1] != WORD.get(a.get('disposition')) or row[2] != a.get('approver'):
        errors.append(f"{a.get('asset')}: IRP Section 5 does not list it as {WORD.get(a.get('disposition'))} with its approver")
for n in sorted(set(table) - set(names)):
    errors.append(f'{n}: in IRP Section 5 but not in the containment register')

# (3) Threat model findings this register mitigates, read model by model.
models = {m['id']: m.get('model') for m in yaml.safe_load(open(os.path.join(ROOT, 'threat-models', 'register.yaml'), encoding='utf-8'))['models']}
for snap in glob.glob(os.path.join(ROOT, 'threat-models', 'gate', '*.json')):
    data = json.load(open(snap, encoding='utf-8'))
    risks = [r['id'] for r in data.get('risks') or [] if r.get('category') == 'undocumented-containment-disposition']
    if not risks:
        continue
    folder = models.get(data.get('model'))
    path = os.path.join(ROOT, 'threat-models', folder or '-', '08-risk-tracking.yml')
    tracking = ((yaml.safe_load(open(path, encoding='utf-8')) or {}).get('risk_tracking') or {}) if os.path.exists(path) else {}
    for rid in risks:
        t = tracking.get(rid) or tracking.get('undocumented-containment-disposition@*') or {}
        if t.get('status') == 'mitigated' and 'containment.yaml' in str(t.get('justification')):
            asset = rid.split('@', 1)[1]
            if asset not in names:
                errors.append(f'{rid}: is mitigated by the containment register, which has no entry for {asset}')

# (4) The Assets attribute.
schema = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'assets-schema.yaml'), encoding='utf-8'))
if 'containment-disposition' not in (schema.get('response_attributes') or []):
    errors.append('Assets carries no containment-disposition attribute, so enrichment cannot copy it')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
counts = {w: sum(a['disposition'] == k for a in assets) for k, w in WORD.items()}
print(f"{len(assets)} assets with a containment disposition in IRP Section 5 and Assets: "
      + ', '.join(f'{v} {k.lower()}' for k, v in counts.items()))
