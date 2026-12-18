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
  (6) The ML Team lead owns the catalog, which is reviewed each year, and each trigger
      event that touches an entry has a review within the board's turnaround. Each review
      cites a board catalog decision. AI-1.4.2.
  (7) A suspension rests on one of the fast-track grounds, was made by the ML Team lead and
      confirmed by the ISSO within 24 hours, names what it affected, and had its
      enforcement updated. Every enforcement step the catalog's categories need is
      written, and every drill names its worksheet. AI-1.4.3.
  (8) Every component request carries its required fields and a known status, the ML
      Team lead reviewed it within the SLA, an approved one became an entry the board
      approved, and two returned or rejected requests for one component led to a review
      of the criteria. AI-1.4.4.

Run from the repository root:
    python tools/ai/check_catalog.py [catalog.yaml] [aisp.md]
    python tools/ai/check_catalog.py --write     # rewrite the wiki page
"""
import datetime, json, os, re, sys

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
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])


def day(v):
    # DATE-PENDING is a lane's placeholder the coordinator dates. Until then it reads as the clock.
    if str(v).strip() == 'DATE-PENDING':
        return clock
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v)[:10])


def business_days(a, b):
    return sum(1 for n in range(1, (b - a).days + 1) if (a + datetime.timedelta(days=n)).weekday() < 5)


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

# (6) Ownership and review cadence.
rv = cat.get('review') or {}
holder = next((m.get('holder') for m in board.get('members') or [] if m.get('position') == 'ml-lead'), None)
if rv.get('owner') != 'ML Team lead' or cat.get('owner') != 'ML Team lead' or not holder:
    errors.append('(6) the ML Team lead must own the catalog and hold the board seat')
if rv.get('cadence') != 'Periodic (Annual)' or not rv.get('triggers'):
    errors.append('(6) the catalog is reviewed each year and on its trigger events')
cat_decisions = {d['id']: d for d in board.get('catalog_decisions') or []}
reviews = cat.get('reviews') or []
for r in reviews:
    if r.get('decision') not in cat_decisions:
        errors.append(f"(6) the review of {r.get('date')} cites {r.get('decision')}, which is not a board catalog decision")
periodic = [day(r['date']) for r in reviews if r.get('kind') in ('publication', 'annual')]
if not periodic or (clock - max(periodic)).days > 365:
    errors.append('(6) the catalog has had no annual review in the last year')
for ev in cat.get('events') or []:
    touched = set(ev.get('entries') or [])
    if not touched or not touched <= ids or not ev.get('kind') or not ev.get('date'):
        errors.append(f"(6) trigger event {ev.get('id')} names no listed entry, kind, or date")
        continue
    done = [r for r in reviews if r.get('kind') == 'trigger' and r.get('event') == ev.get('id')]
    limit = rv.get('trigger_review_business_days', 10)
    if not done and business_days(day(ev['date']), clock) > limit:
        errors.append(f"(6) trigger event {ev.get('id')} has had no review within {limit} business days")
    for r in done:
        if business_days(day(ev['date']), day(r['date'])) > limit:
            errors.append(f"(6) trigger event {ev.get('id')} was reviewed after {limit} business days")

# (7) Fast-track suspension.
sp = cat.get('suspension') or {}
for k in cat['categories']:
    if not (sp.get('enforcement') or {}).get(k):
        errors.append(f'(7) the suspension procedure has no enforcement step for {k}')
if sp.get('suspended_by') != 'ML Team lead' or sp.get('confirmed_by') != 'ISSO' or sp.get('confirm_hours') != 24:
    errors.append('(7) the ML Team lead suspends and the ISSO confirms within 24 hours')
for e in cat['entries']:
    if e.get('status') != 'suspended':
        continue
    s = e.get('suspension') or {}
    if s.get('grounds') not in (sp.get('grounds') or []):
        errors.append(f"(7) {e['id']} is suspended on grounds the procedure does not list")
    if s.get('by') != 'ML Team lead' or s.get('confirmed_by') != 'ISSO' or not isinstance(s.get('hours_to_confirm'), (int, float)) \
            or s['hours_to_confirm'] > sp.get('confirm_hours', 24):
        errors.append(f"(7) {e['id']} was not suspended by the ML Team lead and confirmed by the ISSO within 24 hours")
    if not s.get('worksheet') or not s.get('enforcement_updated'):
        errors.append(f"(7) {e['id']} names no affected-deployment worksheet or enforcement update")
for dr in sp.get('drills') or []:
    if dr.get('entry') not in ids or dr.get('grounds') not in (sp.get('grounds') or []) \
            or not os.path.exists(os.path.join(ROOT, str(dr.get('worksheet', '')))):
        errors.append(f"(7) the drill on {dr.get('entry')} names no entry, ground, or worksheet that exists")

# (8) New component requests.
sla = cat.get('request_sla') or {}
STATUSES = ('pending', 'returned', 'referred', 'approved', 'rejected')
REQUIRED = ('id', 'component', 'category', 'source', 'use_case', 'requester', 'justification', 'evidence', 'received', 'status')
refused = {}
for q in cat.get('requests') or []:
    qid = q.get('id', '?')
    missing = [f for f in REQUIRED if not q.get(f)]
    if missing or q.get('status') not in STATUSES or q.get('category') not in cat['categories']:
        errors.append(f"(8) {qid} lacks {', '.join(missing) or 'a known status or category'}")
        continue
    if q['use_case'] not in {u['id'] for u in reg['use_cases']}:
        errors.append(f"(8) {qid} names use case {q['use_case']}, which the inventory does not hold")
    seen = day(q['reviewed']) if q.get('reviewed') else clock
    if business_days(day(q['received']), seen) > sla.get('lead_review_business_days', 5) or (q.get('reviewed') is None and q['status'] != 'pending'):
        errors.append(f"(8) {qid} was not reviewed by the ML Team lead within {sla.get('lead_review_business_days')} business days")
    if q['status'] in ('returned', 'rejected') and not q.get('outcome'):
        errors.append(f'(8) {qid} is {q["status"]} without the reason')
    if q['status'] == 'approved':
        e = next((x for x in cat['entries'] if x.get('request') == qid), None)
        if not e or e.get('approved_by') not in decisions:
            errors.append(f'(8) {qid} is approved, but no entry approved by the board names it')
    if q['status'] in ('returned', 'rejected'):
        refused.setdefault(q['component'], []).append(day(q.get('reviewed') or q['received']))
for comp, dates in refused.items():
    if len(dates) >= 2 and not any(r.get('kind') == 'criteria' and day(r['date']) >= sorted(dates)[1] for r in reviews):
        errors.append(f'(8) {comp} was refused twice, and the criteria were not reviewed after the second')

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
