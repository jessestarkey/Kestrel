"""Check KESTREL's non-privileged access model. ID-2.4.1 to ID-2.4.5.

The rules, from the SADD's ID-2.4 design and AMP Sections 4 and 5:
  (1) Default permissions. A member may register no application, create no group or
      tenant, read no BitLocker key, sign up for nothing, and reset no password, while
      reading the directory stays on, as Microsoft requires. The Entra root builds these
      from this file, and user consent stays with ID-1.6. No user joins a computer to the
      domain, and the directory role sets the same quota. GitLab takes no sign-up, no
      public project, and no personal group or project.
  (2) The catalog. Every Entra and Azure role carries its published ID, every refused
      role gives its reason, every adopted role is held by a grant or by every identity of its kind, and every role a grant
      holds is adopted. No adopted Azure role is one the Key Vault role separation policy
      keeps from people. A role roles.yaml also holds says why it is here too.
  (3) The baseline. Every entitlement bundle has exactly one grant entry, and each grant
      names a bundle. A team's bundle reaches only its own team's GitLab group, Jira
      project, and Confluence space, apart from the shared scopes. A desktop role names a
      host pool whose access package the bundle may request. A bundle kept from the shared
      reports does not reach them. A custom role (ID-2.4.3) fills a stated gap on an edge
      application, with only its non-administrative permissions, and says why it leaves
      out the rest. A team's custom role is held only by that team's bundle.
  (4) Unauthenticated actions. Each has a justification. Every edge application's health
      path and every KESTREL authority's revocation address is inventoried. Each removed
      path names a file that still holds it off. The emergency function answer is stated.
  (5) The AMP names both files.

Run from the repository root:
    python infra/identity/check_non_privileged.py [non-privileged.yaml] [unauthenticated.yaml]
"""
import json, os, re, sys
from urllib.parse import urlparse
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
args = sys.argv[1:] + [None] * 2
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'non-privileged.yaml'), encoding='utf-8'))
unauth = yaml.safe_load(open(args[1] or os.path.join(HERE, 'unauthenticated.yaml'), encoding='utf-8'))
ent = yaml.safe_load(open(os.path.join(HERE, 'entitlements.yaml'), encoding='utf-8'))
roles = yaml.safe_load(open(os.path.join(HERE, 'roles.yaml'), encoding='utf-8'))
tenant_tf = open(os.path.join(HERE, 'entra', 'tenant.tf'), encoding='utf-8').read()
ad = yaml.safe_load(open(os.path.join(INFRA, 'ansible', 'roles', 'ad_structure', 'defaults', 'main.yml'), encoding='utf-8'))
kv_policy = json.load(open(os.path.join(INFRA, 'policy', 'azure', 'definitions', 'kestrel-keyvault-role-separation.json'), encoding='utf-8'))
pki = yaml.safe_load(open(os.path.join(INFRA, 'crypto', 'pki', 'certificate-profiles.yaml'), encoding='utf-8'))
edge = open(os.path.join(INFRA, 'landing-zone', 'edge', 'kestrel.auto.tfvars'), encoding='utf-8').read()
amp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
GUID = re.compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}')
errors = []


def slug(team):
    return team.lower().replace(' ', '-')


# (1) Default permissions.
dp = reg['default_permissions']
role = dp['entra']['default_user_role']
want_role = {'allowedToCreateApps': False, 'allowedToCreateSecurityGroups': False, 'allowedToCreateTenants': False,
             'allowedToReadBitlockerKeysForOwnedDevice': False, 'allowedToReadOtherUsers': True}
for k, v in want_role.items():
    if role.get(k) is not v:
        errors.append(f'entra: {k} must be {str(v).lower()}')
if 'permissionGrantPoliciesAssigned' in role:
    errors.append('entra: user consent belongs to the consent gate of ID-1.6, not the default permissions')
want_tenant = {'allowedToSignUpEmailBasedSubscriptions': False, 'allowEmailVerifiedUsersToJoinOrganization': False,
               'allowedToUseSSPR': False, 'blockMsolPowerShell': True}
for k, v in want_tenant.items():
    if dp['entra']['tenant'].get(k) is not v:
        errors.append(f'entra: {k} must be {str(v).lower()}')
if not re.search(r'defaultUserRolePermissions\s*=\s*(merge\()?local\.default_permissions\.default_user_role', tenant_tf) \
        or 'merge(local.default_permissions.tenant' not in tenant_tf:
    errors.append('the Entra root must build the authorization policy from this file')
