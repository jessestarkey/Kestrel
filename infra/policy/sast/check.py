"""Check KESTREL's SAST gate, ruleset, and false-positive baseline. AP-2.3.1 to AP-2.3.3.

The rules:
  (1) Every language the ASP approves is covered by a named analyzer, and the template
      runs GitLab SAST and Advanced SAST, the only analyzer for Rust, through Artifactory.
  (2) Every rule disabled in the ruleset has a baseline entry with its reason, the
      Security Team approver, and a review date, and every entry matches a disabled rule.
  (3) The approval policy blocks any new Critical or High SAST finding on protected
      branches until the PMO ISSE approves, counts dismissed findings too, and allows none.
  (4) The ASP states the same threshold, and the baseline has a quarterly review cycle.

Run from the repository root: python infra/policy/sast/check.py [baseline] [ruleset] [policy]
"""
import datetime as dt, os, re, sys, tomllib
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.dirname(INFRA)
args = sys.argv[1:] + [None] * 3
base = yaml.safe_load(open(args[0] or os.path.join(HERE, 'baseline.yaml'), encoding='utf-8'))
rules = tomllib.load(open(args[1] or os.path.join(INFRA, 'gitlab', 'sast-ruleset.toml'), 'rb'))
pol = yaml.safe_load(open(args[2] or os.path.join(INFRA, 'gitlab', 'security-policies', 'policy.yml'), encoding='utf-8'))
asp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
errors = []

# (1) Coverage and the template.
table = asp.split('| Language | Use |')[1].split('\n\n')[0]
approved = set()
for row in table.splitlines()[2:]:
    approved |= {x.strip() for x in row.split('|')[1].split(' or ')}
cov = base.get('coverage', {})
for lang in sorted(approved - set(cov)):
    errors.append(f'{lang}: the ASP approves it, but the baseline names no analyzer for it')
tpl = open(os.path.join(INFRA, 'pipeline', 'templates', 'sast.gitlab-ci.yml'), encoding='utf-8').read()
for need in ('template: Jobs/SAST.gitlab-ci.yml', 'GITLAB_ADVANCED_SAST_ENABLED: "true"',
             'SECURE_ANALYZERS_PREFIX: artifactory.kestrel.mil/gitlab/security-products'):
    if need not in tpl:
        errors.append(f'sast template: must set {need}')
if any('gitlab-advanced-sast' in str(v) for v in cov.values()) and 'GITLAB_ADVANCED_SAST_ENABLED: "true"' not in tpl:
    errors.append('the baseline relies on Advanced SAST, which the template does not run')

# (2) Disabled rules and the baseline.
disabled = set()
for analyzer, body in rules.items():
    if analyzer == 'kics':
        continue  # IaC Scanning's rules, which infra/policy/iac/check.py holds to its own baseline
    for r in body.get('ruleset', []):
        if r.get('disable'):
            disabled.add((analyzer, r['identifier']['value']))
entries = {(e.get('analyzer'), e.get('rule')): e for e in base.get('disabled_rules') or []}
for k in sorted(disabled - set(entries)):
    errors.append(f'{k[0]} {k[1]}: disabled in the ruleset with no baseline entry')
for k, e in sorted(entries.items()):
    if k not in disabled:
        errors.append(f'{k[0]} {k[1]}: in the baseline but not disabled in the ruleset')
    if not e.get('reason') or not e.get('approved_by') or not isinstance(e.get('review_by'), dt.date):
        errors.append(f'{k[0]} {k[1]}: needs its reason, approver, and review date')

# (3) The approval policy.
sast = [p for p in pol.get('approval_policy', []) if any('sast' in r.get('scanners', []) for r in p.get('rules', []))]
if len(sast) != 1 or not sast[0].get('enabled'):
    errors.append('policy: needs one enabled approval policy for SAST')
else:
    r, a = sast[0]['rules'][0], sast[0]['actions'][0]
    if r.get('type') != 'scan_finding' or r.get('vulnerabilities_allowed') != 0 or r.get('branch_type') != 'protected':
        errors.append('policy: must allow no new finding on protected branches')
    if set(r.get('severity_levels', [])) != {'critical', 'high'}:
        errors.append('policy: must block Critical and High findings, the ASP\'s threshold')
    if not {'new_needs_triage', 'new_dismissed'} <= set(r.get('vulnerability_states', [])):
        errors.append('policy: must count new findings even once dismissed')
    if a.get('type') != 'require_approval' or a.get('group_approvers') != ['kestrel/pmo-isse'] or a.get('approvals_required', 0) < 1:
        errors.append('policy: only the PMO ISSE may approve an exception')

# (4) The ASP and the review cycle.
if 'An open High finding from SAST' not in asp:
    errors.append('the ASP must state that a High SAST finding blocks a release')
rec = open(os.path.join(ROOT, 'tools', 'github', 'recurring.py'), encoding='utf-8').read()
m = re.search(r"'AP-2\.3\.2': \{(.*?)\n    \},", rec, re.S)
if not m or 'Periodic (Quarterly)' not in m.group(1):
    errors.append('AP-2.3.2: the baseline needs a scheduled quarterly review cycle')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'SAST covers all {len(approved)} approved languages, {len(disabled)} rules disabled, each in the baseline, '
      'and new Critical or High findings wait for the PMO ISSE')
