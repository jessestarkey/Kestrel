"""Check KESTREL's DLP rule set, insider risk scoring, and rights protection. DA-1.5.1 to
DA-1.5.4 and DA-1.6.1 to DA-1.6.3.

The rules:
  (1) Paths. Every path names system description flows, a phase, and where it is
      enforced, and carries at least one rule.
  (2) Rules. Each names a known path, kind, and mode. A label rule reads only label set
      rows, and a configuration rule's setting is in the repository. A block rule names
      the control it rests on or its promotion record.
  (3) Exceptions. The exception process names both approvers and a term of 30 days or
      less, every recorded exception names a known rule and ends within it, and the
      policy exception index lists the register.
  (4) Insider risk. The view scores every indicator at its weight, flags at the
      threshold, and opens only to the reviewers' role, and DMP Section 3 states the
      retention and reviewers.
  (5) Rights. Only row 4 records released REL TO a nation are wrapped, with view and
      print alone, an offline window and an expiry the DMP states, Office formats only, and
      a quarterly exercise whose records show both refusals.
  (6) The DMP's Appendix lists every rule with its path and mode, and the data security
      dashboard reads the DLP decisions, the scan, and findings that exist.

Run from the repository root: python infra/dlp/check.py [rules] [rights] [dmp-page]
"""
import datetime, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INFRA = os.path.join(ROOT, 'infra')
args = sys.argv[1:] + [None] * 3


def y(*p):
    return yaml.safe_load(open(os.path.join(*p), encoding='utf-8'))


