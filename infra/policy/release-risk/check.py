"""Check the release risk model and the override register. AP-4.5.1 to AP-4.5.3.

The rules, from the AP-4.5 design and ASP Section 5:
  (1) The model's points and threshold are the ones ASP Section 5's score table and
      threshold paragraph state, and its blocking lists name the scanners the ASP names.
  (2) Every input names a SADD outcome and maps each of GitLab's six severities onto the
      program's scale, or to no score. A pending input says when it joins.
  (3) The gate template runs on the protected release runner, for tags only, cannot be
      allowed to fail, gathers its inputs without rescanning, needs every gate job the
      model names, and writes the decision record into the release bundle.
  (4) Each override has a unique ID, names a release and the findings it carries, and
      cites an acceptance in the risk acceptance register whose source is that release,
      of kind Vulnerability, under CCSD row 10. No override names a secret.

Run from the repository root: python infra/policy/release-risk/check.py [model.yaml [overrides.yaml [asp.md [acceptances.yaml]]]]
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
args = sys.argv[1:] + [None] * 4
model = yaml.safe_load(open(args[0] or os.path.join(HERE, 'model.yaml'), encoding='utf-8'))
overrides = yaml.safe_load(open(args[1] or os.path.join(HERE, 'overrides.yaml'), encoding='utf-8')).get('overrides') or []
asp = open(args[2] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
template = open(os.path.join(ROOT, 'infra', 'pipeline', 'templates', 'release-gate.gitlab-ci.yml'), encoding='utf-8').read()
register = yaml.safe_load(open(args[3] or os.path.join(ROOT, 'tools', 'risk', 'acceptances.yaml'), encoding='utf-8')).get('acceptances') or []
OUTCOMES = {o['id'] for o in json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))['outcomes']}
SEVERITIES = {'Critical', 'High', 'Medium', 'Low', 'Info', 'Unknown'}
NAMES = {'sast': 'SAST', 'dependency': 'dependency', 'container': 'container', 'dast': 'DAST', 'asd_stig': 'ASD STIG'}
errors = []

# (1) The ASP's numbers.
sec5 = re.search(r'^## 5\. .*?(?=^## )', asp, re.M | re.S).group(0)
rows = dict(re.findall(r'^\| (High|Medium|Low) from [^|]+ \| (\d+) \|$', sec5, re.M))
if {k: int(v) for k, v in rows.items()} != model['points']:
    errors.append(f'points {model["points"]} differ from the ASP\'s score table {rows}')
threshold = re.search(r'A release scoring (\d+) or less carries Very Low residual risk', sec5)
if not threshold or int(threshold[1]) != model['threshold']:
    errors.append(f'threshold {model["threshold"]} differs from the ASP\'s threshold paragraph')
high = re.search(r'^- An open High finding from ([^\n]+?) scanning$', sec5, re.M)
named = set(re.findall(r'ASD STIG|SAST|dependency|container|DAST', high[1])) if high else set()
if named != {NAMES[i] for i in model['disqualifying']['high_from']}:
    errors.append(f'high_from {model["disqualifying"]["high_from"]} differs from the ASP\'s blocking list')
ids = [i['id'] for i in model['inputs']]
if set(model['disqualifying']['critical_from']) != set(ids):
    errors.append('an open Critical finding from any scanner blocks, so critical_from must name every input')

# (2) Inputs.
for i in model['inputs']:
    if i.get('outcome') not in OUTCOMES:
        errors.append(f'{i["id"]}: names {i.get("outcome")}, which is not a SADD outcome')
    if set(i.get('map') or {}) != SEVERITIES:
        errors.append(f'{i["id"]}: must map each of {sorted(SEVERITIES)}')
    for s in (i.get('map') or {}).values():
        if s is not None and s not in model['scale']:
            errors.append(f'{i["id"]}: maps onto {s}, which is not on the scale')
for i in model['disqualifying']['high_from'] + model['disqualifying']['never_overridden']:
    if i not in ids and i not in ('evidence', 'gate_jobs'):
        errors.append(f'{i}: is named in disqualifying but is not an input')

# (3) The template.
for need, why in (('tags: [release]', 'runs on the protected release runner'), ('- if: $CI_COMMIT_TAG', 'runs for release tags only'),
                  ('allow_failure: false', 'cannot be allowed to fail'), ('release_gate_inputs.py', 'gathers the reports the scans wrote'),
                  ('release_gate.py', 'runs the gate'), ('--out "$BUNDLE_DIR/release-decision.json"', 'writes the decision into the bundle')):
    if need not in template:
        errors.append(f'the gate template must show it {why}: {need}')
for job in model['disqualifying']['gate_jobs']:
    if not re.search(rf'^#\s+- {re.escape(job)}$', template, re.M):
        errors.append(f'the gate template must show the gate needing {job}, which the model names as a gate job')
if re.search(r'^\s+- [^#\n]*\b(semgrep|kics|trivy|syft)\b', template, re.M):
    errors.append('the gate template must not run a scanner of its own')

# (4) Overrides.
accs = {e.get('id'): e for e in register}
oids = [o.get('id') for o in overrides]
for o in overrides:
    where = o.get('id') or '(no id)'
    if not re.fullmatch(r'OVR-\d{4}-\d{3}', str(where)) or oids.count(where) != 1:
        errors.append(f'{where}: needs a unique ID of the form OVR-YYYY-NNN')
    if not (o.get('project') and o.get('release') and o.get('findings')):
        errors.append(f'{where}: names its project, release, and the findings it carries')
    acc = accs.get(o.get('acceptance'))
    if acc is None:
        errors.append(f'{where}: cites {o.get("acceptance")}, which is not in the risk acceptance register')
    else:
        src = acc.get('source') or {}
        if src.get('kind') != 'Vulnerability' or src.get('ref') != f'{o.get("project")}@{o.get("release")}' or 10 not in (acc.get('ccsd_rows') or []):
            errors.append(f'{where}: its acceptance must be of kind Vulnerability, for {o.get("project")}@{o.get("release")}, under CCSD row 10')
    for k in o.get('findings') or []:
        if str(k).split('|')[0] in model['disqualifying']['never_overridden']:
            errors.append(f'{where}: names {k}, which no override may carry')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
pending = [i['id'] for i in model['inputs'] if i.get('pending')]
print(f'Release risk model {model["version"]}: {len(ids)} inputs ({", ".join(pending) or "none"} pending), threshold {model["threshold"]}, '
      f'matching ASP Section 5, with {len(overrides)} override(s), each under its acceptance')
