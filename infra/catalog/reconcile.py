"""Check a discovery sweep's results against the CCSD, the store register, and the label set. DA-1.1.1.

The sweep exports one record per object, table, or file it read, as JSON:
  {"store": ..., "object": ..., "info_type": <row the classifier or label gives>, "labels": {...}}
Each of these is a finding:
  (1) A store the register neither lists nor excludes.
  (2) An information type with no CCSD Section 2 row, which is a finding against the CCSD.
  (3) A row the store is not registered to hold.
  (4) In a store read by object labels, a required label missing, or a value the label set
      does not allow.
  (5) A label whose information type differs from what the classifier found.
  (6) A payload vendor label that differs from the zone's vendor, which breaks the split.
  (7) A REL TO marking outside the released row, or with no nation named.
The Data Team works each finding in the catalog and records how it closed. The sweep runs
continuously, and this check runs on each export.

Run from the repository root: python infra/catalog/reconcile.py <results.json>
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(os.path.join(HERE, 'stores.yaml'), encoding='utf-8'))
labels = yaml.safe_load(open(os.path.join(HERE, 'labels.yaml'), encoding='utf-8'))
base = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'storage', 'baselines.yaml'), encoding='utf-8'))
ccsd = open(os.path.join(ROOT, 'docs', '02-ccsd.md'), encoding='utf-8').read()
sec2 = re.search(r'^## 2\. .*?(?=^## )', ccsd, re.M | re.S)
ROWS = {int(n) for n in re.findall(r'^\| (\d+) \| ', sec2.group(0) if sec2 else '', re.M)}
STORES = {s['id']: s for s in reg['stores']}
EXCLUDED = {x['id'] for x in reg.get('excluded') or []}
# Only a vendor's own zone is bound to that vendor. The training and report zones hold
# records from both, each keeping its source's vendor label.
VENDOR = {z['bucket']: z['vendor'] for z in base['on_premises_storage']['zones'] if z.get('vendor')}
KEYS = labels['keys']
RELEASED = [n for n, r in labels['rows'].items() if r['dissemination'] == 'REL TO']


def findings(results):
    out = []
    for r in results:
        where = f"{r.get('store')}:{r.get('object')}"
        s = STORES.get(r.get('store'))
        if s is None:
            if r.get('store') not in EXCLUDED:
                out.append(f'{where}: the store is not in the discovery scope')
            continue
        t = r.get('info_type')
        if t not in ROWS:
            out.append(f'{where}: information type {t!r} has no CCSD Section 2 row')
        elif t not in s['rows']:
            out.append(f"{where}: row {t} is outside the rows the store may hold, {s['rows']}")
        lab = r.get('labels') or {}
        if 'object-label' not in s['methods']:
            continue
        for k, spec in KEYS.items():
            v = lab.get(k)
            if v is None:
                if spec['required']:
                    out.append(f'{where}: missing the {k} label')
                continue
            vals = spec['values']
            if isinstance(vals, list) and not any(v == x or (x == 'REL TO' and str(v).startswith('REL TO')) for x in vals):
                out.append(f'{where}: {k} is {v!r}, which the label set does not allow')
        if lab.get('kestrel-info-type') is not None and t in ROWS and str(lab['kestrel-info-type']) != str(t):
            out.append(f"{where}: labeled row {lab['kestrel-info-type']}, but the classifier found row {t}")
        if s['id'] in VENDOR and lab.get('kestrel-vendor') not in (None, VENDOR[s['id']]):
            out.append(f"{where}: labeled {lab['kestrel-vendor']} in {VENDOR[s['id']]}'s zone")
        rel = str(lab.get('kestrel-dissemination') or '')
        if rel.startswith('REL TO') and (t not in RELEASED or not re.match(r'REL TO USA, [A-Z]{3}', rel)):
            out.append(f'{where}: {rel} outside a released row, or naming no nation')
    return out


if __name__ == '__main__':
    results = json.load(open(sys.argv[1], encoding='utf-8'))
    found = findings(results)
    if found:
        print('\n'.join(found))
        sys.exit(1)
    print(f'{len(results)} discovery results match the CCSD, the store register, and the label set')
