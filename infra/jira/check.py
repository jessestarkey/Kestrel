"""Check the Application Intake request type. AP-1.2.1 to AP-1.2.4.

The rules, from the AP-1 design and ASP Section 1:
  (1) The request records exactly the fields ASP Section 1 lists, in its order.
  (2) The fixed questions are exactly the ones ASP Section 1 lists, in its order.
  (3) Each library question keeps the checklist item's selection rule and options word
      for word, so its answers carry into the threat model unchanged. The items are
      compared with KESTREL's own copy of the methodology, which names the commit it was
      imported from. AP-1.4.1. The rigor rule matches ASP Section 2 and names only
      options the questions offer. AP-1.4.3.
  (4) The approval step has only its approve and decline transitions, with the PMO ISSE
      as its one required approver.
  (5) Every request opens the security impact analysis and the inventory registration,
      a built application opens its requirements and threat model, and a COTS product
      opens its vendor assessment and boundary threat model. An exposed API opens its
      testing, its place in the runtime API inventory, and its logging. Every routed
      item is a SABER outcome or activity in the plan.
  (6) Every filed intake record answers the form completely and validly, and an
      approved record carries its approval date. An AI request also completes the AI
      section, proposes the tier its answers give, names its use case, and was submitted
      to the board on or after its approval. AI-1.1.1 to AI-1.1.3.
  (7) The AI section's fields and questions match AISP Section 1, and its answers set
      every tier criterion. An AI request opens its AI review and its threat model on
      approval, whatever its tier, and the AI review waits for the board and opens the
      privacy requirements on approval. AI-1.1.3 and AI-1.1.4.

Run from the repository root:
    python infra/jira/check.py [intake.yaml] [asp.md] [--library 01-metadata-lib.yml]
"""
import glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import intake as I

