"""Check KESTREL's retention schedule and minimization rules. DA-1.9.2 and DA-1.9.3.

The rules, from the DA-1.9 design and DMP Section 5:
  (1) The schedule has one entry for each of the CCSD's 18 information types, under the
      CCSD's own name for it, and each entry has at least one record class.
  (2) Each class names its retention, a disposition method from the methods list, and its
      governing source. A GRS item carries the disposition authority NARA assigned it,
      and a retention that keeps the item's floor. A plan names a wiki page that exists.
      A component schedule item names the item, and a non-record names why.
  (3) Each entry names who approved its retention, and an entry holding personal
      information names the privacy officer among them.
  (4) Every information type holding personal information falls under a minimization
      rule the privacy officer approved, and one rule covers training, testing, and
      research data.
  (5) The evidence repository's retention classes cite the same GRS items and
      authorities this schedule does, so the two cannot drift.

Run from the repository root: python tools/dmp/check.py [dmp.yaml]
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
data = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'dmp.yaml'), encoding='utf-8'))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')

# The GRS items this program cites, with NARA's disposition authority and the phrase a
# retention must keep to meet the item's instruction. Checked against GRS 3.1 Transmittal
# 30 (November 2019) and GRS 3.2 Transmittal 33 (January 2023).
GRS = {
    'GRS 3.1 item 020': ('DAA-GRS-2013-0005-0004', '3 years after'),
    'GRS 3.1 item 030': ('DAA-GRS-2013-0005-0005', '5 years after the system is superseded'),
    'GRS 3.2 item 010': ('DAA-GRS-2013-0006-0001', '1 year after the system is superseded'),
    'GRS 3.2 item 020': ('DAA-GRS-2013-0006-0002', '3 years after all follow-up actions are complete'),
    'GRS 3.2 item 031': ('DAA-GRS-2013-0006-0004', '6 years after the account is terminated'),
    'GRS 3.2 item 036': ('DAA-GRS-2022-0005-0002', '30 months'),
    'GRS 3.2 item 041': ('DAA-GRS-2013-0006-0006', 'second subsequent backup'),
}
PII_ROWS = {1, 7, 15, 18}
KINDS = {'grs', 'component', 'plan', 'non-record'}
errors = []

ccsd = open(os.path.join(ROOT, 'docs', '02-ccsd.md'), encoding='utf-8').read()
sec2 = re.search(r'^## 2\. .*?(?=^## )', ccsd, re.M | re.S).group(0)
types = {int(n): name.strip() for n, name in re.findall(r'^\| (\d+) \| ([^|]+) \|', sec2, re.M)}

methods = {m['id']: m for m in data.get('methods') or []}
for m in methods.values():
    if m.get('sp800_88') not in ('none', 'clear', 'purge', 'destroy'):
        errors.append(f'method {m["id"]}: sp800_88 must be none, clear, purge, or destroy')

# (1) to (3) The schedule.
rows = {e.get('row'): e for e in data.get('retention') or []}
if sorted(rows) != sorted(types):
    errors.append(f'the schedule covers rows {sorted(rows)}, and the CCSD lists {sorted(types)}')
for n, e in sorted(rows.items(), key=lambda kv: str(kv[0])):
    where = f'row {n}'
    if types.get(n) != e.get('name'):
        errors.append(f'{where}: is named {e.get("name")!r}, and the CCSD calls it {types.get(n)!r}')
    if not e.get('classes'):
        errors.append(f'{where}: has no record class')
    for c in e.get('classes') or []:
        cw = f'{where}, {c.get("what")}'
        if not (c.get('what') and c.get('retain')):
            errors.append(f'{cw}: names what it holds and how long it is kept')
        if c.get('method') not in methods:
            errors.append(f'{cw}: method {c.get("method")} is not a listed disposition method')
        s = c.get('source') or {}
        if s.get('kind') not in KINDS:
            errors.append(f'{cw}: its source must be one of {sorted(KINDS)}')
        elif s['kind'] == 'grs':
            if s.get('item') not in GRS:
                errors.append(f'{cw}: {s.get("item")} is not a GRS item this schedule has checked')
            else:
                daa, floor = GRS[s['item']]
                if s.get('daa') != daa:
                    errors.append(f'{cw}: {s["item"]} carries {daa}, not {s.get("daa")}')
                if floor not in str(c.get('retain')):
                    errors.append(f'{cw}: {s["item"]} requires a retention of {floor!r}')
        elif s['kind'] == 'plan':
            page = re.sub(r' Section \d+$', '', str(s.get('plan'))).replace('/', '-').replace(' ', '-') + '.md'
            if not os.path.isfile(os.path.join(WIKI, page)):
                errors.append(f'{cw}: names {s.get("plan")}, which has no wiki page')
        elif not (s.get('item') if s['kind'] == 'component' else s.get('why')):
            errors.append(f'{cw}: a {s["kind"]} source names its item or why it is not a record')
    approvers = e.get('approved_by') or []
    if not approvers:
        errors.append(f'{where}: names who approved its retention')
    if n in PII_ROWS and 'Privacy officer' not in approvers:
        errors.append(f'{where}: holds personal information, so the privacy officer approves its retention')

# (4) Minimization.
rules = data.get('minimization') or []
for r in rules:
    if not all(r.get(k) for k in ('purpose', 'rows', 'collect', 'keep', 'approved_by')):
        errors.append(f'minimization {r.get("purpose")}: names its purpose, rows, what it collects and keeps, and its approver')
for n in sorted(PII_ROWS):
    if not any(n in r.get('rows', []) and r.get('approved_by') == 'Privacy officer' for r in rules):
        errors.append(f'row {n}: holds personal information but falls under no minimization rule the privacy officer approved')
if not any(re.search(r'train', str(r.get('purpose')), re.I) and 7 in r.get('rows', []) for r in rules):
    errors.append('no minimization rule covers training, testing, and research data')

# (5) The evidence repository's retention.
ev = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'policy', 'evidence-retention.yaml'), encoding='utf-8'))
for c in ev.get('classes') or []:
    m = re.search(r'(GRS \d\.\d item \d{3}).*?(DAA-GRS-\d{4}-\d{4}-\d{4})', c.get('source', ''))
    if not m or GRS.get(m[1], (None,))[0] != m[2]:
        errors.append(f'evidence retention {c.get("name")}: cites {c.get("source")}, which this schedule does not hold the same way')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
kinds = {}
for e in rows.values():
    for c in e['classes']:
        kinds[c['source']['kind']] = kinds.get(c['source']['kind'], 0) + 1
print(f'Retention schedule: {len(rows)} information types in {sum(kinds.values())} record classes ('
      + ', '.join(f'{v} {k}' for k, v in sorted(kinds.items())) + f'), with {len(rules)} minimization rules covering every type that holds personal information')
