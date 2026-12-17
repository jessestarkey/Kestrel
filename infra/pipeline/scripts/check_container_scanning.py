"""Check KESTREL's container scanning gate and its accepted vulnerabilities. AP-2.5.1 and AP-2.5.2.

The rules:
  (1) The gate's threshold is Critical and High, as the ASP sets, and every acceptance
      names an image repository KESTREL pulls from, one CVE, an approved decision, an
      expiry no more than a year from the decision, and a review date no more than 90
      days from it, the VPMP's limits for a Critical or High exception.
  (2) The template scans with GitLab's analyzer through Artifactory, runs the gate on its
      report, and signing waits for the gate.
  (3) Xray watches every image repository with the vulnerability policy.

Run from the repository root: python infra/pipeline/scripts/check_container_scanning.py [exceptions]
"""
import datetime as dt, os, re, sys
import yaml

# The VPMP's limits for a Critical or High exception. tools/vpmp/check.py confirms the
# plan still states them.
MAX_DAYS, REVIEW_DAYS = 366, 90
HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.dirname(INFRA)
ex = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(INFRA, 'policy', 'vulnerability-exceptions.yaml'), encoding='utf-8'))
errors = []

# (1) Threshold and acceptances.
asp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
if ex.get('threshold') != ['Critical', 'High'] or 'An open High finding from SAST, dependency, container, DAST, or ASD STIG scanning' not in asp:
    errors.append('the gate must refuse Critical and High findings, as the ASP sets')
log = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Control-Board-Decision-Log.md'), encoding='utf-8').read()
approved = set(re.findall(r'^\| (CCB-\d{4}-\d{3}) \|[^\n]*\| Approved \|', log, re.M))
images = yaml.safe_load(open(os.path.join(INFRA, 'artifactory', 'repositories.yaml'), encoding='utf-8'))['images']
prefixes = [images['local'] + '/'] + [f'{k}/{p}' for k, r in images['remotes'].items() for p in r['paths']]
for e in ex.get('accepted') or []:
    exp = e.get('expires')
    exp = dt.date.fromisoformat(str(exp)) if exp else None
    if not any(str(e.get('image', '')).startswith(p) for p in prefixes):
        errors.append(f"{e}: names an image repository KESTREL does not pull from")
    if not re.fullmatch(r'CVE-\d{4}-\d{4,}', str(e.get('cve', ''))):
        errors.append(f"{e}: names no single CVE")
    if e.get('decision') not in approved:
        errors.append(f"{e}: names no approved decision")
    if not exp:
        errors.append(f"{e}: needs an expiry date")
    else:
        when = dt.date.fromisoformat(re.search(rf"^\| {re.escape(e['decision'])} \| (\d{{4}}-\d{{2}}-\d{{2}})", log, re.M).group(1)) if e.get('decision') in approved else None
        if when and (exp - when).days > MAX_DAYS:
            errors.append(f"{e}: an acceptance may run at most a year from its decision")
    rev = e.get('review_by')
    rev = dt.date.fromisoformat(str(rev)) if rev else None
    when = re.search(rf"^\| {re.escape(str(e.get('decision')))} \| (\d{{4}}-\d{{2}}-\d{{2}})", log, re.M) if e.get('decision') in approved else None
    if not rev:
        errors.append(f"{e}: needs a review date")
    elif when and (rev - dt.date.fromisoformat(when.group(1))).days > REVIEW_DAYS:
        errors.append(f"{e}: must be reviewed within {REVIEW_DAYS} days of its decision")

# (2) The template.
tpl = open(os.path.join(INFRA, 'pipeline', 'templates', 'container-scanning.gitlab-ci.yml'), encoding='utf-8').read()
for need, why in [('template: Jobs/Container-Scanning.gitlab-ci.yml', 'include GitLab Container Scanning'),
                  ('CS_ANALYZER_IMAGE: artifactory.kestrel.mil/gitlab/security-products/container-scanning:', 'pull the analyzer through Artifactory'),
                  ('container_gate.py gl-container-scanning-report.json "$IMAGE"', 'run the gate on the report'),
                  ('needs: [build, container-gate]', 'make signing wait for the gate')]:
    if need not in tpl:
        errors.append(f'container scanning template: must {why}')

# (3) Xray.
tf = open(os.path.join(INFRA, 'xray', 'main.tf'), encoding='utf-8').read()
if 'resource "xray_watch" "images"' not in tf or 'for_each = local.image_repos' not in tf:
    errors.append('xray: a watch must rescan every image repository')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"containers refused at {' and '.join(ex['threshold'])} before signing, {len(ex.get('accepted') or [])} accepted vulnerabilities, "
      'and every image repository rescanned by Xray')
