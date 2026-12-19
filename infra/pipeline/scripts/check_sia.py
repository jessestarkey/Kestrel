"""Check the Security Impact Analysis intake. GV-5.11.1, GV-5.11.3, and GV-5.11.4.

The rules, from the GV-5 design and CMP Section 2:
  (1) The controls element is exactly the sensitive path list in CODEOWNERS, so any
      change a code owner must review is also outside the standing classes.
  (2) Every infrastructure or document path the classification names exists in the
      repository, so a moved directory cannot silently fall out of an element.
  (3) Every infrastructure directory in the controls element has checks to verify it
      after a change, and every check named is a step in the Validate infrastructure
      workflow.
  (4) The intake hears from every change process, and each standing class belongs to
      one. Each trigger's signal names a known element or an existing directory.
  (5) The intake template runs on merge requests, from the templates' release that the
      pipeline integrity guard uses, in the runners' image, and keeps its
      classification as an artifact.
  (6) The record ID pattern matches the SIA records already filed.

Run from the repository root:
    python infra/pipeline/scripts/check_sia.py [classification] [template]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.dirname(INFRA)
args = sys.argv[1:] + [None] * 2
spec = yaml.safe_load(open(args[0] or os.path.join(HERE, 'sia_classification.yaml'), encoding='utf-8'))
tpl = yaml.safe_load(open(args[1] or os.path.join(INFRA, 'pipeline', 'templates', 'sia-intake.gitlab-ci.yml'), encoding='utf-8'))
errors = []

# (1) CODEOWNERS' sensitive paths, from the Security Team's section.
co = open(os.path.join(INFRA, 'gitlab', 'CODEOWNERS'), encoding='utf-8').read()
section = co.split('[Security Team review]', 1)[1].split('\n', 1)[1].split('\n[', 1)[0]  # up to the next section, such as Adversarial review
owned = {l.strip() for l in section.splitlines() if l.strip() and not l.startswith(('#', '['))}
controls = set(spec['elements'].get('controls', []))
for p in sorted(owned - controls):
    errors.append(f'controls: CODEOWNERS holds {p}, but the classification does not')
for p in sorted(controls - owned):
    errors.append(f'controls: {p} is not a CODEOWNERS path')

# (2) Anchored paths exist.
named = [p for pats in spec['elements'].values() for p in pats] + list(spec['verification']) + \
        [t['signal']['added_under'] for t in spec['triggers'] if 'added_under' in t.get('signal', {})]
for p in sorted(set(named)):
    if p.startswith(('/infra/', '/docs/')) and not os.path.exists(os.path.join(ROOT, p.strip('/'))):
        errors.append(f'{p}: not in the repository, so no change there would be classified')

# (3) Verification covers every infrastructure directory, with real workflow steps.
wf = open(os.path.join(ROOT, '.github', 'workflows', 'validate.yml'), encoding='utf-8').read()
steps = set(re.findall(r'^\s+- name: (.+?)\s*$', wf, re.M))
for p in sorted(c for c in controls if c.startswith('/infra/')):
    if not spec['verification'].get(p):
        errors.append(f'verification: no check verifies {p} after a change')
for p, checks in spec['verification'].items():
    for c in checks:
        if c not in steps:
            errors.append(f'verification: {p} names {c!r}, which is not a Validate infrastructure step')

# (4) Sources, standing classes, and triggers.
NEED = {'asset', 'application-release', 'model-and-prompt', 'retraining', 'maintenance', 'emergency'}
sources = {s['id'] for s in spec['sources']}
for s in sorted(NEED - sources):
    errors.append(f'sources: the {s} change process does not feed the intake')
for s in spec['standing']:
    if s['source'] not in sources:
        errors.append(f"standing: {s['id']} belongs to no change process")
if [s['id'] for s in spec['standing'] if s['source'] == 'application-release'] != ['application-release']:
    errors.append('standing: the only class the merge request job decides alone is application-release')
for t in spec['triggers']:
    e = (t.get('signal') or {}).get('element')
    if e and e not in spec['elements']:
        errors.append(f"triggers: {t['id']} signals on {e}, which is not an element")

# (5) The template.
job = (tpl or {}).get('sia-intake', {})
pol = yaml.safe_load(open(os.path.join(INFRA, 'gitlab', 'security-policies', 'policy.yml'), encoding='utf-8'))
refs = {i.get('ref') for p in pol.get('pipeline_execution_policy', []) for i in p.get('content', {}).get('include', [])
        if i.get('file') == 'pipeline-integrity.gitlab-ci.yml'}
if (tpl or {}).get('variables', {}).get('SIA_REF') not in refs:
    errors.append(f"template: SIA_REF must be the guard's release, {', '.join(sorted(map(str, refs)))}")
runners = yaml.safe_load(open(os.path.join(INFRA, 'pipeline', 'runners.yaml'), encoding='utf-8'))
if job.get('image') != runners['defaults']['image']:
    errors.append(f"template: the job must run in the runners' image, {runners['defaults']['image']}")
if [r.get('if') for r in job.get('rules', [])] != ['$CI_PIPELINE_SOURCE == "merge_request_event"']:
    errors.append('template: the job must run on every merge request pipeline, and only there')
script = ' '.join(job.get('script', []))
if 'platform/pipeline-templates.git' not in script or 'scripts/sia_intake.py' not in script:
    errors.append('template: the job must clone platform/pipeline-templates and run scripts/sia_intake.py')
if 'sia-intake.json' not in job.get('artifacts', {}).get('paths', []) or job.get('artifacts', {}).get('when') != 'always':
    errors.append('template: the job must keep sia-intake.json, refused or not')

# (6) Record IDs.
filed = [f[:13] for f in os.listdir(os.path.join(ROOT, 'tools', 'github', 'wiki')) if f.startswith('SIA-')]
if not filed or any(not re.fullmatch(spec['intake']['record_id'], f) for f in filed):
    errors.append(f"intake: the record ID pattern does not match the filed records {filed}")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Security Impact Analysis intake: {len(spec['sources'])} change processes, {len(spec['elements'])} elements, "
      f"{len(spec['triggers'])} triggers, and {len(spec['verification'])} verified areas, consistent with CODEOWNERS and the workflow")
