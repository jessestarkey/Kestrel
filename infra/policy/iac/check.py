"""Check KESTREL's IaC scanning and its misconfiguration baseline. AP-2.15.1 and AP-2.15.2.

The rules:
  (1) The template runs GitLab IaC Scanning through Artifactory, excluding only the paths
      the baseline names, and the plan gates run Conftest on every rendered plan.
  (2) The approval policy blocks new findings at the baseline's blocking severities. IaC
      findings use the SAST report format, so that policy is the one that applies.
  (3) Every KICS rule disabled in the ruleset has a baseline entry, and every entry
      matches a disabled rule.
  (4) Every kics-scan comment in the repository matches a file suppression with the same
      rules, every suppression has its comment, and no file is ignored whole.
  (5) Every entry has its reason, a Security Team approver, and a review date the demo
      clock has not passed, every open finding has an owner, and every file named exists.

Run from the repository root: python infra/policy/iac/check.py [baseline] [ruleset] [repository-root]
"""
import datetime as dt, json, os, re, sys, tomllib
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.dirname(INFRA)
args = sys.argv[1:] + [None] * 3
base = yaml.safe_load(open(args[0] or os.path.join(HERE, 'baseline.yaml'), encoding='utf-8'))
rules = tomllib.load(open(args[1] or os.path.join(INFRA, 'gitlab', 'sast-ruleset.toml'), 'rb'))
scan_root = args[2] or ROOT
TPL = os.path.join(INFRA, 'pipeline', 'templates')
errors = []

# (1) The template and the plan gates.
tpl = yaml.safe_load(open(os.path.join(ROOT, base['template']), encoding='utf-8'))
if {'template': 'Jobs/SAST-IaC.gitlab-ci.yml'} not in tpl.get('include', []):
    errors.append('iac template: must include Jobs/SAST-IaC.gitlab-ci.yml')
v = tpl.get('variables', {})
if v.get('SECURE_ANALYZERS_PREFIX') != 'artifactory.kestrel.mil/gitlab/security-products':
    errors.append('iac template: the analyzer image must come through Artifactory')
if v.get('SAST_EXCLUDED_PATHS') != base.get('excluded_paths'):
    errors.append('iac template: its excluded paths differ from the baseline\'s')
PLAN = 'conftest test /tmp/plan.json --policy infra/policy/opa'
if PLAN not in open(os.path.join(TPL, 'landing-zone.gitlab-ci.yml'), encoding='utf-8').read():
    errors.append('landing zone pipeline: must run Conftest on every plan before it applies')
if 'conftest test plan.json --policy infra/policy/opa' not in open(os.path.join(TPL, 'policy-gate.gitlab-ci.yml'), encoding='utf-8').read():
    errors.append('policy gate: must run Conftest on each team plan')

# (2) The approval policy.
pol = yaml.safe_load(open(os.path.join(INFRA, 'gitlab', 'security-policies', 'policy.yml'), encoding='utf-8'))
blocks = [r for p in pol.get('approval_policy', []) if p.get('enabled') for r in p.get('rules', [])
          if 'sast' in r.get('scanners', []) and r.get('vulnerabilities_allowed') == 0]
if not any(set(base.get('blocking', [])) <= set(r.get('severity_levels', [])) for r in blocks):
    errors.append(f"policy: no enabled approval policy blocks new {base.get('blocking')} findings from the SAST report IaC Scanning writes")

# (3) Rule-wide disables.
disabled = {r['identifier']['value'] for r in rules.get('kics', {}).get('ruleset', [])
            if r.get('disable') and r.get('identifier', {}).get('type') == 'kics_id'}
listed = {e.get('rule') for e in base.get('disabled_rules') or []}
for r in sorted(disabled - listed):
    errors.append(f'kics {r}: disabled in the ruleset with no baseline entry')
for r in sorted(listed - disabled):
    errors.append(f'kics {r}: in the baseline but not disabled in the ruleset')

# (4) Per-file suppressions.
found = {}
for d, subdirs, files in os.walk(scan_root):
    subdirs[:] = [s for s in subdirs if s not in ('.git', 'docs', '.terraform', 'node_modules')]
    for f in files:
        if not f.endswith(('.yaml', '.yml', '.tf', '.hcl', 'Containerfile', 'Dockerfile', '.json')):
            continue
        path = os.path.join(d, f)
        rel = os.path.relpath(path, scan_root).replace(os.sep, '/')
        try:
            text = open(path, encoding='utf-8').read()
        except UnicodeDecodeError:
            continue
        if re.search(r'kics-scan ignore\b', text):
            errors.append(f'{rel}: ignores the whole file, which no baseline entry can record')
        for m in re.finditer(r'kics-scan disable=([\w,-]+)', text):
            found.setdefault(rel, set()).update(m.group(1).split(','))
sup = {e.get('file'): {r['rule'] for r in e.get('rules', [])} for e in base.get('file_suppressions') or []}
for f in sorted(set(found) | set(sup)):
    if found.get(f) != sup.get(f):
        errors.append(f'{f}: its kics-scan comment disables {sorted(found.get(f, []))}, but the baseline records {sorted(sup.get(f, []))}')

# (5) Every entry.
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
for kind in ('disabled_rules', 'file_suppressions', 'dismissed'):
    for e in base.get(kind) or []:
        who = e.get('rule') or e.get('file')
        if not e.get('reason') or not str(e.get('approved_by', '')).endswith(('ISSO', 'ISSM')):
            errors.append(f'{kind} {who}: needs its reason and a Security Team approver')
        if not isinstance(e.get('review_by'), dt.date) or e['review_by'] < clock:
            errors.append(f'{kind} {who}: its review date is missing or past')
for e in base.get('open') or []:
    if not e.get('owner'):
        errors.append(f"open {e.get('rule')}: needs the team that owns it")
for kind in ('file_suppressions', 'dismissed', 'open'):
    for e in base.get(kind) or []:
        names = e.get('file') if isinstance(e.get('file'), list) else [e.get('file')]
        for n in names:
            if not n or not os.path.exists(os.path.join(ROOT, n)):
                errors.append(f'{kind}: {n} does not exist')
if base.get('review_cycle') != 'Periodic (Quarterly)':
    errors.append('the baseline must be reviewed every quarter')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"IaC Scanning gates {base['blocking']} findings through Artifactory, with {len(disabled)} rule disabled, "
      f"{sum(len(v) for v in sup.values())} rules suppressed in {len(sup)} files, {len(base.get('dismissed') or [])} findings dismissed, "
      f"and {len(base.get('open') or [])} open, each recorded")
