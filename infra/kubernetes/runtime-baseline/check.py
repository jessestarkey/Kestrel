"""Check KESTREL's runtime configuration baseline. AP-4.4.1.

The rules:
  (1) The baseline has a version and a decision the Configuration Control Board approved.
  (2) It covers every area the outcome names: workload identity, privilege, filesystem,
      resource limits, interfaces, transport, logging, diagnostics, cross-origin policy,
      response headers, and cookies.
  (3) Every setting has a unique ID, a required value, and what enforces it, either
      admission or the stage conformance check.
  (4) Every admission setting names a rule the clusters run, and every KESTREL admission
      rule is named by a setting, so the baseline and the rules cannot drift apart.
  (5) The ASP points to this file and states the same header, cookie, and transport
      values.
  (6) Every stage setting has an evaluator in the pre-deployment conformance check, and
      every evaluator names a stage setting. AP-4.4.2.

Run from the repository root: python infra/kubernetes/runtime-baseline/check.py [baseline]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
KUBE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(KUBE))
b = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'baseline.yaml'), encoding='utf-8'))
errors = []

# (1) Version and approval.
log = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Control-Board-Decision-Log.md'), encoding='utf-8').read()
approved = set(re.findall(r'^\| (CCB-\d{4}-\d{3}) \|[^\n]*\| Approved \|', log, re.M))
if not re.fullmatch(r'\d+\.\d+', str(b.get('version', ''))):
    errors.append('the baseline needs a version')
if b.get('approved') not in approved:
    errors.append(f"the baseline's decision {b.get('approved')!r} is not one the board approved")

# (2) and (3) The settings.
AREAS = {'identity', 'privilege', 'filesystem', 'resources', 'interfaces', 'transport', 'logging', 'diagnostics',
         'cors', 'headers', 'cookies'}
settings = b.get('settings', [])
ids = [s.get('id') for s in settings]
for i in sorted({i for i in ids if ids.count(i) > 1}):
    errors.append(f'{i}: two settings share this ID')
for area in sorted(AREAS - {s.get('area') for s in settings}):
    errors.append(f'the baseline sets nothing for {area}')
for s in settings:
    if not s.get('setting') or not s.get('required'):
        errors.append(f"{s.get('id')}: needs the setting and its required value")
    if s.get('enforced_by', {}).get('kind') not in ('admission', 'stage'):
        errors.append(f"{s.get('id')}: must be enforced at admission or by the stage check")

# (4) Admission settings and the rules the clusters run.
ADM = os.path.join(KUBE, 'admission')
rules = {yaml.safe_load(open(os.path.join(ADM, 'policies', 'constraints', f), encoding='utf-8'))['metadata']['name']
         for f in os.listdir(os.path.join(ADM, 'policies', 'constraints'))}
rules.add(yaml.safe_load(open(os.path.join(ADM, 'constraint.yaml'), encoding='utf-8'))['metadata']['name'])
ns = [d for d in yaml.safe_load_all(open(os.path.join(KUBE, 'baseline', 'namespace.yaml'), encoding='utf-8')) if d and d.get('kind') == 'Namespace']
if all(d['metadata']['labels'].get('pod-security.kubernetes.io/enforce') == 'restricted' for d in ns):
    rules.add('restricted Pod Security Standard')
named = set()
for s in settings:
    e = s.get('enforced_by', {})
    if e.get('kind') != 'admission':
        continue
    for ref in (e.get('rule'), e.get('also')):
        if ref:
            named.add(ref)
            if ref not in rules:
                errors.append(f"{s['id']}: names {ref!r}, which no cluster enforces")
for r in sorted(rules - named):
    errors.append(f'{r}: an admission rule no baseline setting names')

# (5) The ASP.
asp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
appendix = asp.split('**Runtime Configuration Baseline**')[1].split('\n---')[0]
if 'infra/kubernetes/runtime-baseline/baseline.yaml' not in appendix:
    errors.append('the ASP must point to the baseline file')
VALUE = r"default-src 'self'|frame-ancestors 'none'|nosniff|SameSite=\w+|HttpOnly|Secure|TLS 1\.\d|CNSA"
ours = {t for s in settings if s.get('area') in ('headers', 'cookies', 'transport') for t in re.findall(VALUE, s['required'])}
theirs = set(re.findall(VALUE, appendix))
for t in sorted(ours - theirs):
    errors.append(f'the baseline requires {t}, which the ASP does not state')
for t in sorted(theirs - ours):
    errors.append(f'the ASP states {t}, which the baseline does not require')

# (6) The stage conformance check.
sys.path.insert(0, HERE)
from conformance import EVALUATORS  # noqa: E402
stage = {s.get('id') for s in settings if s.get('enforced_by', {}).get('kind') == 'stage'}
for i in sorted(stage - set(EVALUATORS)):
    errors.append(f'{i}: a stage setting the conformance check does not evaluate')
for i in sorted(set(EVALUATORS) - stage):
    errors.append(f'{i}: the conformance check evaluates it, but it is not a stage setting')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
adm = sum(1 for s in settings if s['enforced_by']['kind'] == 'admission')
print(f"runtime baseline {b['version']}: {len(settings)} settings across {len(AREAS)} areas, "
      f"{adm} refused at admission by rules that exist and {len(settings) - adm} for the stage check, each with an evaluator, matching the ASP")
