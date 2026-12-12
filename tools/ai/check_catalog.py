"""Check the approved AI component catalog, and write its wiki page. AI-1.4.1.

The rules, from the AI-1.4 design and AISP Section 2:
  (1) Each category's vetting criteria are word for word the AISP Section 2 table's.
  (2) Every entry names a known category, its publisher, source, and version, and answers
      each of its category's criteria with evidence.
  (3) Every approved or suspended entry cites a catalog decision of the board that names
      it, and a suspended or removed entry records when and why.
  (4) Every model the use case inventory names, and every model record in the asset
      inventory, relies on at least one approved entry, and nothing relies on an entry
      that is not approved. Every model an entry names exists in the inventory.
  (5) The AISP links the catalog page, and the committed page is what this file writes.

Run from the repository root:
    python tools/ai/check_catalog.py [catalog.yaml] [aisp.md]
    python tools/ai/check_catalog.py --write     # rewrite the wiki page
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
PAGE = os.path.join(WIKI, 'AI-Component-Catalog.md')
B = 'https://github.com/jessestarkey/Kestrel/blob/main/tools/ai'
write = '--write' in sys.argv
args = [a for a in sys.argv[1:] if a != '--write'] + [None] * 2
cat = yaml.safe_load(open(args[0] or os.path.join(HERE, 'catalog.yaml'), encoding='utf-8'))
aisp = open(args[1] or os.path.join(WIKI, 'AI-ML-Security-Plan.md'), encoding='utf-8').read()
board = yaml.safe_load(open(os.path.join(HERE, 'board.yaml'), encoding='utf-8'))
reg = yaml.safe_load(open(os.path.join(HERE, 'use-cases.yaml'), encoding='utf-8'))
apps = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml'), encoding='utf-8'))
EVIDENCE = {'model': ['Provenance', 'Vulnerability history', 'ModelScan result', 'MITRE ATLAS results'],
            'dataset': ['Provenance', 'Classification', 'Payload vendor terms', 'Label trust'],
            'library': ['Known vulnerabilities', 'Hash verification', 'Maintenance activity'],
            'guardrail': ['Provenance', 'Vulnerability history', 'ModelScan result', 'MITRE ATLAS results', 'Vendor terms']}
errors = []


def render():
    lines = ['> **Notional system.** KESTREL is fictional. This page stands in for the approved AI component catalog in '
             "KESTREL's self-hosted Confluence. Its vetting evidence is invented. Product and license facts come from each "
             "publisher's documentation.", '', '# KESTREL Approved AI Component Catalog', '',
             'This catalog lists the model checkpoints, datasets, libraries, guardrail models, and model registries KESTREL may use. '
             "The model registry, each AI-BOM, and the intake record link to it. The ML Team lead curates it, and the AI/ML "
             'Governance Review Board approves each addition.', '',
             '**NIST Control Mapping:** SA-15 (partial), held through AI-1.4.', '', '*Traces to AI-1.4.1.*', '',
             f'**How it is kept.** The page is generated from [`catalog.yaml`]({B}/catalog.yaml). A [check]({B}/check_catalog.py) '
             'in the Validate infrastructure workflow confirms that every entry answers its category\'s criteria from '
             '[AISP Section 2](AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) and that the board '
             'approved it. It also confirms that every model in the use case inventory relies only on approved entries.', '', '---', '',
             '## Vetting Criteria', '', '| Category | Criteria |', '|---|---|']
    lines += [f"| {c['name']} | {c['criteria']} |" for c in cat['categories'].values()]
    for key, c in cat['categories'].items():
        entries = [e for e in cat['entries'] if e['category'] == key]
        lines += ['', f"## {c['name']}", '']
        if not entries:
            lines.append('None approved yet.')
            continue
        for e in entries:
            used = ', '.join(reg['models'].get(m, m) for m in e.get('used_by') or []) or 'None'
            lines += [f"### {e.get('name', '')}", '', '| Field | Value |', '|---|---|',
                      f"| Status | {e.get('status', '').capitalize()}, {e.get('approved_by', '')} |", f"| Publisher | {e.get('publisher', '')} |",
                      f"| Source | {e.get('source', '')} |", f"| Version | {e.get('version', '')} |", f"| Used by | {used} |"]
            lines += [f'| {k} | {v} |' for k, v in (e.get('evidence') or {}).items()]
            if e.get('note'):
                lines.append(f"| Note | {e['note']} |")
            lines.append('')
    if not any(e['category'] == 'guardrail' and 'guardrail model' in e.get('name', '').lower() for e in cat['entries']):
        lines += ['No guardrail model is approved yet. The first agent use case to need one brings its candidate through the request path in AISP Section 2.', '']
    return '\n'.join(lines).rstrip('\n') + '\n'


# (1) Criteria.
table = dict(re.findall(r'^\| ([^|]+?) \| ([^|]+?) \|$', aisp.split('**Vetting by component.**', 1)[-1].split('**The catalog.**', 1)[0], re.M))
for key, c in cat['categories'].items():
    if table.get(c['name']) != c['criteria']:
        errors.append(f"(1) the {c['name']} criteria differ from AISP Section 2")
if set(cat['categories']) != set(EVIDENCE):
    errors.append('(1) the categories are not model, dataset, library, and guardrail')

# (2) to (4) Entries.
decisions = {d['id']: d for d in board.get('catalog_decisions') or []}
known = set(reg['models'])
relied = {}
ids = set()
for e in cat['entries']:
    eid = e.get('id', '?')
    if eid in ids:
        errors.append(f'(2) {eid} appears twice')
    ids.add(eid)
    if e.get('category') not in cat['categories']:
        errors.append(f"(2) {eid} has unknown category {e.get('category')}")
        continue
    for f in ('name', 'publisher', 'source', 'version', 'status'):
        if not e.get(f):
            errors.append(f'(2) {eid} has no {f}')
    missing = [k for k in EVIDENCE[e['category']] if not (e.get('evidence') or {}).get(k)]
    if e['category'] == 'guardrail':
        missing = [k for k in missing if k != 'Vendor terms' or 'hosted' in e.get('source', '').lower()]
    if missing:
        errors.append(f"(2) {eid} gives no evidence for {', '.join(missing)}")
    if e['status'] not in ('approved', 'suspended', 'removed'):
        errors.append(f"(3) {eid} has unknown status {e['status']}")
    d = decisions.get(e.get('approved_by'))
    if not d or eid not in d.get('entries', []) or d.get('outcome') != 'approved':
        errors.append(f"(3) {eid} cites {e.get('approved_by')}, which is not a board catalog decision approving it")
    if e['status'] != 'approved' and not (e.get('changed') and e.get('reason')):
        errors.append(f'(3) {eid} is {e["status"]} without the date and the reason')
    for m in e.get('used_by') or []:
        if m not in known:
            errors.append(f'(4) {eid} is used by {m}, which the use case inventory does not name')
        relied.setdefault(m, []).append(e)
for m in sorted(known | set(apps.get('models') or {}) | set(apps.get('vendor_models') or {})):
    rel = relied.get(m, [])
    if not any(e['status'] == 'approved' for e in rel):
        errors.append(f'(4) model {m} relies on no approved catalog entry')
    for e in rel:
        if e['status'] != 'approved':
            errors.append(f"(4) model {m} relies on {e['id']}, which is {e['status']}")

# (5) The page.
if '(AI-Component-Catalog)' not in aisp:
    errors.append('(5) AISP Section 2 does not link the catalog page')
page = render()
if write:
    open(PAGE, 'w', encoding='utf-8', newline='\n').write(page)
elif not os.path.exists(PAGE) or open(PAGE, encoding='utf-8').read() != page:
    errors.append('(5) the catalog page is out of date; run python tools/ai/check_catalog.py --write')

if errors:
    sys.exit('AI component catalog check failed:\n  ' + '\n  '.join(errors))
n = {k: sum(e['category'] == k for e in cat['entries']) for k in cat['categories']}
print(f"AI component catalog: {len(cat['entries'])} entries ({', '.join(f'{v} {k}' for k, v in n.items())}), "
      f'each vetted against AISP Section 2 and approved by the board, covering all {len(known)} models in use')