quota = dp['active_directory'].get('ms-DS-MachineAccountQuota')
if quota != 0 or ad.get('ad_structure_machine_account_quota') != quota:
    errors.append('no user may join a computer to the domain, and the directory role must set the same quota')
if dp.get('azure') != 'none':
    errors.append('azure: no role may be granted by default')
gl = dp['gitlab']
if gl.get('signup_enabled') is not False or 'public' not in gl.get('restricted_visibility_levels', []) \
        or gl.get('can_create_group') is not False or gl.get('default_projects_limit') != 0 \
        or gl.get('default_project_visibility') != 'private':
    errors.append('gitlab: no sign-up, no public project, and no personal group or project')

# (2) The catalog.
kv_params = kv_policy['properties']['parameters']
kept_from_people = set(kv_params['neverAssigned']['defaultValue']) | set(kv_params['workloadOnly']['defaultValue'])
privileged = {(p, r['role']) for p, rs in roles['platform_roles'].items() for r in rs}
adopted, held_by_default = set(), set()
for platform, entries in reg['platform_roles'].items():
    for e in entries:
        key = (platform, e['role'])
        if platform in ('entra', 'azure') and not GUID.fullmatch(str(e.get('id', ''))):
            errors.append(f"{platform}/{e['role']}: needs the platform's published role ID")
        if e.get('adopted'):
            adopted.add(key)
            if e.get('by_default'):
                held_by_default.add(key)
            if platform == 'azure' and e.get('id') in kept_from_people:
                errors.append(f"azure/{e['role']}: the Key Vault role separation policy keeps it from people")
            if key in privileged and 'roles.yaml' not in e.get('note', ''):
                errors.append(f"{platform}/{e['role']}: roles.yaml also holds it, so say why it is here too")
        elif not e.get('reason'):
            errors.append(f"{platform}/{e['role']}: a refused role needs its reason")

# (3) The baseline.
bundles = {b['id']: b for b in ent['bundles']}
grants = {}
for g in reg['grants']:
    if g['bundle'] in grants:
        errors.append(f"{g['bundle']}: has two grant entries")
    grants[g['bundle']] = g
for b in sorted(set(bundles) - set(grants)):
    errors.append(f'{b}: an entitlement bundle with no grant entry')
for b in sorted(set(grants) - set(bundles)):
    errors.append(f'{b}: a grant entry for no entitlement bundle')
packages = {p['pool']: p for p in ent['cloud_only']['packages']}
apps_block = re.search(r'^apps = \{\n(.*?)^\}', edge, re.M | re.S).group(1)
edge_apps = dict(re.findall(r'^\s+([a-z-]+)\s*=\s*\{(.*)\}\s*$', apps_block, re.M))
held, held_custom = set(), set()
# Custom roles. ID-2.4.3. Each fills a gap no built-in role fits, on an edge application,
# with only that application's non-administrative permissions, and says what it leaves out.
perms = reg.get('application_permissions', {})
custom = {c['id']: c for c in reg.get('custom_roles', [])}
app_role_ids = [c.get('app_role_id') for c in custom.values() if c.get('enforced_by') == 'entra-app-role']
for cid, c in custom.items():
    app = c.get('application')
    if app not in edge_apps or app not in perms:
        errors.append(f'{cid}: names {app}, which is not an edge application with its permissions listed')
        continue
    if not c.get('gap') or not c.get('permissions'):
        errors.append(f'{cid}: a custom role needs the gap it fills and at least one permission')
    for x in c.get('permissions', []):
        if x not in perms[app]:
            errors.append(f'{cid}: {x} is not a permission {app} defines')
        elif perms[app][x].get('admin'):
            errors.append(f'{cid}: {x} is administrative, so only roles.yaml may hold it')
    left = {x['permission'] for x in c.get('left_out', []) if x.get('reason')}
    for x in sorted(set(perms[app]) - set(c.get('permissions', [])) - left):
        if not perms[app][x].get('admin'):
            errors.append(f'{cid}: leaves out {x} without saying why')
    if c.get('enforced_by') == 'entra-app-role':
        if not GUID.fullmatch(str(c.get('app_role_id', ''))) or not c.get('value') or not c.get('team'):
            errors.append(f'{cid}: an Entra app role needs its ID, its claim value, and its team')
    elif c.get('enforced_by') == 'api-management':
        if not c.get('per_nation'):
            errors.append(f'{cid}: an API Management role is one product per nation')
    else:
        errors.append(f"{cid}: enforced by {c.get('enforced_by')}, which is not a mechanism KESTREL builds")
