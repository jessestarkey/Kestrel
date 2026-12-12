"""Check the change record against CMP Section 2 and what enforces it. DI-2.2.1 to DI-2.2.5.

The rules:
  (1) The four impact questions are word for word CMP Section 2's, in its order, and the
      merge request template asks each one as a bold heading, in the same order.
  (2) The changes that go to the Configuration Control Board are word for word CMP
      Section 2's list.
  (3) Every test environment is named in the merge request template, and a change tested
      nowhere requires an exception and its extra verification, both of them fields of
      the record and headings in the template.
  (4) An emergency change is declared by the incident lead or the Platform Team lead,
      goes to the board within CMP Section 2's two business days, and cannot close
      without the board's review. No change closes without its post-change result.
  (5) The Security Impact Analysis intake takes asset and emergency changes, and its
      template runs the change note check on every merge request and keeps its result.
  (6) The landing zone apply job validates every applied plan against Azure Policy, and
      keeps the result.
  (7) Every PIM activation asks for a ticket number, and a Splunk detection flags one
      citing neither a change record nor an incident record, in the record IDs this file
      sets.

Run from the repository root:
    python infra/jira/check_change.py [change.yaml] [cmp.md] [merge-request-template]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
args = sys.argv[1:] + [None] * 3
spec = yaml.safe_load(open(args[0] or os.path.join(HERE, 'change.yaml'), encoding='utf-8'))
cmp = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read()
tpl = open(args[2] or os.path.join(INFRA, 'gitlab', 'merge_request_templates', 'Default.md'), encoding='utf-8').read()
errors = []

sec2 = cmp.split('## 2. Change Management', 1)[-1].split('\n## 3.', 1)[0]
headings = re.findall(r'^\*\*(.+?)\*\*', tpl, re.M)
fields = {f['name']: f for f in spec['fields']}


def bullets(after):
    """The bullet list that follows the paragraph containing this text in Section 2."""
    if after not in sec2:
        return None
    lines = sec2.split(after, 1)[1].split('\n')
    out, started = [], False
    for line in lines[1:]:
        if line.startswith('- '):
            out.append(line[2:].strip())
            started = True
        elif started:
            break
    return out


# (1) Impact questions.
qs = spec['impact_questions']
if bullets('The security impact note answers four questions') != qs:
    errors.append('the impact questions differ from CMP Section 2')
asked = [h for h in headings if h.endswith('?')]
if asked != qs:
    errors.append('the merge request template does not ask the impact questions, word for word and in order')

# (2) Board.
if bullets('These changes go to it:') != spec['board']:
    errors.append("the board's changes differ from CMP Section 2")

# (3) Test environments.
for e in spec['test_environments']:
    if e['id'] not in tpl:
        errors.append(f"the merge request template does not offer the test environment {e['id']}")
none = next((e for e in spec['test_environments'] if e['id'] == 'none'), None)
need = {'Test exception', 'Extra verification'}
if not none or set(none.get('requires', [])) != need:
    errors.append('a change tested nowhere must require its exception and extra verification')
for n in need | {'Test environment', 'Test result'}:
    if n not in fields:
        errors.append(f'the record has no {n} field')
    if f'{n}:' not in headings and n not in headings:
        errors.append(f'the merge request template has no {n} heading')

# (4) Emergency and closing.
em = spec['change_types'].get('emergency', {})
if set(em.get('declared_by', [])) != {'Incident lead', 'Platform Team lead'}:
    errors.append('only the incident lead or the Platform Team lead may declare an emergency change')
if em.get('review_within_business_days') != 2 or 'within two business days' not in sec2:
    errors.append('the board reviews an emergency change within two business days, as CMP Section 2 states')
wf = spec['workflow']
if wf['emergency'][-2:] != ['Board review', 'Closed'] or wf.get('review_sla', {}).get('business_days') != 2:
    errors.append("an emergency change must pass the board's review, on a two business day clock, before it closes")
if 'Approved' not in wf['standard'] or wf['standard'].index('Approved') > wf['standard'].index('Implemented'):
    errors.append('a standard change must be approved before it is implemented')
close = wf.get('close_requires')
if close not in fields or fields[close].get('required_at') != 'Closed':
    errors.append('no change may close without its post-change result')
for n in ['Declared by', 'Privileged session', 'SIA record']:
    if fields.get(n, {}).get('required_when') != {'Change type': 'emergency'}:
        errors.append(f'an emergency change must record its {n.lower()}')

# (5) The intake and the change note job.
sia = yaml.safe_load(open(os.path.join(INFRA, 'pipeline', 'scripts', 'sia_classification.yaml'), encoding='utf-8'))
if not {'asset', 'emergency'} <= {s['id'] for s in sia['sources']}:
    errors.append('the Security Impact Analysis intake must take asset and emergency changes')
job = (yaml.safe_load(open(os.path.join(INFRA, 'pipeline', 'templates', 'sia-intake.gitlab-ci.yml'), encoding='utf-8')) or {}).get('change-note', {})
if not any('change_note.py' in s for s in job.get('script', [])) or 'merge_request_event' not in str(job.get('rules')) \
        or 'change-note.json' not in job.get('artifacts', {}).get('paths', []) or job.get('artifacts', {}).get('when') != 'always':
    errors.append('the intake template must run the change note check on every merge request and keep its result')

# (6) Post-change validation.
lz = open(os.path.join(INFRA, 'pipeline', 'templates', 'landing-zone.gitlab-ci.yml'), encoding='utf-8').read()
apply = lz.split('landing-zone-apply:', 1)[-1]
if apply.find('post_change_scan.py') < apply.find('apply -input=false') or 'post-change.json' not in apply:
    errors.append('the apply job must validate the applied plan against Azure Policy and keep the result')

# (7) Privileged citations.
priv = yaml.safe_load(open(os.path.join(INFRA, 'identity', 'privileged.yaml'), encoding='utf-8'))
pc = spec['privileged_citation']
if not (pc.get('pim_ticket_required') and priv['activation'].get('require_ticket_info')):
    errors.append('every PIM activation must ask for a ticket number')
dets = {d['name']: d for p in glob.glob(os.path.join(INFRA, 'splunk', 'detections', '*.yaml'))
        for d in yaml.safe_load(open(p, encoding='utf-8'))['detections']}
d = dets.get(pc['detection'])
prefixes = [re.match(r'([A-Z]+)-', x).group(1) for x in (spec['record_id'], pc['incident_record_id'])]
if not d:
    errors.append(f"no Splunk detection is named {pc['detection']}")
elif not all(p in d['search'] for p in prefixes) or 'PIM' not in d['search']:
    errors.append('the detection must check PIM activations for a change or incident record ID')

if errors:
    print('Change record check failed:\n  ' + '\n  '.join(errors))
    sys.exit(1)
print(f"Change record: {len(qs)} impact questions, {len(spec['test_environments'])} test environments, "
      f"{len(spec['board'])} board triggers, emergency review in {em['review_within_business_days']} business days, "
      'consistent with CMP Section 2, the template, the intake, the apply job, and PIM')
