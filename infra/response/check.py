"""Check KESTREL's incident response runbooks and the threat protection binding. RS-1.1.1
to RS-1.1.3, and the IRP's review record. RS-4.1.3.

The rules:
  (1) Binding. The findings come from a source Splunk collects, every Defender plan the
      landing zone enables is bound, the record carries the alert and resource IDs, the
      incident record drives the finding's state both ways, and every finding pattern
      selects a cloud runbook that exists.
  (2) Actions. Each says what it does and how. A SOAR action runs under an IRP Section 5
      row, word for word. A manual action names a group the identity baseline defines,
      and a pipeline action names no person.
  (3) Runbooks. Each has a unique ID, a class, an executing team, and an IRP version the
      IRP's history records. All five phases have steps, and each step invokes a known
      action or names a known group and what it does.
  (4) Coverage. Every cloud runbook is selected by a finding pattern. Every AI incident
      type in IRP Section 2 has exactly one AI runbook, and every AI runbook's triage
      finds every deployment of the affected version first.
  (5) The Incident Response Runbooks page is the one wiki.py renders from this register.
  (6) The IRP is reviewed each year, and its Periodic Review section lists every trigger
      the review record names. Each review read a version the IRP's history records, and
      each finding names its section and its correction, made or declined. Every runbook
      carries the latest version a review read, or a later one. RS-4.1.3.

Run from the repository root:
  python infra/response/check.py [runbooks] [threat-protection] [irp-page] [runbooks-page] [irp-reviews]
"""
import fnmatch, glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
sys.path.insert(0, HERE)
import wiki  # noqa: E402

args = sys.argv[1:] + [None] * 5
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'runbooks.yaml'), encoding='utf-8'))
tp = yaml.safe_load(open(args[1] or os.path.join(HERE, 'threat-protection.yaml'), encoding='utf-8'))
irp = open(args[2] or os.path.join(WIKI, 'Incident-Response-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
page_path = args[3] or os.path.join(WIKI, 'Incident-Response-Runbooks.md')
reviews = yaml.safe_load(open(args[4] or os.path.join(HERE, 'irp-reviews.yaml'), encoding='utf-8'))
sources = {s['id'] for s in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'sources.yaml'), encoding='utf-8'))['sources']}
groups = {g['group'] for g in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'roles.yaml'), encoding='utf-8'))['groups']}
TEAMS = {'Security Team', 'Platform Team', 'IT Operations', 'Data Team', 'ML Team', 'Fleet Operations'}
PHASES = ['triage', 'contain', 'collect', 'eradicate', 'restore']
RUNS = {'soar-unattended', 'soar-approval', 'manual', 'pipeline'}
errors = []

# The Defender plans the landing zone enables, from every root's defender.tf.
plans = set()
for tf in glob.glob(os.path.join(ROOT, 'infra', 'landing-zone', '*', 'defender.tf')):
    text = open(tf, encoding='utf-8').read()
    plans |= set(re.findall(r'resource_type\s*=\s*"(\w+)"', text))
    for lst in re.findall(r'toset\(\[([^\]]*)\]\)', text):
        plans |= set(re.findall(r'"(\w+)"', lst))


def section(num):
    m = re.search(rf'^## {num}\. .*?(?=^## |\Z)', irp, re.S | re.M)
    return m.group(0) if m else ''


def first_cells(text):
    return [c.strip() for c in re.findall(r'^\| ([^|]+?) \|', text, re.M) if not set(c.strip()) <= {'-'}]


irp_rows = set(first_cells(section(5))) - {'Action', 'Asset'}
hist = irp.split('### Version History', 1)[-1].split('\n\n**', 1)[0]
irp_versions = set(re.findall(r'^\| (\d+\.\d+) \|', hist, re.M))
ai_block = section(2).split('**AI incident types.**', 1)[-1].split('\n\n**', 1)[0]
ai_types = set(first_cells(ai_block)) - {'Incident type'}

runbooks = reg.get('runbooks') or []
ids = [r.get('id') for r in runbooks]
actions = tp.get('actions') or {}

# (1) The binding.
b = tp.get('binding') or {}
if b.get('source') not in sources:
    errors.append(f"binding: source {b.get('source')} is not a Splunk source")
if set(b.get('plans') or []) != plans:
    errors.append(f"binding: binds plans {sorted(b.get('plans') or [])}, but the landing zone enables {sorted(plans)}")
for f in ('defender_alert_id', 'resource_id', 'subscription'):
    if f not in (b.get('record_fields') or {}):
        errors.append(f'binding: the incident record must carry {f}')
sync = b.get('state_sync') or {}
for k in ('on_declared', 'on_closed', 'provider_closed_first'):
    if not sync.get(k):
        errors.append(f'binding: state_sync needs {k}')
cloud_ids = {r['id'] for r in runbooks if r.get('class') == 'cloud'}
selected = set()
for p in b.get('runbook_for') or []:
    if p.get('runbook') not in cloud_ids:
        errors.append(f"binding: pattern {p.get('match')} selects {p.get('runbook')}, which is no cloud runbook")
    selected.add(p.get('runbook'))