if len(app_role_ids) != len(set(app_role_ids)):
    errors.append('two custom roles share an app role ID')
for bid, g in grants.items():
    b = bundles.get(bid)
    if not b:
        continue
    if bool(g.get('per_team')) != bool(b.get('per_team')):
        errors.append(f'{bid}: per_team must match the entitlement bundle')
    team = '{team}' if b.get('per_team') else slug(b.get('team', ''))
    if not g['roles'] and not g.get('note'):
        errors.append(f'{bid}: a bundle with no grant must say how it gets access')
    for r in g['roles']:
        where, _, what = r['scope'].partition(':')
        if r['platform'] == 'custom':
            c = custom.get(r['role'])
            if where != 'app' or not c or c['application'] != what:
                errors.append(f"{bid}: a custom role must be defined and scoped to its own application")
            elif c.get('team') and slug(c['team']) != team:
                errors.append(f"{bid}: holds {r['role']}, which is another team's role")
            held_custom.add(r['role'])
            continue
        held.add((r['platform'], r['role']))
        if (r['platform'], r['role']) not in adopted:
            errors.append(f"{bid}: holds {r['platform']}/{r['role']}, which is not adopted")
        if r['platform'] != where and not (r['platform'] == 'azure' and where == 'vdi'):
            errors.append(f"{bid}: {r['platform']}/{r['role']} cannot be scoped to {r['scope']}")
        if where == 'vdi':
            p = packages.get(what)
            if not p or bid not in p['requestors']:
                errors.append(f"{bid}: may not request the {what} host pool's access package")
        elif r['scope'] in reg['shared_scopes']:
            if r['scope'] == 'confluence:mission-reports' and b.get('shared_reports') is False:
                errors.append(f'{bid}: is kept from the shared mission reports')
        else:
            last = what.rsplit('/', 1)[-1]
            if last != team:
                errors.append(f"{bid}: {r['scope']} is another team's resource")
for key in sorted(adopted - held - held_by_default):
    errors.append(f'{key[0]}/{key[1]}: adopted, but no grant holds it')
for cid in sorted(set(custom) - held_custom):
    errors.append(f'{cid}: a custom role no grant holds')
if any(r['scope'] != 'app:partner-api' for r in grants.get('partner-user', {}).get('roles', [])):
    errors.append('partner-user: partners reach only the partner API')

# (4) Unauthenticated actions.
actions = {a['id']: a for a in unauth['actions']}
for a in unauth['actions']:
    if not a.get('justification') or not a.get('returns') or not a.get('where'):
        errors.append(f"{a['id']}: an unauthenticated action needs where, what it returns, and its justification")
covered = {c: a['id'] for a in unauth['actions'] for c in a.get('covers', [])}
if 'health_path' not in covered or not edge_apps or any('health_path' not in body for body in edge_apps.values()):
    errors.append('every edge application has a health path, and the health probes must be inventoried')
if 'banner' not in actions:
    errors.append('the banner must be inventoried')
for ca in pki['authorities']:
    for field in ('crl_url', 'ocsp_url'):
        if field in ca:
            host = urlparse(ca[field]).netloc
            a = actions.get(covered.get(field, ''), {})
            if host not in a.get('where', ''):
                errors.append(f"{ca['id']}: its {field} host {host} is not inventoried")
if not unauth.get('emergency_functions'):
    errors.append('state whether any emergency function is unauthenticated')
for r in unauth.get('removed', []):
    path = os.path.join(ROOT, r['held_off_by'])
    if not os.path.isfile(path) or r['setting'] not in open(path, encoding='utf-8').read():
        errors.append(f"{r['path']}: {r['held_off_by']} no longer holds it off with {r['setting']!r}")

# (5) The AMP.
for f in ('non-privileged.yaml', 'unauthenticated.yaml'):
    if f'infra/identity/{f}' not in amp:
        errors.append(f'the AMP must point to {f}')

for e in errors:
    print('ERROR:', e)
if errors:
    sys.exit(1)
print(f"{len(adopted)} non-privileged roles adopted across {len(reg['platform_roles'])} platforms, "
      f"{len(grants)} bundles bound to them, and {len(actions)} unauthenticated actions justified")
