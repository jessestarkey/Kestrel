"""Check KESTREL's dependency review criteria and the gate that applies them. AP-2.8.1 to AP-2.8.3.

The rules:
  (1) Each license sits in one decision only, and the ASP's license table names the same
      license families in the same decisions. A component with no license is refused.
  (2) Each provenance criterion says what checks it, and each numeric threshold has its
      value. The ASP's provenance table states the same criteria, thresholds, and
      checkers. Exceptions go through Risk Acceptance Process.
  (3) The Xray policies are built from this file, fail the merge request, and watch
      every package repository Artifactory serves.
  (4) The merge request job runs on every ecosystem's manifests, audits against the
      watch, and fails on a violation, signing in with GitLab's ID token. GitLab's
      scanner images come through Artifactory.
  (5) The license policy's annual review and the criteria's semi-annual review each have
      a scheduled cycle.

Run from the repository root: python infra/policy/dependencies/check.py [criteria]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.dirname(INFRA)
c = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'criteria.yaml'), encoding='utf-8'))
asp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
errors = []

# (1) Licenses.
lic = c['licenses']
groups = {k: set(v) for k, v in lic.items() if isinstance(v, list)}
seen = {}
for g, ids in groups.items():
    for i in ids:
        if i in seen:
            errors.append(f'{i}: listed as both {seen[i]} and {g}')
        seen[i] = g
if lic.get('unknown') != 'refused':
    errors.append('a component with no license or an unknown one must be refused')
FAMILY = {'MIT': 'MIT', 'BSD': 'BSD', 'Apache': 'Apache 2.0', 'ISC': 'ISC', 'PSF': 'Python Software Foundation',
          'Python': 'Python Software Foundation', 'MPL': 'MPL 2.0', 'LGPL': 'LGPL', 'EPL': 'EPL', 'GPL': 'GPL',
          'BUSL': 'BUSL', 'AGPL': 'AGPL', 'SSPL': 'SSPL'}
ROW = {'accepted': 'Accepted', 'counsel_review': 'Reviewed by program counsel', 'refused_where_served': 'Refused'}
for g, row in ROW.items():
    m = re.search(rf'^\| {re.escape(row)} \| ([^|]+) \|', asp, re.M)
    if not m:
        errors.append(f'the ASP has no {row} row')
        continue
    asp_row = m.group(1)
    fams = set()
    for i in groups.get(g, []):
        key = re.match(r'[A-Za-z]+', i).group(0)
        if key not in FAMILY:
            errors.append(f'{i}: a license family the ASP does not name in any decision')
        else:
            fams.add(FAMILY[key])
    for f in sorted(fams):
        if not re.search(rf'(?<![A-Za-z]){re.escape(f)}', asp_row):
            errors.append(f'{f}: the criteria list it as {g}, but the ASP\'s {row} row does not')
    for f in sorted(set(FAMILY.values()) - fams):
        if re.search(rf'(?<![A-Za-z]){re.escape(f)}(?![A-Za-z])', asp_row) and not (f == 'GPL' and 'LGPL' in asp_row and 'GPL family' not in asp_row):
            errors.append(f'{f}: the ASP\'s {row} row names it, but the criteria do not list it as {g}')

# (2) Provenance.
CHECKERS = {'artifactory': 'Artifactory', 'xray': 'Xray', 'quarantine': 'quarantine window', 'reviewer': 'Security Team reviewer'}
table = asp.split('| Criterion | Threshold | Checked by |')[1].split('\n\n')[0] if '| Criterion | Threshold | Checked by |' in asp else ''
rows = [r for r in table.splitlines()[2:] if r.startswith('|')]
if len(rows) != len(c['provenance']):
    errors.append(f"the ASP's provenance table has {len(rows)} criteria, the criteria file {len(c['provenance'])}")
for p in c['provenance']:
    if p.get('evaluated_by') not in CHECKERS:
        errors.append(f"{p['id']}: must say what checks it")
        continue
    if re.search(r'\d', p['threshold']) and 'value' not in p:
        errors.append(f"{p['id']}: a numeric threshold needs its value")
    if 'value' in p:
        v = str(p['value'])
        hit = [r for r in rows if re.search(rf'(?<![\w.-]){re.escape(v)}(?![\w.])', r)]
        if not hit:
            errors.append(f"{p['id']}: the ASP's provenance table does not state {v}")
        elif CHECKERS[p['evaluated_by']] not in hit[0]:
            errors.append(f"{p['id']}: the ASP says something other than the {CHECKERS[p['evaluated_by']]} checks it")
if c.get('exception_path') != 'RK-1.4' or 'Risk Acceptance Process (`RK-1.4`)' not in asp:
    errors.append('exceptions must go through Risk Acceptance Process, RK-1.4, as the ASP says')

# (3) Xray.
tf = open(os.path.join(INFRA, 'xray', 'main.tf'), encoding='utf-8').read()
for need in ('policy/dependencies/criteria.yaml', 'artifactory/repositories.yaml', 'allowed_licenses = local.criteria.licenses.accepted',
             'malicious_package = true', 'committers_less_than = local.prov["committers"].value'):
    if need not in tf:
        errors.append(f'xray: the policies must use {need}')
if tf.count('fail_pull_request = true') < 4:
    errors.append('xray: every rule must fail the merge request')

# (4) The merge request job.
job = open(os.path.join(INFRA, 'pipeline', 'templates', 'dependency-review.gitlab-ci.yml'), encoding='utf-8').read()
MANIFESTS = {'go': ['go.mod', 'go.sum'], 'pypi': ['requirements*.txt', 'pyproject.toml'], 'npm': ['package.json', 'package-lock.json'],
             'maven': ['pom.xml'], 'cargo': ['Cargo.toml', 'Cargo.lock']}
eco = yaml.safe_load(open(os.path.join(INFRA, 'artifactory', 'repositories.yaml'), encoding='utf-8'))['ecosystems']
for e in eco.values():
    for m in MANIFESTS.get(e['package_type'], [e['package_type']]):
        if f'"**/{m}"' not in job:
            errors.append(f"dependency review: does not run when {m} changes")
for need in ('jf audit --watches kestrel-dependency-review --fail=true', 'id_tokens:', '--oidc-provider-type GenericOidc',
             'SECURE_ANALYZERS_PREFIX: artifactory.kestrel.mil/gitlab/security-products'):
    if need not in job:
        errors.append(f'dependency review: must include {need}')

# (5) The review cycles.
rec = open(os.path.join(ROOT, 'tools', 'github', 'recurring.py'), encoding='utf-8').read()
for act, cadence in (('AP-2.8.2', 'Periodic (Annual)'), ('AP-2.8.3', 'Periodic (Semi-Annual)')):
    m = re.search(rf"'{re.escape(act)}': \{{(.*?)\n    \}},", rec, re.S)
    if not m or cadence not in m.group(1):
        errors.append(f'{act}: needs a scheduled {cadence.lower()} review cycle')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(seen)} licenses in {len(groups)} decisions and {len(c['provenance'])} provenance criteria, matching the ASP, "
      'built into Xray, and enforced on every ecosystem\'s manifests at merge')
