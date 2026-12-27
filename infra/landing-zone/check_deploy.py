"""Check how each Azure OpenTofu root is applied. DI-2.1.1 and DI-2.1.2.

The rules, from the DI-2.1 design and CMP Section 1:
  (1) Every Azure root, under infra/landing-zone and infra/identity/entra, is in
      deploy.yaml exactly once, applied by the pipeline or from a privileged access
      workstation, and a workstation root states why.
  (2) A root that grants privileged access or sets policy is applied from a privileged
      access workstation, never by the pipeline. That covers PIM eligibility, role
      management policies, custom role definitions, management groups, policy, and
      Entra ID, whether in the root or in a module it uses.
  (3) Every role a pipeline root assigns is a delegate role, named literally, and the
      delegate roles exclude every role that can grant access. Each delegate role is
      one some pipeline root assigns.
  (4) The management root gives the runner identity Contributor and the delegate role
      at the management group, with the condition built from deploy.yaml, and state
      access to the pipeline state account only.
  (5) The pipeline template plans and applies exactly the pipeline roots, only on the
      protected main branch and the protected landing-zone runner, runs the Conftest
      gate before any apply, and applies the reviewed plan file in a protected
      environment.
  (6) The landing-zone runner is protected, and its identity reads exactly the pipeline
      roots' state passphrases and the GitLab token of the pipeline integrity guard, which
      runs first in every pipeline on whichever runner takes it.
  (7) Both state backends are copied to US Gov Arizona, each into its own account apart
      from its source, with the passphrases held there. The copy was made and shown on
      or before the demo clock, and its record is filed. POAM-2028-002.

Run from the repository root: python infra/landing-zone/check_deploy.py [deploy.yaml] [template]
"""
import datetime as dt, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
args = sys.argv[1:] + [None] * 2
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'deploy.yaml'), encoding='utf-8'))
tpl = open(args[1] or os.path.join(INFRA, 'pipeline', 'templates', 'landing-zone.gitlab-ci.yml'), encoding='utf-8').read()
runners = yaml.safe_load(open(os.path.join(INFRA, 'pipeline', 'runners.yaml'), encoding='utf-8'))
workloads = yaml.safe_load(open(os.path.join(INFRA, 'identity', 'workloads.yaml'), encoding='utf-8'))
errors = []
PRIV = re.compile(r'resource "(azurerm_pim_eligible_role_assignment|azurerm_role_management_policy|azurerm_role_definition|'
                  r'azurerm_management_group\w*|azurerm_policy_\w+|azuread_\w+)"')
# Roles that can grant access to others, which no delegate role may be.
GRANTING = {'Owner', 'User Access Administrator', 'Role Based Access Control Administrator', 'Contributor',
            'Key Vault Data Access Administrator', 'Virtual Machine Data Access Administrator'}


def sources(d, seen):
    """Every .tf file of a root and the local modules it uses."""
    d = os.path.normpath(d)
    if d in seen or not os.path.isdir(d):
        return []
    seen.add(d)
    out = []
    for f in glob.glob(os.path.join(d, '*.tf')):
        s = open(f, encoding='utf-8').read()
        out.append(s)
        for m in re.findall(r'source\s*=\s*"(\.\./[^"]+)"', s):
            out += sources(os.path.join(d, m), seen)
    return out


# (1) Every Azure root is listed once.
found = {os.path.relpath(os.path.dirname(p), INFRA).replace(os.sep, '/')
         for p in glob.glob(os.path.join(HERE, '*', 'versions.tf')) + glob.glob(os.path.join(INFRA, 'identity', 'entra', 'versions.tf'))}
listed = [r['path'] for r in reg['roots']]
for p in sorted(found - set(listed)):
    errors.append(f'{p}: an Azure root not in deploy.yaml, so nothing says how it is applied')
for p in sorted(set(listed) - found):
    errors.append(f'{p}: in deploy.yaml but not a root')
for p in {x for x in listed if listed.count(x) > 1}:
    errors.append(f'{p}: listed twice')
for r in reg['roots']:
    if r.get('applied_by') not in ('pipeline', 'paw'):
        errors.append(f"{r['path']}: applied_by must be pipeline or paw")
    if r.get('applied_by') == 'paw' and not r.get('reason'):
        errors.append(f"{r['path']}: a workstation root must state why")

# (2) and (3) What each pipeline root grants.
delegate = reg.get('delegate_roles') or {}
assigned = set()
for r in reg['roots']:
    if r.get('applied_by') != 'pipeline' or r['path'] not in found:
        continue
    text = '\n'.join(sources(os.path.join(INFRA, r['path']), set()))
    priv = sorted(set(PRIV.findall(text)))
    if priv:
        errors.append(f"{r['path']}: grants privileged access or sets policy ({', '.join(priv)}), so it must be applied from a privileged access workstation")
    if re.search(r'role_definition_id\s*=', text):
        errors.append(f"{r['path']}: assigns a role by ID, so the check cannot confirm it is a delegate role")
    for role in re.findall(r'role_definition_name\s*=\s*"([^"]+)"', text):
        assigned.add(role)
        if role not in delegate:
            errors.append(f"{r['path']}: assigns {role}, which is not a delegate role")
