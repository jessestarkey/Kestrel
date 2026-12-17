"""Check KESTREL's Privacy Impact Assessment. CO-4.2.1 to CO-4.2.4.

The rules, from the CO-4.2 design:
  (1) The trigger criteria cover a new system, a new collection, a new sensor, a new AI
      use case, a partner release, retrieval by person, and a new purpose or retention.
  (2) Every intake path is wired: Application Intake routes personal information to the
      intake, the AI review opens Privacy Requirements Definition, and the Security
      Impact Analysis intake's privacy element covers every path the reassessment names.
  (3) The collections are exactly the privacy charter's, each on a CCSD row that exists
      and a DMP record class that exists. A collection retrieved by identifier names a
      system of records notice and gives notice, which is a Privacy Act statement wherever
      the information is asked of the person. One that is not names why it has no notice.
  (4) The assessment names its authority, and every risk names a collection and a
      mitigation.
  (5) Each notice is used by a collection, a statement is given on the Account
      Enrollment request type enrollment.yaml uses, and every statement can give the four
      elements 5 U.S.C. 552a(e)(3) requires.
  (6) The assessment is reviewed at least every 12 months, and every screening cites a
      filed SIA record whose PIA screening row is no longer pending.
  (7) The component privacy office's delivery is recorded.

Run from the repository root: python tools/privacy/check.py [pia.yaml]
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
pia = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'pia.yaml'), encoding='utf-8'))
dmp = yaml.safe_load(read('tools', 'dmp', 'dmp.yaml'))
intake = yaml.safe_load(read('infra', 'jira', 'intake.yaml'))
sia = yaml.safe_load(read('infra', 'pipeline', 'scripts', 'sia_classification.yaml'))
enr = yaml.safe_load(read('infra', 'identity', 'enrollment.yaml'))
ccsd = read('docs', '02-ccsd.md')
charter = read('tools', 'github', 'wiki', 'Privacy-Program-Charter-and-Policy.md')
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
errors = []

# (1)
NEED = {'new-system', 'new-collection', 'new-sensor', 'ai-use-case', 'partner-release', 'retrieval-by-person', 'purpose-or-retention'}
for t in sorted(NEED - {t['id'] for t in pia['triggers']}):
    errors.append(f'triggers: no criterion for {t}')

# (2)
paths = {p['id']: p for p in pia['intake']['paths']}
app = paths.get('application-intake', {})
if not any(r['when'] != 'always' and r['when'].get('item') == app.get('question') and app.get('answer') in r['when'].get('any_of', [])
           and app.get('opens') in r['open'] for r in intake['routing']):
    errors.append('intake: Application Intake does not route personal information to the assessment intake')
if 'AI-1.2' not in intake['ai_review']['on_approval']['open'] or paths.get('ai-use-case-intake', {}).get('opens') != 'AI-1.2':
    errors.append('intake: an AI use case must go to Privacy Requirements Definition')
element = pia['reassessment']['sia_element']
if paths.get('change-control', {}).get('element') != element or element not in sia['elements']:
    errors.append(f'intake: the Security Impact Analysis intake has no {element} element')
for p in pia['reassessment']['sia_paths']:
    if p not in sia['elements'].get(element, []):
        errors.append(f"reassessment: the SIA intake's {element} element does not cover {p}")
for p in ('/tools/privacy/', '/tools/dmp/', '/docs/02-ccsd.md'):
    if p not in pia['reassessment']['sia_paths']:
        errors.append(f'reassessment: a change to {p} must reach the privacy officer')

# (3)
rows = {int(m) for m in re.findall(r'^\| (\d+) \|', ccsd.split('## 2. Information Type Inventory')[1].split('\n## ')[0], re.M)}
held = charter.split('**What KESTREL holds.**')[1].split('**The policy.**')[0]
listed = set(re.findall(r'^\| ([^|]+?) \|', held, re.M)) - {'Information'} - {x for x in re.findall(r'^\| ([^|]+?) \|', held, re.M) if set(x) <= set('-')}
names = {c['name'] for c in pia['collections']}
for n in sorted(listed - names):
    errors.append(f'collections: the privacy charter lists {n}, which the assessment does not cover')
for n in sorted(names - listed):
    errors.append(f'collections: {n} is not in the privacy charter')
for c in pia['collections']:
    if c['ccsd_row'] not in rows:
        errors.append(f"{c['id']}: CCSD row {c['ccsd_row']} does not exist")
    row = next((r for r in dmp['retention'] if r['row'] == c['dmp']['row']), {'classes': []})
    if row.get('row') != c['ccsd_row'] or not any(k['what'] == c['dmp']['what'] for k in row['classes']):
        errors.append(f"{c['id']}: the DMP has no class {c['dmp']['what']!r} on the collection's CCSD row")
    if c['retrieved_by_identifier']:
        if not c['sorn'] or c['sorn'].startswith('None'):
            errors.append(f"{c['id']}: retrieved by identifier, so it names a system of records notice")
        statement = any(n['privacy_act_statement'] for n in pia['notices'] if n['id'] in c['notice_at'])
        if c['solicited'] and not statement:
            errors.append(f"{c['id']}: asked of the person and retrieved by identifier, so it needs a Privacy Act statement")
        if not c['notice_at']:
            errors.append(f"{c['id']}: retrieved by identifier, so it gives notice where it is collected")
    elif not c.get('no_notice_reason') or c['notice_at']:
        errors.append(f"{c['id']}: not retrieved by identifier, so it states why it has no notice")
    for n in c['notice_at']:
        if n not in {x['id'] for x in pia['notices']}:
            errors.append(f"{c['id']}: notice {n} is not defined")

# (4)
if not pia['authority'] or not pia.get('authority_finding'):
    errors.append('authority: the assessment names its authority and counsel\'s finding')
for r in pia['risks']:
    if r['collection'] not in {c['id'] for c in pia['collections']} or not r.get('mitigation'):
        errors.append(f"{r['id']}: a risk names a collection and its mitigation")

# (5)
used = {n for c in pia['collections'] for n in c['notice_at']}
for n in pia['notices']:
    if n['id'] not in used:
        errors.append(f"{n['id']}: no collection is gathered there")
    if n['privacy_act_statement'] and not (n.get('disclosure') and pia.get('routine_uses') and pia['authority']):
        errors.append(f"{n['id']}: a Privacy Act statement gives authority, purpose, routine uses, and disclosure")
if not any(n['request_type'] == enr['provisioning']['request_type'] and n['privacy_act_statement'] for n in pia['notices']):
    errors.append(f"notices: the {enr['provisioning']['request_type']} request carries no Privacy Act statement")

# (6)
if pia['reassessment']['review_months'] > 12:
    errors.append('reassessment: the assessment is reviewed at least every 12 months')
pages = os.listdir(WIKI)
for s in pia['reassessment']['screenings']:
    page = next((p for p in pages if p.startswith(s['record'])), None)
    if not page:
        errors.append(f"{s['record']}: no filed SIA record")
        continue
    if s['decision'] not in ('none', 'update', 'new determination'):
        errors.append(f"{s['record']}: a screening decides none, update, or new determination")
    if re.search(r'^\| PIA screening \|[^\n]*\| Pending \|', open(os.path.join(WIKI, page), encoding='utf-8').read(), re.M):
        errors.append(f"{s['record']}: its PIA screening row is still pending")

# (7)
if not os.path.exists(os.path.join(ROOT, pia['delivery'])):
    errors.append(f"delivery: {pia['delivery']} is missing")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Privacy Impact Assessment: {len(pia['triggers'])} triggers, {len(paths)} wired intake paths, {len(pia['collections'])} collections "
      f"matching the privacy charter, {len(pia['risks'])} risks, and {len(pia['notices'])} notices")
