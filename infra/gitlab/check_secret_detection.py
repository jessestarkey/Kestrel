"""Check KESTREL's secret scanning at its four points. AP-2.4.1 to AP-2.4.4.

The rules, from the SADD's AP-2.4 design and ASP Section 3:
  (1) The pre-commit rules and the pipeline ruleset both extend Gitleaks' default rules,
      and carry the same KESTREL rules and allowlist.
  (2) Every KESTREL rule finds its sample secret and passes its sample reference, and
      uses no lookaround, which Gitleaks' regular expression engine lacks. Every sample
      secret is held off by the stop word or an allowlist entry, so it is never reported.
  (3) The pre-commit hook scans the staged change with the program's rules, from the
      installed binary at the pinned version.
  (4) Push protection is on for the whole group with no project excluded, a skip is a
      disclosure until the Security Team says otherwise, and Splunk raises each skip.
  (5) Every pipeline in the group runs secret detection with the program's ruleset, a
      weekly scheduled scan covers full history, and a new finding, dismissed or not,
      holds a merge until the Security Team approves it.
  (6) Each project's rules and hook are code-owned.
  (7) Every history sweep finding has a verdict, and a real one was rotated before it was
      removed. The ASP points to the settings.

Run from the repository root:
    python infra/gitlab/check_secret_detection.py [settings.yaml] [policy.yml]
"""
import os, re, sys, tomllib
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SD = os.path.join(HERE, 'secret-detection')
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
args = sys.argv[1:] + [None] * 2
cfg = yaml.safe_load(open(args[0] or os.path.join(SD, 'settings.yaml'), encoding='utf-8'))
pol = yaml.safe_load(open(args[1] or os.path.join(HERE, 'security-policies', 'policy.yml'), encoding='utf-8'))
leaks = tomllib.load(open(os.path.join(SD, 'gitleaks.toml'), 'rb'))
ruleset = tomllib.load(open(os.path.join(SD, 'secret-detection-ruleset.toml'), 'rb'))
precommit = yaml.safe_load(open(os.path.join(SD, cfg['pre_commit']['config']), encoding='utf-8'))
codeowners = open(os.path.join(HERE, 'CODEOWNERS'), encoding='utf-8').read()
detections = yaml.safe_load(open(os.path.join(INFRA, 'splunk', 'detections', 'secret-detection.yaml'), encoding='utf-8'))
asp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
errors = []

# (1) The same rules at commit and in the pipeline.
if leaks.get('extend') != {'useDefault': True}:
    errors.append('gitleaks.toml must extend the default rules')
passthrough = ruleset['secrets']['passthrough']
raw = [p for p in passthrough if p.get('type') == 'raw' and p.get('target') == 'gitleaks.toml']
if len(passthrough) != 1 or not raw:
    errors.append('the pipeline ruleset must be one raw passthrough into gitleaks.toml')
    pipe = {}
else:
    pipe = tomllib.loads(raw[0]['value'])
    if pipe.get('extend') != {'path': '/gitleaks.toml'}:
        errors.append("the pipeline ruleset must extend the analyzer's packaged rules at /gitleaks.toml")
    if pipe.get('rules') != leaks.get('rules') or pipe.get('allowlist') != leaks.get('allowlist'):
        errors.append('the pipeline ruleset and gitleaks.toml must carry the same rules and allowlist')

# (2) Each rule against its samples.
allow = leaks.get('allowlist', {})
stopwords = [w.lower() for w in allow.get('stopwords', [])]
allowed = [re.compile(r) for r in allow.get('regexes', [])]
samples = cfg.get('samples', {})


def expand(text):
    """Expand {repeat:X:N} into N copies of X, so a full-length sample need not be committed."""
    return re.sub(r'\{repeat:(.):(\d+)\}', lambda m: m.group(1) * int(m.group(2)), text)


for rule in leaks.get('rules', []):
    rid = rule['id']
    if not rid.startswith('kestrel-'):
        errors.append(f'{rid}: a program rule is named kestrel-')
    s = samples.get(rid)
    if not s:
        errors.append(f'{rid}: needs a sample it finds and one it passes')
        continue
    if re.search(r'\(\?[=!<]', rule.get('regex', '')):
        errors.append(f'{rid}: Gitleaks cannot run a lookaround')
        continue
    rx = re.compile(rule['regex'])
    m = rx.search(expand(s['finds']))
    if not m:
        errors.append(f'{rid}: does not find its sample')
        continue
    if rx.search(expand(s['passes'])):
        errors.append(f'{rid}: flags its harmless sample')
    secret = m.group(rule.get('secretGroup', 0))
    if not any(w in secret.lower() for w in stopwords) and not any(a.search(secret) for a in allowed):
        errors.append(f'{rid}: its sample secret would be reported, so carry the stop word or an allowlist entry')
for rid in sorted(set(samples) - {r['id'] for r in leaks.get('rules', [])}):
    errors.append(f'{rid}: a sample for no rule')

# (3) The pre-commit hook.
hooks = [h for r in precommit.get('repos', []) if r.get('repo') == 'local' for h in r.get('hooks', [])]
hook = next((h for h in hooks if h.get('id') == 'gitleaks'), None)
if not hook:
    errors.append('the pre-commit config must run the gitleaks hook locally')
