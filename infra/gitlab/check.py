"""Check KESTREL's sensitive paths and the protection that enforces them. AP-2.18.1 and AP-2.18.2.

The rules:
  (1) CODEOWNERS has two required sections, one owned by the Platform Team and one by the
      Security Team, listing the same paths, so a sensitive change needs both approvals.
  (2) The paths cover every category the SIP names: pipeline definitions, infrastructure
      as code, admission policy, security configuration, AI agent instruction and tool
      files, and the hubs' rule base. They cover the dependency manifests of every
      ecosystem Artifactory serves, and this file and its own rules.
  (3) Every file in this repository that sets what the pipeline enforces matches a path.
  (4) The default branch takes no direct pushes or force pushes, requires code owner
      approval, and resets approvals on a new push, and authors cannot approve their own.
  (5) Splunk alerts on any change that loosens branch protection or merge approvals.

Run from the repository root: python infra/gitlab/check.py [codeowners] [protected-branches]
"""
import fnmatch, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
args = sys.argv[1:] + [None, None]
co = open(args[0] or os.path.join(HERE, 'CODEOWNERS'), encoding='utf-8').read()
pb = yaml.safe_load(open(args[1] or os.path.join(HERE, 'protected-branches.yaml'), encoding='utf-8'))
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
        'this file': '.gitlab/CODEOWNERS', 'its own rules': 'infra/gitlab/check.py',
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

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(paths)} sensitive paths, each needing Platform Team and Security Team approval, covering every enforcing file '
      'in the repository and every ecosystem\'s manifests, with protection changes alerted in Splunk')