argv = sys.argv[1:]
lib = argv[argv.index('--library') + 1] if '--library' in argv else None
argv = [a for i, a in enumerate(argv) if a != '--library' and (i == 0 or argv[i - 1] != '--library')] + [None] * 2
form = I.load(argv[0])
lib = lib or os.path.join(ROOT, form.get('library', {}).get('file', ''))
asp = open(argv[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
errors = []

# (1) and (2) ASP Section 1.
def bullets(text):
    """The first run of bullet lines after a label."""
    out = []
    for line in text.splitlines():
        if line.startswith('- '):
            out.append(line[2:].strip())
        elif out and line.strip():
            break
    return out


sec = asp.split('## 1. Application Intake and Onboarding', 1)[1].split('\n## ', 1)[0]
listed = bullets(sec.split('**What the request records.**', 1)[1])
if listed != [f['label'] for f in form['fields']]:
    errors.append(f"fields: the form records {[f['label'] for f in form['fields']]}, but ASP Section 1 lists {listed}")
asked = [m.group(1) if (m := re.match(r'\*\*(.+?)\.\*\*', b)) else b
         for b in bullets(sec.split('**The fixed questions.**', 1)[1])]
if asked != [q['item'] for q in form['questions']]:
    errors.append(f"questions: the form asks {[q['item'] for q in form['questions']]}, but ASP Section 1 lists {asked}")

# (3) The pinned library items.
if not re.fullmatch(r'[0-9a-f]{40}', str(form.get('library', {}).get('imported_from', {}).get('commit', ''))):
    errors.append('library: the imported copy must name the full commit it came from')
if not os.path.isfile(lib):
    errors.append(f"library: {form.get('library', {}).get('file')} is not in the repository")
    lib = None
for q in form['questions']:
    if q['source'] not in ('library', 'kestrel') or q['select'] not in ('one', 'multiple') or not q['options']:
        errors.append(f"questions: {q['item']} needs a source, a selection rule, and options")
    if any(',' in o for o in q['options']):
        errors.append(f"questions: {q['item']} has an option with a comma, which the answer format cannot hold")
if lib:
    have = {f['feature']: f for c in yaml.safe_load(open(lib, encoding='utf-8'))['categories'] for f in c.get('features') or []}
    for q in form['questions']:
        if q['source'] != 'library':
            continue
        f = have.get(q['item'])
        opts = [o['option'] if isinstance(o, dict) else o for o in (f or {}).get('options', [])]
        if not f or f['select'] != q['select'] or opts != q['options']:
            errors.append(f"library: {q['item']} no longer matches the methodology's checklist item")

# The rigor rule follows ASP Section 2's list.
rules = form.get('rigor', {}).get('full_when', [])
by_item = {q['item']: q['options'] for q in form['questions']}
for w in rules:
    if w['item'] not in by_item or not set(w['any_of']) <= set(by_item[w['item']]):
        errors.append(f"rigor: {w['item']} names options the question does not offer")
if sorted(o for w in rules for o in w['any_of']) != sorted(['Mission partners', 'Public users', 'Internet-facing endpoints', 'Yes', 'Yes']):
    errors.append('rigor: the full-model rule must match ASP Section 2: partner-facing, internet-reachable, reaching the fleet, or called by an agent')
if 'partner-facing, internet-reachable, able to act on aircraft, or callable by an agent gets the full model' not in asp:
    errors.append('rigor: ASP Section 2 no longer states the rule this form encodes')

# (4) The approval step.
wf = form['workflow']
ap = wf.get('approval', {})
if ap.get('status') not in wf.get('statuses', []) or sorted(ap.get('transitions', [])) != ['Approve', 'Decline']:
    errors.append('workflow: the approval step must sit on a workflow status with only Approve and Decline')
if ap.get('approvers') != ['PMO ISSE'] or ap.get('required') != 1:
    errors.append('workflow: the PMO ISSE must be the one required approver')

# (5) Routing.
plan = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
known = {o['id'] for o in plan['outcomes']} | set(plan['activities'])
for r in form['routing']:
    for o in r['open']:
        if o not in known:
            errors.append(f'routing: {o} is not a SABER outcome or activity in the plan')
dd = next((q['options'] for q in form['questions'] if q['item'] == 'Development and delivery'), [])
NEED = {'any request': ({'answers': {}}, {'GV-5.11', 'AP-4.7'}),
        'a built application': ({'answers': {'Development and delivery': dd[0] if dd else ''}}, {'AP-1.3', 'AP-1.4'}),
        'a COTS product': ({'answers': {'Development and delivery': I.COTS}}, {'GV-3.1', 'AP-1.4.5'}),
        'an exposed API': ({'answers': {'Interfaces exposed': I.API_OPTIONS[1]}}, {'AP-3.4', 'AP-5.7', 'DE-2.4'})}
for what, (req, need) in NEED.items():
    missing = need - set(I.route(form, req))
    if missing:
        errors.append(f"routing: {what} must open {', '.join(sorted(missing))}")

# (6) The filed records.
records = sorted(glob.glob(os.path.join(HERE, 'records', '*.yaml')))
for p in records:
    r = yaml.safe_load(open(p, encoding='utf-8'))
    for e in I.validate(form, r):
        errors.append(f'{os.path.basename(p)}: {e}')
    if r.get('status') == 'Approved' and not r.get('approved'):
        errors.append(f'{os.path.basename(p)}: approved, with no approval date')
    if I.is_ai(form, r):
        for e in I.validate_ai(form, r):
            errors.append(f'{os.path.basename(p)}: {e}')
        sub = (r.get('ai') or {}).get('submitted')
        if r.get('status') == 'Approved' and (not sub or str(sub) < str(r.get('approved'))):
            errors.append(f'{os.path.basename(p)}: an approved AI request must be submitted to the board on or after its approval')

# (7) The AI section, against AISP Section 1, and the AI review hold and handoff.
ai = form.get('ai_section') or {}
aisp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read()
asec = aisp.split('## 1. Use Case Intake', 1)[1].split('\n## ', 1)[0]
if bullets(asec.split('The AI section names:', 1)[1]) != [f['label'] for f in ai.get('fields', [])]:
    errors.append('ai_section: the fields differ from the AI section AISP Section 1 lists')
aisp_q = [re.match(r'\*\*(.+?)\.\*\* (.+)', b) for b in bullets(asec.split('**The fixed questions.**', 1)[1])]
if [(m.group(1), m.group(2)) if m else None for m in aisp_q] != [(q['item'], q['ask']) for q in ai.get('questions', [])]:
    errors.append('ai_section: the questions differ from the fixed questions AISP Section 1 lists')
CRITERIA = {'affects_flight', 'acts', 'output', 'reviewed', 'data', 'reach'}
set_keys = {k for q in ai.get('questions', []) for o in q['options'] for k in o['sets']}
if set_keys != CRITERIA:
    errors.append(f"ai_section: the answers set {sorted(set_keys)}, not every tier criterion {sorted(CRITERIA)}")
for q in ai.get('questions', []):
    if any(',' in o['option'] for o in q['options']):
        errors.append(f"ai_section: {q['item']} has an option with a comma, which the answer format cannot hold")
ai_req = {'answers': {'AI use and model sourcing': 'Self-hosted model'}}
if not {'AI-1.1', 'AI-1.7'} <= set(I.route(form, ai_req)):
    errors.append('routing: an AI request must open its AI review and its threat model on intake approval, whatever its tier')
rev = form.get('ai_review') or {}
if rev.get('item') != 'AI-1.1' or 'AI-1.2' not in (rev.get('on_approval') or {}).get('open', []) or rev.get('decides') != 'AI/ML Governance Review Board':
    errors.append('ai_review: the AI review item must wait for the board and open privacy requirements on approval')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Application intake: {len(form['fields'])} fields and {len(form['questions'])} questions matching ASP Section 1, "
      f"{len(form['routing'])} routes, and {len(records)} filed records{', matching the methodology' + chr(39) + 's own checklist' if lib else ''}")