rules = yaml.safe_load(open(args[0] or os.path.join(HERE, 'rules.yaml'), encoding='utf-8'))
rights = yaml.safe_load(open(args[1] or os.path.join(HERE, 'rights.yaml'), encoding='utf-8'))
dmp = open(args[2] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Data-Management-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
risk = y(HERE, 'insider-risk.yaml')
exercises = y(HERE, 'rights-exercises.yaml')
labels = y(INFRA, 'catalog', 'labels.yaml')
sysdesc = open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read()
flows = set(re.findall(r'^\| (F\d+) \|', sysdesc, re.M))
exc_index = y(ROOT, 'tools', 'exceptions', 'register.yaml')
errors = []
MODES = {'monitor', 'warn', 'block'}
KINDS = {'label', 'pattern', 'configuration'}
ROWS = {str(r) for r in labels['rows']}

# (1) Paths.
paths = rules['paths']
for pid, p in paths.items():
    if not p.get('flows') or set(p['flows']) - flows:
        errors.append(f"{pid}: names flows {sorted(set(p.get('flows') or []) - flows) or 'none'} the system description lacks")
    if p.get('phase') not in (1, 2, 3) or not p.get('enforced_by'):
        errors.append(f'{pid}: a path names its phase and where it is enforced')
    if not any(r['path'] == pid for r in rules['rules']):
        errors.append(f'{pid}: a path with no rule, so nothing watches it')

# (2) Rules.
ids = set()
for r in rules['rules']:
    rid = r.get('id')
    if rid in ids:
        errors.append(f'{rid}: two rules share an ID')
    ids.add(rid)
    if r.get('path') not in paths or r.get('kind') not in KINDS or r.get('action') not in MODES:
        errors.append(f'{rid}: names a known path, kind, and mode')
    if not r.get('violation') or not r.get('notify'):
        errors.append(f'{rid}: says what a violation is and who is told')
    c = r.get('condition') or {}
    if r.get('kind') == 'label':
        if set(c) - {'labels_required', 'rows', 'releasable_to_requester'} or not c:
            errors.append(f'{rid}: a label rule uses only the conditions decide.py knows')
        if set(c.get('rows') or []) - ROWS:
            errors.append(f'{rid}: reads rows the label set lacks')
    if r.get('kind') == 'pattern' and (not c or set(c) - {'markings', 'words'}):
        errors.append(f'{rid}: a pattern rule looks for markings or words')
    if r.get('kind') == 'configuration':
        s = r.get('setting') or {}
        f = os.path.join(ROOT, s.get('file', '')) if s.get('file') else None
        if not f or not os.path.isfile(f) or s.get('has', '\0') not in open(f, encoding='utf-8').read():
            errors.append(f"{rid}: its setting is not in {s.get('file')}")
    if r.get('action') == 'block' and not (r.get('basis') or r.get('promoted')):
        errors.append(f'{rid}: a block rule names the control it rests on or its promotion record')
for m in rules['markings']:
    try:
        re.compile(m)
    except re.error:
        errors.append(f'marking {m!r} is not a valid pattern')
if not os.path.isfile(os.path.join(ROOT, rules['words'])):
    errors.append(f"{rules['words']}: the word list does not exist")

# (3) Exceptions.
ep = rules['exception_process']
if len(ep.get('approvers') or []) < 2 or int(ep.get('max_days') or 99) > 30:
    errors.append('a DLP exception needs the data owner and the Security Team, and ends within 30 days')
for x in rules.get('exceptions') or []:
    if x.get('rule') not in ids:
        errors.append(f"{x.get('id')}: an exception to a rule that does not exist")
    try:
        span = (datetime.date.fromisoformat(str(x['ends'])) - datetime.date.fromisoformat(str(x['approved']))).days
        if span > ep['max_days']:
            errors.append(f"{x.get('id')}: runs {span} days, past the {ep['max_days']}-day term")
    except (KeyError, ValueError):
        errors.append(f"{x.get('id')}: an exception names its approval and end dates")
if not any(g['file'] == 'infra/dlp/rules.yaml' and g['path'] == 'exceptions' for g in exc_index['registers']):
    errors.append('the policy exception index does not list the DLP exceptions')

# (4) Insider risk.
view = y(INFRA, 'splunk', 'dashboards', 'insider-risk.yaml')
text = '\n'.join(p['search'] for row in view['rows'] for p in row)
for i in risk['indicators']:
    if not re.search(rf"s_{i['id']}=if\([^)]*\), {i['weight']}, 0\)|s_{i['id']}=if\([^,]*, {i['weight']}, 0\)", text):
        errors.append(f"{i['id']}: the insider risk view does not score it at {i['weight']}")
if f"score >= {risk['threshold']}" not in text:
    errors.append(f"the insider risk view does not flag at {risk['threshold']}")
if view.get('id') != risk['view'] or set(view.get('readers') or []) != {'admin', risk['role']}:
    errors.append('the insider risk view opens only to admin and the reviewers\' role')
sec3 = re.search(r'## 3\. Insider Risk Monitoring.*?(?=\n---)', dmp, re.S)
sec3 = sec3.group(0) if sec3 else ''
if risk['retention_days'] != 365 or 'one year' not in sec3:
    errors.append('DMP Section 3 does not keep scores for the one year the scoring keeps them')
for who in ('Security Team lead', 'ISSM', 'PSO'):
    if who not in sec3:
        errors.append(f'DMP Section 3 does not name {who} among who may see a score')
if f"**Threshold.** {risk['threshold']}" not in sec3 and f"threshold of {risk['threshold']}" not in sec3:
    errors.append('DMP Section 3 does not state the threshold')

# (5) Rights.
sc, lb, bd = rights['scope'], rights['labels'], rights['binding']
l01 = next((r for r in rules['rules'] if r.get('condition', {}).get('releasable_to_requester')), None)
if sc['rows'] != ['4'] or sc['dissemination'] != 'REL TO' or not l01:
    errors.append('only row 4 records released REL TO a nation are wrapped, and the partner API blocks the rest')
if set(lb['rights']) != {'VIEW', 'PRINT'} or {'EXTRACT', 'FORWARD', 'EDIT'} - set(lb['withheld']):
    errors.append('a partner may only view and print a wrapped report')
sec4 = re.search(r'## 4\. Rights Management and Release Review.*?(?=\n---)', dmp, re.S)
sec4 = sec4.group(0) if sec4 else ''
if f"Offline access for {lb['offline_days']} days" not in sec4:
    errors.append('DMP Section 4 does not state the offline window rights.yaml sets')
if int(lb['expiry']['max_days']) > 365 or f"at most {lb['expiry']['max_days']} days" not in sec4:
    errors.append('a release expires within a year, as DMP Section 4 states')
if bd['formats'] != ['.docx'] or not bd.get('refuse_other_formats'):
    errors.append('only Word documents are wrapped, since track and revoke covers Office files only')
if 'infra/dlp/rights.yaml' not in sec4:
    errors.append('DMP Section 4 does not point to the rights register')
ex = rights['revocation']['exercise']
if ex.get('cadence') != 'Periodic (Quarterly)' or exercises.get('cadence') != ex['cadence'] or not lb.get('test_label'):
    errors.append('the revocation exercise runs each quarter with its own test label')
for c in exercises.get('cycles') or []:
    rv, xp = c.get('revoked') or {}, c.get('expired') or {}
    if not (rv.get('refused_online') is True and rv.get('refused_offline_after_window') is True and xp.get('refused') is True):
        if not c.get('finding'):
            errors.append(f"{c.get('quarter')}: a refusal did not happen and no finding is recorded")

# (6) The DMP's Appendix and the dashboard.
app = re.search(r'## Appendix: Reference Data.*?(?=\n---)', dmp, re.S)
app = app.group(0) if app else ''
for r in rules['rules']:
    if not re.search(rf"^\| {r['id']} \| {r['path']} \| [^|]+ \| {r['action'].capitalize()} \|", app, re.M):
        errors.append(f"{r['id']}: the DMP's Appendix does not list it with its path and mode")
if 'infra/dlp/rules.yaml' not in app:
    errors.append("the DMP's Appendix does not point to the rule set")
dash = y(INFRA, 'splunk', 'dashboards', 'data-security-posture.yaml')
dtext = '\n'.join(p['search'] for row in dash['rows'] for p in row)
for need in ('kestrel:dlp:decision', 'kestrel:encryption:scan', 'classified', 'encrypted_as_required'):
    if need not in dtext:
        errors.append(f'the data security dashboard does not read {need}')
names = {d['name'] for f in os.listdir(os.path.join(INFRA, 'splunk', 'detections')) for d in y(INFRA, 'splunk', 'detections', f)['detections']}
for n in re.findall(r'"([^"]+)"', (re.search(r'rule_name IN \(([^)]*)\)', dtext) or [None, ''])[1]):
    if n not in names:
        errors.append(f'the data security dashboard counts findings of {n!r}, which is no detection')

if errors:
    sys.exit('\n'.join(errors))
print(f"{len(rules['rules'])} DLP rules on {len(paths)} paths, {len(risk['indicators'])} insider risk indicators at a threshold of "
      f"{risk['threshold']}, and partner releases wrapped view and print only, revoked and expired each quarter")
