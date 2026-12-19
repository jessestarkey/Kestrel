"""Check KESTREL's sensitive paths and the protection that enforces them. AP-2.18.1, AP-2.18.2, and AP-2.23.2.

The rules:
  (1) CODEOWNERS has two required sections, one owned by the Platform Team and one by the
      Security Team, listing the same paths, so a sensitive change needs both approvals.
      The adversarial review section is held to check_adversarial_review.py instead.
  (2) The paths cover every category the SIP names: pipeline definitions, infrastructure
      as code, admission policy, security configuration, AI agent instruction and tool
      files, and the hubs' rule base. They cover the dependency manifests of every
      ecosystem Artifactory serves, and this file and its own rules.
  (3) Every file in this repository that sets what the pipeline enforces matches a path.
  (4) The default branch takes no direct pushes or force pushes, requires code owner
      approval, and resets approvals on a new push, and authors cannot approve their own.
  (5) Splunk alerts on any change that loosens branch protection or merge approvals.
  (6) A pipeline execution policy injects the pipeline integrity guard into every
      pipeline, first, from the templates at a release tag, with [skip ci] and variable
      overrides refused. The guard clones its script at the policy's tag, runs in the
      runners' image, and treats as pipeline paths only paths CODEOWNERS holds. The
      templates' release tags are protected, and Splunk keeps and alerts on the guard's
      job events.
  (7) The guard verifies the templates it runs and includes against each release's
      signed manifest, AP-2.23.1. The policy supplies the signing key's public half from
      the security policy project, matching infra/crypto/signing, the integrity job checks
      its own clone with Cosign and sha384sum before running it, the key is in an nShield
      card set needing two officers, and published manifests cannot be replaced.

Run from the repository root:
    python infra/gitlab/check.py [codeowners] [protected-branches] [policy] [integrity-template]
"""
import fnmatch, importlib.util, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
args = sys.argv[1:] + [None] * 4
co = open(args[0] or os.path.join(HERE, 'CODEOWNERS'), encoding='utf-8').read()
pb = yaml.safe_load(open(args[1] or os.path.join(HERE, 'protected-branches.yaml'), encoding='utf-8'))
pol = yaml.safe_load(open(args[2] or os.path.join(HERE, 'security-policies', 'policy.yml'), encoding='utf-8'))
TEMPLATES_DIR = os.path.join(INFRA, 'pipeline', 'templates')
integrity = yaml.safe_load(open(args[3] or os.path.join(TEMPLATES_DIR, 'pipeline-integrity.gitlab-ci.yml'), encoding='utf-8'))
errors = []

# (1) Sections.
sections = {}
current = None
for line in co.splitlines():
    line = line.strip()
    if not line or line.startswith('#'):
        continue
    m = re.fullmatch(r'(\^?)\[([^\]]+)\](?:\[(\d+)\])?\s*(.*)', line)
    if m:
        current = m.group(2)
        sections[current] = {'optional': bool(m.group(1)), 'count': int(m.group(3) or 1), 'owners': m.group(4).split(), 'paths': []}
    elif current:
        sections[current]['paths'].append(line.split()[0])
# The adversarial review section names high-risk application code, not sensitive pipeline
# paths, and check_adversarial_review.py holds it to its own rules. AP-2.10.2.
sections.pop('Adversarial review', None)
owners = sorted(o for s in sections.values() for o in s['owners'])
if owners != ['@kestrel/platform', '@kestrel/security-reviewers'] or len(sections) != 2:
    errors.append(f'CODEOWNERS: needs one section owned by the Platform Team and one by the Security Team, not {owners}')
for name, s in sections.items():
    if s['optional'] or s['count'] < 1:
        errors.append(f'CODEOWNERS: section {name} must be required, with at least one approval')
lists = [sorted(s['paths']) for s in sections.values()]
if len(lists) == 2 and lists[0] != lists[1]:
    errors.append('CODEOWNERS: both sections must list the same paths, so each change needs both teams')
paths = lists[0] if lists else []

def matches(rel):
    for p in paths:
        if p.startswith('/') and p.endswith('/'):
            if ('/' + rel).startswith(p):
                return True
        elif p.startswith('/'):
            if '/' + rel == p:
                return True
        elif fnmatch.fnmatch(os.path.basename(rel), p):
            return True
    return False

# (2) Categories, manifests, and the rules themselves.
NEED = {'pipeline definitions': '.gitlab-ci.yml', 'infrastructure as code': 'infra/landing-zone/hub/main.tf',
        'admission policy': 'infra/kubernetes/admission/policies/constraints/allowed-registry.yaml',
        'pipeline policy': 'infra/policy/opa/crypto.rego', 'the hubs\' rule base': 'infra/network/rulebase.yaml',
        'this file': '.gitlab/CODEOWNERS', 'its own rules': 'infra/gitlab/check.py', 'the application intake request type': 'infra/jira/intake.yaml',
        'AI agent instructions': 'CLAUDE.md', 'AI agent tool configuration': '.mcp.json', 'nested agent instructions': 'services/portal/AGENTS.md'}