for role, guid in delegate.items():
    if role in GRANTING:
        errors.append(f'{role}: can grant access, so it cannot be a delegate role')
    if role not in assigned:
        errors.append(f'{role}: a delegate role no pipeline root assigns, so the runner does not need it')
    if not re.fullmatch(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', str(guid)):
        errors.append(f'{role}: its role ID is not a GUID')

# (4) The management root's grants to the runner.
mgmt = open(os.path.join(HERE, 'management', 'pipeline.tf'), encoding='utf-8').read()
for res, role in (('landing_zone_contributor', 'Contributor'), ('landing_zone_delegate', 'Role Based Access Control Administrator'),
                  ('landing_zone_state', 'Storage Blob Data Contributor')):
    block = re.search(rf'resource "azurerm_role_assignment" "{res}" \{{(.*?)\n\}}', mgmt, re.S)
    if not block or not re.search(rf'role_definition_name\s*=\s*"{re.escape(role)}"', block.group(1)):
        errors.append(f'the management root does not give the runner {role} as {res}')
        continue
    body = block.group(1)
    if not re.search(r'principal_id\s*=\s*var\.landing_zone_runner_principal_id', body):
        errors.append(f'{res}: not granted to the landing zone runner')
    if res == 'landing_zone_delegate' and not re.search(r'condition\s*=\s*local\.delegate_condition', body):
        errors.append('the delegate role carries no condition, so the runner could grant any role')
    if res == 'landing_zone_state' and not re.search(r'scope\s*=\s*local\.state_scope', body):
        errors.append('the runner\'s state access is not limited to the pipeline state account')
if 'values(local.deploy.delegate_roles)' not in mgmt or "roleAssignments/write'" not in mgmt or "roleAssignments/delete'" not in mgmt:
    errors.append('the delegate condition is not built from deploy.yaml for both adding and removing assignments')

# (5) The pipeline template.
pipeline_roots = sorted(r['path'] for r in reg['roots'] if r.get('applied_by') == 'pipeline')
m = re.search(r'- ROOT: \[(.*?)\]', tpl)
if not m or sorted(x.strip() for x in m.group(1).split(',')) != pipeline_roots:
    errors.append('the template\'s matrix differs from the pipeline roots')
for needle, why in (('tags: [landing-zone]', 'runs on the protected landing-zone runner'),
                    ('$CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH && $CI_COMMIT_REF_PROTECTED == "true"', 'runs only on the protected main branch'),
                    ('conftest test /tmp/plan.json --policy infra/policy/opa', 'runs the Conftest policy gate on the plan'),
                    ('apply -input=false plan.tfplan', 'applies the reviewed plan file'),
                    ('extends: .azure-workload-identity', 'signs in with the workload identity')):
    if needle not in tpl:
        errors.append(f'the template no longer {why}')
plan = tpl.split('landing-zone-plan:', 1)[-1].split('landing-zone-apply:', 1)[0]
apply = tpl.split('landing-zone-apply:', 1)[-1]
if plan.find('conftest') < 0 or 'apply' in plan.replace('apply-', ''):
    errors.append('the plan job must run the policy gate and apply nothing')
if not re.search(r'environment:\s*\n\s*name: landing-zone/\$ROOT', apply):
    errors.append('the apply job does not wait in the root\'s protected environment')
if re.search(r'auto-approve|CLIENT_SECRET|ARM_CLIENT_SECRET', tpl):
    errors.append('the template applies without a plan file or signs in with a secret')
a = reg.get('approval') or {}
if not a.get('approvers') or (a.get('required') or 0) < 1 or a.get('prevent_self_approval') is not True:
    errors.append('every apply needs an approver who did not start the pipeline')

# (6) The runner and its identity.
lz = [r for r in runners['runners'] if r['id'] == 'landing-zone']
if not lz or not lz[0].get('protected'):
    errors.append('the landing-zone runner is missing or unprotected')
ident = next((w for w in workloads['identities'] if w['name'] == 'runner-landing-zone'), None)
want = {f"tofu-state-{p.rsplit('/', 1)[-1]}" for p in pipeline_roots} | {'gitlab-guard-token'}
have = {g['name'] for g in (ident or {}).get('vault_grants', []) if g.get('role') == 'Key Vault Secrets User'}
if have != want:
    errors.append(f'the runner identity reads {sorted(have)}, not exactly the pipeline roots\' passphrases and the guard\'s token {sorted(want)}')

# (7) The Arizona state copy.
ROOT = os.path.dirname(INFRA)
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
sc = reg.get('state_copy') or {}
if sc.get('region') != 'usgovarizona':
    errors.append('the state copy is not in US Gov Arizona')
for kind in ('pipeline', 'tier0'):
    src, dst = (reg.get('backend') or {}).get(kind) or {}, sc.get(kind) or {}
    if dst.get('from') != src.get('storage_account'):
        errors.append(f'the {kind} state account has no copy in Arizona')
    if not dst.get('storage_account') or dst.get('storage_account') == src.get('storage_account') or not dst.get('passphrases'):
        errors.append(f'the {kind} state copy needs its own account and its passphrases in Arizona')
for k in ('copied', 'shown'):
    d = sc.get(k)
    if not isinstance(d, dt.date) or d > clock:
        errors.append(f'the state copy has no {k} date on or before the demo clock')
if not str(sc.get('record', '')).startswith('evidence/') or not os.path.exists(os.path.join(ROOT, str(sc.get('record', '')))):
    errors.append('the state copy has no record filed in the evidence repository')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(listed)} Azure roots: {len(pipeline_roots)} applied by the pipeline after a second approval, "
      f"{len(listed) - len(pipeline_roots)} from privileged access workstations, and the runner may grant only {len(delegate)} data-plane roles. "
      f"Both state backends are copied to US Gov Arizona, shown {sc['shown']}")
