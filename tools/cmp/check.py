"""Check the CMP's configuration items, baselines, and approval. DI-6.1.1 and DI-6.1.2.

The rules:
  (1) Every configuration item class says what it holds, how an item is identified, and
      where its authoritative copy lives, and has at least one baseline.
  (2) Every baseline has a unique ID, a known class, an owning performer team, and a CMP
      section that exists.
  (3) A built baseline's files exist, and the step that checks it runs in the Validate
      infrastructure workflow. A pending baseline names the phase that brings it.
  (4) The CMP's roles table names the Configuration Control Board as approver and every
      team that writes a section, and the CMP shows the tables wiki.py writes.
  (5) Once the CMP reaches version 1.0, its Approval section names the Configuration
      Control Board and a decision, its approval date is the date of the version history
      row for that version, and it sets where the plan is stored, who receives it, and who
      may change it.

Run from the repository root: python tools/cmp/check.py [baselines.yaml [cmp.md]]
"""
import json, os, re, subprocess, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None, None]
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'baselines.yaml'), encoding='utf-8'))
cmp_path = args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md')
cmp = open(cmp_path, encoding='utf-8').read()
workflow = open(os.path.join(ROOT, '.github', 'workflows', 'validate.yml'), encoding='utf-8').read()
deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
TEAMS = {re.split(r',| \(', o['team'])[0] for o in deps['outcomes']}
sections = {int(n) for n in re.findall(r'^## (\d+)\. ', cmp, re.M)}
errors = []

# (1) Classes.
classes = {c.get('id'): c for c in reg.get('classes') or []}
for cid, c in classes.items():
    for k in ('name', 'examples', 'identified_by', 'authoritative'):
        if not c.get(k):
            errors.append(f'class {cid}: missing {k}')
baselines = reg.get('baselines') or []
for cid in classes:
    if not any(b.get('class') == cid for b in baselines):
        errors.append(f'class {cid}: has no baseline, built or pending')

# (2) and (3) Baselines.
ids = [b.get('id') for b in baselines]
for b in baselines:
    where = b.get('id') or '(no id)'
    if ids.count(b.get('id')) != 1:
        errors.append(f'{where}: needs a unique ID')
    if b.get('class') not in classes:
        errors.append(f'{where}: class {b.get("class")} is not a configuration item class')
    if b.get('owner') not in TEAMS:
        errors.append(f'{where}: owner {b.get("owner")} is not a performer team the SIP assigns work to')
    if b.get('cmp_section') not in sections:
        errors.append(f'{where}: CMP Section {b.get("cmp_section")} does not exist')
    if b.get('status') == 'built':
        if not b.get('held_in'):
            errors.append(f'{where}: a built baseline names the files that hold it')
        for p in b.get('held_in') or []:
            if not os.path.exists(os.path.join(ROOT, p)):
                errors.append(f'{where}: {p} does not exist')
        if not b.get('checked_by') or b['checked_by'] not in workflow:
            errors.append(f'{where}: its check "{b.get("checked_by")}" does not run in the Validate infrastructure workflow')
    elif b.get('status') == 'pending':
        if not re.match(r'Phase [2-4]', str(b.get('from') or '')):
            errors.append(f'{where}: a pending baseline names the phase that brings it')
    else:
        errors.append(f'{where}: status must be built or pending')

# (4) Roles and generated tables.
roles = cmp.split('## Roles and Configuration Items', 1)
if len(roles) < 2:
    errors.append('CMP: has no Roles and Configuration Items section')
else:
    body = roles[1].split('\n## ', 1)[0]
    for who in ('Configuration Control Board', 'Platform Team', 'Fleet Operations', 'IT Operations', 'Security Team'):
        if f'| {who}' not in body:
            errors.append(f'CMP: the roles table does not name the {who}')
r = subprocess.run([sys.executable, os.path.join(HERE, 'wiki.py'), '--check'] + ([args[0], cmp_path] if args[0] else []),
                   capture_output=True, text=True)
if r.returncode:
    errors.append('CMP: ' + (r.stdout + r.stderr).strip())

# (5) Approval and plan control.
version = re.search(r'^\| CMP Version \| ([0-9.]+) \|', cmp, re.M)
if version and tuple(int(x) for x in version.group(1).split('.')) >= (1, 0):
    v = version.group(1)
    row = re.search(rf'^\| {re.escape(v)} \| ([^|]+) \|', cmp, re.M)
    appr = cmp.split('## Approval', 1)[-1].split('\n---', 1)[0]
    when = re.search(r'^\*\*Approval Date:\*\* (\S+?)\.?$', appr, re.M)
    if 'Configuration Control Board' not in appr.split('**Circulated To:**')[0] or not re.search(r'CCB-(\d{4}-\d{3}|PENDING)', appr):
        errors.append('CMP: the Approval section must name the Configuration Control Board and its decision')
    if not row or not when or row.group(1).strip() != when.group(1):
        errors.append(f'CMP: the approval date must be the date of version {v} in the version history')
    for field in ('Stored In', 'Distribution', 'Modification Rights'):
        if f'**{field}:**' not in appr:
            errors.append(f'CMP: the Approval section must set {field}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
built = sum(1 for b in baselines if b.get('status') == 'built')
print(f'CMP: {len(classes)} configuration item classes, {built} built baselines each checked in the workflow, '
      f'{len(baselines) - built} pending, version {version.group(1) if version else "unknown"}')