for what, sample in NEED.items():
    if not matches(sample):
        errors.append(f'CODEOWNERS: does not cover {what}, such as {sample}')
MANIFESTS = {'go': ['go.mod', 'go.sum'], 'pypi': ['requirements.txt', 'pyproject.toml'], 'npm': ['package.json', 'package-lock.json'],
             'maven': ['pom.xml'], 'cargo': ['Cargo.toml', 'Cargo.lock']}
repos = yaml.safe_load(open(os.path.join(INFRA, 'artifactory', 'repositories.yaml'), encoding='utf-8'))['ecosystems']
for e in repos.values():
    for m in MANIFESTS.get(e['package_type'], [f"a {e['package_type']} manifest"]):
        if not matches(f'services/app/{m}'):
            errors.append(f"CODEOWNERS: does not cover {m}, a {e['package_type']} dependency manifest")

# (3) Every enforcing file in this repository.
WATCH = ['infra/policy', 'infra/kubernetes', 'infra/pipeline', 'infra/crypto', 'infra/gitlab', 'infra/identity',
         'infra/network', 'infra/artifactory', 'infra/xray', '.github/workflows']
for top in WATCH:
    for d, _, files in os.walk(os.path.join(ROOT, top)):
        if '.terraform' in d or '__pycache__' in d:
            continue
        for f in files:
            rel = os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, '/')
            if rel.startswith('.github/'):
                rel = '.gitlab/' + rel[len('.github/'):]  # the GitHub mirror's workflows stand for GitLab's pipeline files
            if not matches(rel):
                errors.append(f'{rel}: sets what the pipeline enforces, but no sensitive path covers it')

# (4) Branch protection.
b, a = pb.get('default_branch', {}), pb.get('merge_request_approvals', {})
if b.get('allowed_to_push') != 'no one' or b.get('allow_force_push') is not False or b.get('code_owner_approval_required') is not True:
    errors.append('protected branches: the default branch must take no pushes or force pushes and require code owner approval')
if a.get('reset_approvals_on_push') is not True or a.get('author_can_approve') is not False or a.get('committers_can_approve') is not False:
    errors.append('protected branches: approvals must reset on a new push, and authors and committers cannot approve')

# (5) The alert on weakened protection.
det = open(os.path.join(INFRA, 'splunk', 'detections', 'source-control.yaml'), encoding='utf-8').read()
for t in ('protected_branch_code_owner_approval_required_updated', 'protected_branch_allow_force_push_updated', 'update_approval_rules'):
    if t not in det:
        errors.append(f'splunk: the source control detection must alert on {t}')

# (6) The pipeline integrity guard.
spec = importlib.util.spec_from_file_location('pipeline_guard', os.path.join(INFRA, 'pipeline', 'scripts', 'pipeline_guard.py'))
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)
FILE = 'pipeline-integrity.gitlab-ci.yml'
peps = [p for p in pol.get('pipeline_execution_policy', [])
        if any(i.get('file') == FILE for i in p.get('content', {}).get('include', []))]
if len(peps) != 1:
    errors.append(f'security policy: exactly one pipeline execution policy must inject {FILE}')
    pep, inc = {}, {}
else:
    pep = peps[0]
    inc = [i for i in pep['content']['include'] if i.get('file') == FILE][0]
if pep and (pep.get('enabled') is not True or pep.get('pipeline_config_strategy') != 'inject_policy'):
    errors.append('security policy: the guard policy must be enabled, with inject_policy, so it runs beside every project pipeline')
if pep and (pep.get('skip_ci', {}).get('allowed') is not False or pep.get('variables_override', {}).get('allowed') is not False):
    errors.append('security policy: the guard policy must refuse [skip ci] and project variable overrides')
if pep and pep.get('policy_scope'):
    errors.append('security policy: the guard policy must cover the whole group, with no policy_scope')
if inc and (inc.get('project') != guard.TEMPLATES or not guard.RELEASE_TAG.fullmatch(str(inc.get('ref', '')))):
    errors.append(f'security policy: the guard must come from {guard.TEMPLATES} at a release tag, not {inc.get("project")} at {inc.get("ref")!r}')
job = (integrity or {}).get('pipeline-integrity', {})
if job.get('stage') != '.pipeline-policy-pre':
    errors.append('integrity template: the pipeline-integrity job must run in .pipeline-policy-pre, before every other stage')
if inc and (integrity or {}).get('variables', {}).get('GUARD_REF') != inc.get('ref'):
    errors.append('integrity template: GUARD_REF must be the policy\'s own ref, so the script and the template are one release')