# (2) The actions.
for aid, a in actions.items():
    if not a.get('does') or not a.get('how'):
        errors.append(f'{aid}: an action says what it does and how')
    runs = a.get('runs')
    if runs not in RUNS:
        errors.append(f'{aid}: runs must be one of {sorted(RUNS)}')
    elif runs.startswith('soar'):
        if a.get('irp_row') not in irp_rows:
            errors.append(f"{aid}: a SOAR action must run under an IRP Section 5 row, and '{a.get('irp_row')}' is not one")
    elif runs == 'manual':
        if a.get('group') not in groups:
            errors.append(f"{aid}: a manual action names a group in roles.yaml, and {a.get('group')} is not one")
    elif a.get('group'):
        errors.append(f'{aid}: a pipeline action names no group')

# (3) Each runbook.
for r in runbooks:
    rid = r.get('id', '?')
    if ids.count(rid) > 1:
        errors.append(f'{rid}: duplicate runbook ID')
    if r.get('class') not in ('cloud', 'ai'):
        errors.append(f'{rid}: class must be cloud or ai')
    if r.get('team') not in TEAMS:
        errors.append(f"{rid}: team {r.get('team')} is not a KESTREL team")
    if not r.get('title') or not r.get('raised_by'):
        errors.append(f'{rid}: needs its title and what raises it')
    if str(r.get('irp_version')) not in irp_versions:
        errors.append(f"{rid}: IRP version {r.get('irp_version')} is not in the IRP's history")
    ph = r.get('phases') or {}
    for p in PHASES:
        if not ph.get(p):
            errors.append(f'{rid}: phase {p} has no steps')
    for p, steps in ph.items():
        if p not in PHASES:
            errors.append(f'{rid}: unknown phase {p}')
        for s in steps or []:
            if 'action' in s:
                if s['action'] not in actions:
                    errors.append(f"{rid}: {p} invokes unknown action {s['action']}")
            elif s.get('by') not in groups or not s.get('do'):
                errors.append(f"{rid}: {p} step needs a group in roles.yaml and what it does, not {s.get('by')}")

# (4) Coverage.
for rid in sorted(cloud_ids - selected):
    errors.append(f'{rid}: no finding pattern selects this cloud runbook')
ai = [r for r in runbooks if r.get('class') == 'ai']
covered = [r.get('incident_type') for r in ai]
for t in sorted(ai_types):
    if covered.count(t) != 1:
        errors.append(f"IRP Section 2's AI incident type '{t}' needs exactly one AI runbook, and has {covered.count(t)}")
for r in ai:
    if r.get('incident_type') not in ai_types:
        errors.append(f"{r['id']}: incident type '{r.get('incident_type')}' is not in IRP Section 2's AI table")
    if not any(s.get('action') == 'registry-lookup' for s in (r.get('phases') or {}).get('triage') or []):
        errors.append(f"{r['id']}: triage must find every deployment of the affected version (registry-lookup)")

# (5) The page.
want = wiki.render(reg, tp)
have = open(page_path, encoding='utf-8').read().replace('\r\n', '\n') if os.path.exists(page_path) else ''
if have != want:
    errors.append('the Incident Response Runbooks page differs from the register; run python infra/response/wiki.py')

# (6) The IRP's reviews.
def ver(v):
    return tuple(int(x) for x in str(v).split('.'))


if reviews.get('cadence') != 'annual':
    errors.append('IRP reviews: the IRP is reviewed each year')
periodic = irp.split('## Periodic Review and Revision', 1)[-1]
for t in reviews.get('triggers') or []:
    if t not in periodic:
        errors.append(f"IRP reviews: the IRP's Periodic Review section must list the trigger '{t}'")
read = []
for rv in reviews.get('reviews') or []:
    v = str(rv.get('irp_version'))
    if v not in irp_versions:
        errors.append(f'IRP reviews: a review read version {v}, which the IRP history does not record')
        continue
    read.append(v)
    if not rv.get('by') or not rv.get('date'):
        errors.append(f'IRP reviews: the review of {v} needs its date and who held it')
    for f in rv.get('findings') or []:
        if not f.get('section') or not f.get('finding') or not f.get('correction') or f.get('status') not in ('made', 'declined'):
            errors.append(f"IRP reviews: a finding on {v} needs its section, its correction, and a status of made or declined")
if read:
    latest = max(read, key=ver)
    for r in runbooks:
        if str(r.get('irp_version')) in irp_versions and ver(r['irp_version']) < ver(latest):
            errors.append(f"{r.get('id')}: last reviewed with IRP {r['irp_version']}, older than the {latest} the latest review read")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(cloud_ids)} cloud and {len(ai)} AI runbooks, {len(actions)} actions, {len(plans)} Defender plans bound, '
      f'and the runbooks page matches.')