else:
    entry = hook.get('entry', '')
    for part in ('gitleaks git', '--pre-commit', '--staged', '--redact', '--config .gitleaks.toml'):
        if part not in entry:
            errors.append(f'the pre-commit hook must run with {part}')
    if hook.get('language') != 'system' or hook.get('pass_filenames') is not False:
        errors.append('the pre-commit hook runs the installed binary, so it fetches nothing')
    if cfg['pre_commit']['version'] not in hook.get('name', ''):
        errors.append('the pre-commit hook must name the pinned Gitleaks version')

# (4) Push protection.
pp = cfg['push_protection']
if pp.get('secret_push_protection_enabled') is not True or pp.get('projects_to_exclude') != [] or pp.get('group') != 'kestrel':
    errors.append('push protection must be on for the whole KESTREL group, with no project excluded')
if pp.get('instance_setting') not in ('Available', 'Enforced'):
    errors.append('the instance setting must let projects use push protection')
if pp.get('overrides', {}).get('default') != 'disclosure' or pp['overrides'].get('approvers') != ['Security Team']:
    errors.append('a skip is a disclosure until the Security Team adjudicates it')
names = {d['name'] for d in detections['detections']}
if pp.get('skip_detection') not in names:
    errors.append(f"Splunk must raise {pp.get('skip_detection')!r}")

# (5) The pipeline and the weekly history scan.
SD_REF = re.compile(r'^gitlab-ci-token:\$CI_JOB_TOKEN@gitlab\.kestrel\.mil/platform/pipeline-templates@v\d+\.\d+\.\d+$')
every, weekly = False, False
for p in pol.get('scan_execution_policy', []):
    if not p.get('enabled'):
        continue
    acts = [a for a in p['actions'] if a.get('scan') == 'secret_detection']
    for a in acts:
        v = a.get('variables', {})
        if not SD_REF.match(str(v.get('SECRET_DETECTION_RULESET_GIT_REFERENCE', ''))) \
                or not str(v.get('SECURE_ANALYZERS_PREFIX', '')).startswith('artifactory.kestrel.mil/'):
            errors.append(f"{p['name']}: must read KESTREL's ruleset from a templates release and the analyzer from Artifactory")
    for r in p['rules']:
        if acts and r.get('type') == 'pipeline' and r.get('branch_type') == 'all':
            every = True
        if acts and r.get('type') == 'schedule' and r.get('cadence') == cfg['history']['schedule'] \
                and all(str(a.get('variables', {}).get('SECRET_DETECTION_HISTORIC_SCAN')).lower() == 'true' for a in acts):
            weekly = True
if not every:
    errors.append('secret detection must run in every pipeline on every branch')
if not weekly or cfg['history'].get('historic') is not True:
    errors.append('a weekly scheduled scan must cover full history')
held = False
for p in pol.get('approval_policy', []):
    for r in p['rules']:
        if r.get('type') == 'scan_finding' and r.get('scanners') == ['secret_detection'] and p.get('enabled'):
            approvers = [g for a in p['actions'] for g in a.get('group_approvers', [])]
            held = (r.get('vulnerabilities_allowed') == 0 and 'new_dismissed' in r.get('vulnerability_states', [])
                    and len(r.get('severity_levels', [])) == 6 and approvers == [cfg['pipeline']['merge_approvers']])
if not held:
    errors.append('a new secret, dismissed or not and of any severity, must hold the merge for the Security Team')

# (6) Code ownership of each project's rules and hook.
for path in ('/.gitleaks.toml', '/.pre-commit-config.yaml'):
    if codeowners.count(f'\n{path}\n') + codeowners.count(f'\n{path}\r\n') != 2:
        errors.append(f'{path} must be in both CODEOWNERS sections')

# (7) The history sweeps and the ASP.
if cfg['history'].get('remediation_order', [])[:1] != ['rotate']:
    errors.append('a secret found in history is rotated first')
for s in cfg.get('sweeps', []):
    rotated = {r['file']: r for r in s.get('rotated', [])}
    for f in s.get('findings', []):
        if f.get('verdict') not in ('false-positive', 'true-positive') or not f.get('reason'):
            errors.append(f"{s['repository']}: {f.get('file')} needs a verdict and its reason")
        if f.get('verdict') == 'true-positive':
            r = rotated.get(f['file'])
            if not r or not r.get('rotated') or (r.get('removed') and str(r['removed']) < str(r['rotated'])):
                errors.append(f"{s['repository']}: {f['file']} must be rotated before it is removed from history")
    if not str(s.get('rescan', '')).startswith('Clean'):
        errors.append(f"{s['repository']}: the rescan with KESTREL's rules must be clean")
if 'infra/gitlab/secret-detection/settings.yaml' not in asp:
    errors.append('the ASP must point to the secret scanning settings')

for e in errors:
    print('ERROR:', e)
if errors:
    sys.exit(1)
print(f"{len(leaks['rules'])} KESTREL rules at commit and in every pipeline, push protection on for the group, "
      f"a weekly full-history scan, and {sum(len(s['findings']) for s in cfg['sweeps'])} sweep findings adjudicated")