runners = yaml.safe_load(open(os.path.join(INFRA, 'pipeline', 'runners.yaml'), encoding='utf-8'))
if job.get('image') != runners['defaults']['image']:
    errors.append(f"integrity template: the guard must run in the runners' image, {runners['defaults']['image']}")
if not any(guard.TEMPLATES in line and 'scripts/pipeline_guard.py' not in line for line in job.get('script', [])) or \
        not any('scripts/pipeline_guard.py' in line for line in job.get('script', [])):
    errors.append(f'integrity template: the job must clone {guard.TEMPLATES} and run scripts/pipeline_guard.py')
for p in guard.PIPELINE_PATHS:
    if not matches(p if not p.endswith('/') else p + 'x.yml'):
        errors.append(f'pipeline guard: treats {p} as a pipeline path, but CODEOWNERS does not hold it')
for sample in ('.gitlab-ci.yml', '.gitlab/ci/build.yml', 'ci/build.yml'):
    if not guard.is_pipeline_path(sample):
        errors.append(f'pipeline guard: does not treat {sample} as a pipeline path')
tags = pb.get('templates_release_tags', {})
if tags.get('project') != guard.TEMPLATES or not tags.get('pattern', '').startswith('v') or tags.get('allowed_to_create') != 'Maintainers':
    errors.append(f'protected tags: the release tags of {guard.TEMPLATES} must be protected, created only by its maintainers')
hook = yaml.safe_load(open(os.path.join(HERE, 'webhooks.yaml'), encoding='utf-8'))
if hook.get('group') != 'kestrel' or 'job_events' not in hook.get('events', []) or 'sourcetype=gitlab:job' not in hook.get('url', '') \
        or hook.get('enable_ssl_verification') is not True:
    errors.append('webhook: the KESTREL group must send job events to Splunk as gitlab:job, over verified TLS')
spec = importlib.util.spec_from_file_location('splunk_render', os.path.join(INFRA, 'splunk', 'render.py'))
render = importlib.util.module_from_spec(spec)
spec.loader.exec_module(render)
if not re.search(render.GUARD_JOB_REGEX, '"build_name": "pipeline-integrity",'):
    errors.append('splunk: the job event filter must keep the pipeline-integrity job')
if 'build_name="pipeline-integrity" build_status=failed' not in det:
    errors.append('splunk: the source control detection must alert on a failed pipeline-integrity job')

# (7) Signed templates.
trust_incs = [i for i in (pep.get('content', {}).get('include', []) if pep else []) if i.get('file') == 'template-trust.gitlab-ci.yml']
if len(trust_incs) != 1 or trust_incs[0].get('project') == guard.TEMPLATES:
    errors.append('security policy: the guard policy must include template-trust.gitlab-ci.yml from the security policy project, not the templates project')
trust = yaml.safe_load(open(os.path.join(HERE, 'security-policies', 'template-trust.gitlab-ci.yml'), encoding='utf-8'))
pub = open(os.path.join(INFRA, 'crypto', 'signing', 'pipeline-template-signing.pub'), encoding='utf-8').read().strip()
if (trust.get('variables') or {}).get('TEMPLATE_SIGNING_PUBLIC_KEY', '').strip() != pub:
    errors.append('template trust: TEMPLATE_SIGNING_PUBLIC_KEY must match infra/crypto/signing/pipeline-template-signing.pub')
steps = job.get('script', [])
order = [next((n for n, s in enumerate(steps) if k in s), None) for k in ('git clone', 'cosign verify-blob', 'sha384sum --check', 'scripts/pipeline_guard.py')]
if None in order or order != sorted(order) or not any('/packages/generic/pipeline-templates/$GUARD_REF/' in s for s in steps):
    errors.append('integrity template: the job must verify its clone against the signed manifest of GUARD_REF before running the guard')
if not hasattr(guard, 'check_signed'):
    errors.append('pipeline guard: must verify included templates against their signed manifests')
world = yaml.safe_load(open(os.path.join(INFRA, 'crypto', 'hsm', 'security-world.yaml'), encoding='utf-8'))
cs = next((s for s in world['operator_card_sets'] if s['name'] == 'pipeline-template-signing'), None)
if not cs or cs['quorum'] < 2 or cs['persistent'] is not False:
    errors.append('security world: the pipeline template signing key needs a card set with a quorum of two, never left inserted')
pk = pb.get('templates_release_packages', {})
if pk.get('package') != 'pipeline-templates' or pk.get('generic_duplicates_allowed') is not False:
    errors.append('package settings: a published template manifest must not be replaceable')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(paths)} sensitive paths, each needing Platform Team and Security Team approval, covering every enforcing file '
      'in the repository and every ecosystem\'s manifests, with protection changes alerted in Splunk, and the pipeline '
      'integrity guard injected first into every pipeline from a protected release tag')
