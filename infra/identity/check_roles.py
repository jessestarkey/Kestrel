"""Check KESTREL's privileged role catalog and group baseline against the AMP. ID-4.1.

The rules:
  (1) Every built-in role has a well-formed ID where its platform publishes one, and
      every role the platform ships but KESTREL refuses gives its reason. Every adopted
      role is held by at least one group, and every role a group holds is adopted.
  (2) Every surface has an administering group: each named surface, each spoke, and
      each spoke cluster the landing zone builds.
  (3) In the cloud, a team administers only spokes and clusters it owns, and only once
      it runs its own production spoke. The hub belongs to the Platform Team.
  (4) Tier 0 roles go only to Tier 0 groups, and Tier 0 groups hold only the named
      Tier 0 administrators, apart from the approver groups, which hold no admin role.
  (5) The Security Team and the CSSP hold read and audit roles only, apart from the
      named exceptions, each carried by the group the register names.
  (6) No group spans the HSMs and the cloud tenants.
  (7) A group that administers is activated just in time. Only read, approve, and the
      detection content exception may be standing.
  (8) The baseline matches what is built: every group privileged.yaml names, each
      spoke's cluster admin group ID, the Azure role IDs privileged.yaml governs, the
      Entra groups that hold directory roles, and each administrative unit's
      administering group, which holds the unit-scoped roles and states its scope.
  (9) The AMP's appendix still points to this catalog.
  (10) Only the logging-admin exception's group administers the security monitoring
      platform. Every other administering group on a data center or alternate site
      surface excludes it, so no infrastructure administrator holds rights over the
      servers that store the audit records. The detection content and containment
      exceptions reach only the detection project and the containment playbooks, not the
      platform's servers. DE-3.3.2.
  (11) Every custom role fills a recorded gap, and every gap names a custom role that
      exists. A custom role holds none of the broad permissions its platform's check
      refuses, and names the ones it leaves out. A Splunk role imports no other role and
      writes to named apps only, and a SOAR role runs only playbooks in named
      repositories and edits no playbook code. A custom role is held by a group or by a
      named pipeline, never both. A Defender role changes no setting or role and reaches
      named device groups only. ID-4.1.2.

Run from the repository root: python infra/identity/check_roles.py [register]
"""
import fnmatch, glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'roles.yaml'), encoding='utf-8'))
priv = yaml.safe_load(open(os.path.join(HERE, 'privileged.yaml'), encoding='utf-8'))
amp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
tfvars = open(os.path.join(HERE, 'entra', 'kestrel.auto.tfvars'), encoding='utf-8').read()
GUID = re.compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}')
errors = []

# The spokes the landing zone builds, with their owners and clusters.
spokes = {}
for f in glob.glob(os.path.join(ROOT, 'infra', 'landing-zone', 'spokes', '*.tfvars')):
    t = open(f, encoding='utf-8').read()
    name = re.search(r'^name\s*=\s*"([^"]+)"', t, re.M)
    if not name:
        continue
    owner = re.search(r'owner-team\s*=\s*"([^"]+)"', t)
    cluster = re.search(r'^cluster_admin_group_object_id\s*=\s*"([^"]+)"', t, re.M)
    spokes[name.group(1)] = {'owner': owner.group(1) if owner else None, 'cluster': cluster.group(1) if cluster else None}

# (1) The catalog.
roles = {}
for platform, entries in reg['platform_roles'].items():
    for e in entries:
        key = f"{platform}/{e['role']}"
        if platform in ('entra', 'azure', 'aks') and not GUID.fullmatch(str(e.get('id', ''))):
            errors.append(f'{key}: needs the platform\'s published role ID')
        if e['adopted']:
            if e.get('tier') not in ('tier0', 'tier1') or e.get('access') not in ('admin', 'read', 'approve'):
                errors.append(f'{key}: an adopted role needs a tier and an access kind')
            roles[key] = e
        elif not e.get('reason'):
            errors.append(f'{key}: a refused role must give its reason')
custom = {f"{p}/{c['role']}": c for p, cs in reg.get('custom_roles', {}).items() for c in cs}
for key, c in custom.items():
    if c.get('tier') not in ('tier0', 'tier1') or c.get('access') not in ('admin', 'read', 'approve'):
        errors.append(f'{key}: a custom role needs a tier and an access kind')
    roles[key] = c
groups = reg['groups']
held = {r for g in groups for r in g['roles']}
for r in sorted(held - roles.keys()):
    errors.append(f'{r}: a group holds a role the catalog does not adopt')
for r in sorted(roles.keys() - held):
    if not custom.get(r, {}).get('held_by'):
        errors.append(f'{r}: is adopted but no group holds it')


def cloud(surface):
    return any(fnmatch.fnmatch(surface, p) for p in reg['cloud_surfaces'])


# (2) Every surface is administered.
needed = set(reg['surfaces']) | {f'spoke:{s}' for s in spokes} | {f'cluster:{s}' for s, v in spokes.items() if v['cluster']}
administered = {s for g in groups for s in g['surfaces'] if any(roles.get(r, {}).get('access') == 'admin' for r in g['roles'])}
for s in sorted(needed - administered):
    errors.append(f'{s}: no group administers this surface')
for s in sorted({s for g in groups for s in g['surfaces']} - needed):
    errors.append(f'{s}: is not a surface KESTREL has')

# (3) Cloud administration follows spoke ownership.
prod_owners = {v['owner'] for s, v in spokes.items() if s.endswith('-prod')}
for g in groups:
    if g['team'] in ('Tier 0', 'Approvers', 'Security Team', 'CSSP', 'IT Operations'):
        continue
    for s in g['surfaces']:
        if not cloud(s):
            continue
        if g['team'] not in prod_owners:
            errors.append(f"{g['group']}: {g['team']} runs no production spoke, so it holds no cloud role")
        if s == 'hub' and g['team'] != 'Platform':
            errors.append(f"{g['group']}: only the Platform Team administers the hub")
        if ':' in s and spokes.get(s.split(':')[1], {}).get('owner') != g['team']:
            errors.append(f"{g['group']}: {s} belongs to another team")

# (4) Tier 0.
for g in groups:
    t0 = [r for r in g['roles'] if roles.get(r, {}).get('tier') == 'tier0' and roles[r]['access'] == 'admin']
    if t0 and (g['tier'] != 'tier0' or g['team'] != 'Tier 0'):
        errors.append(f"{g['group']}: holds Tier 0 roles {t0} but is not a Tier 0 administrators group")
    if g['team'] == 'Approvers' and any(roles.get(r, {}).get('access') != 'approve' for r in g['roles']):
        errors.append(f"{g['group']}: an approver group holds only approval rights")
    if g['tier'] == 'tier0' and g['team'] not in ('Tier 0', 'Approvers'):
        errors.append(f"{g['group']}: a Tier 0 group belongs to the Tier 0 administrators")
if len(reg.get('tier0_administrators', [])) < 2:
    errors.append('Tier 0 needs at least two named administrators, so one can approve the other')

# (5) The Security Team and the CSSP.
exceptions = reg['security_exceptions']
for g in groups:
    if g['team'] not in ('Security Team', 'CSSP'):
        continue
    writes = [r for r in g['roles'] if roles.get(r, {}).get('access') != 'read']
    carriers = exceptions.get(g.get('exception'), [])
    if writes and g['group'] not in (carriers if isinstance(carriers, list) else [carriers]):
        errors.append(f"{g['group']}: the Security Team and the CSSP hold read and audit roles, apart from the named exceptions")
for name, holders in exceptions.items():
    for holder in holders if isinstance(holders, list) else [holders]:
        if holder == 'pending':
            if not any(name.split('-')[0] in gap['need'].lower() for gap in reg.get('gaps', [])):
                errors.append(f'{name}: a pending exception needs a recorded gap')
        elif not any(g['group'] == holder and g.get('exception') == name for g in groups):
            errors.append(f'{name}: names {holder}, which does not carry it')

# (6) No group spans the HSMs and the cloud tenants.
for g in groups:
    if 'pki-hsm' in g['surfaces'] and any(cloud(s) for s in g['surfaces']):
        errors.append(f"{g['group']}: spans the HSMs and the cloud tenants")

# (7) Just in time.
for g in groups:
    if g['jit'] not in ('pim-group', 'pim-azure', 'cyberark', 'standing'):
        errors.append(f"{g['group']}: unknown activation {g['jit']}")
    admin = [r for r in g['roles'] if roles.get(r, {}).get('access') == 'admin']
    if g['jit'] == 'standing' and admin and g.get('exception') != 'detection-content':
        errors.append(f"{g['group']}: an administering group must be activated just in time")

# (10) The security monitoring platform's servers.
logging_admin = exceptions.get('logging-admin')
for g in groups:
    admin = [r for r in g['roles'] if roles.get(r, {}).get('access') == 'admin']
    if not admin or g['group'] == logging_admin or g.get('exception') in ('detection-content', 'containment'):
        continue
    if 'security-platform' in g['surfaces']:
        errors.append(f"{g['group']}: only {logging_admin} administers the security monitoring platform")
    elif {'datacenter', 'alternate-site'} & set(g['surfaces']) and 'security-platform' not in g.get('excludes', []):
        errors.append(f"{g['group']}: administers data center servers without excluding the security monitoring platform")

# (11) Custom roles.
REFUSED = {
    'splunk': {'admin_all_objects', 'edit_roles', 'edit_user', 'change_authentication', 'delete_by_keyword', 'can_delete', 'rest_apps_management', 'edit_server', 'restart_splunkd', 'install_apps'},
    'soar': {'Playbooks Edit', 'Playbooks Edit Code', 'Playbooks Delete', 'Assets Edit', 'Assets Delete', 'Apps Edit', 'Administration'},
    'defender': {'Authorization (Manage)', 'Core security settings (Manage)', 'Detection tuning (Manage)', 'System settings (Manage)'},
}
gaps = {gap['need']: gap for gap in reg.get('gaps', [])}
for need, gap in gaps.items():
    if gap.get('filled_by') not in custom:
        errors.append(f"{need}: a gap must name the custom role that fills it")
for key, c in custom.items():
    platform = key.split('/')[0]
    if c.get('fills') not in gaps or gaps[c['fills']].get('filled_by') != key:
        errors.append(f'{key}: a custom role must fill a recorded gap')
    if platform not in REFUSED:
        errors.append(f'{key}: no refused permission list exists for {platform}')
        continue
    if not REFUSED[platform] <= set(c.get('left_out', [])):
        errors.append(f'{key}: must name every broad permission it leaves out, {sorted(REFUSED[platform] - set(c.get("left_out", [])))}')
    if platform == 'splunk':
        given = set(c.get('capabilities', []))
        if c.get('import_roles') or not c.get('app_write') or given & REFUSED['splunk'] or not given:
            errors.append(f'{key}: a Splunk custom role imports no role, writes only to named apps, and holds only narrow capabilities')
    if platform == 'soar':
        given = {f'{obj} {p}' for obj, ps in c.get('permissions', {}).items() for p in ps}
        if given & REFUSED['soar'] or not c.get('repositories') or '*' in c['repositories']:
            errors.append(f'{key}: a SOAR custom role runs playbooks from named repositories only and edits no playbook')
    if platform == 'defender':
        if set(c.get('permissions', [])) & REFUSED['defender'] or not c.get('device_groups'):
            errors.append(f'{key}: a Defender custom role changes no setting and reaches named device groups only')
    holders = [g['group'] for g in groups if key in g['roles']]
    if bool(holders) == bool(c.get('held_by')):
        errors.append(f'{key}: is held by a group or by a named pipeline, never both or neither')

# (8) Matches what is built.
by_name = {g['group']: g for g in groups}
named = {g['group'] for g in priv['entra_groups']} | {g.get('approvers') for g in priv['entra_groups'] if g.get('approvers')}
for s in priv['cyberark']['safes']:
    named |= {s['users'], s['approvers']}
for n in sorted(named - by_name.keys()):
    errors.append(f'{n}: privileged.yaml names it but the baseline does not')
for s in priv['cyberark']['safes']:
    u = by_name.get(s['users'])
    if u and 'cyberark/Safe user' not in u['roles']:
        errors.append(f"{s['users']}: uses {s['name']} but holds no safe user role")
    if s['name'] in ('KESTREL-HSM', 'KESTREL-PKI') and u and 'pki-hsm' not in u['surfaces']:
        errors.append(f"{s['users']}: uses {s['name']} but does not list the pki-hsm surface")
for s in priv['cyberark']['safes']:
    if s['tier'] == 'tier0' and by_name.get(s['users'], {}).get('team') != 'Tier 0':
        errors.append(f"{s['name']}: a Tier 0 safe's users must be a Tier 0 administrators group")
for g in priv['entra_groups']:
    if g['group'] in by_name and by_name[g['group']]['jit'] != 'pim-group':
        errors.append(f"{g['group']}: is a PIM for Groups group, so its baseline activation is pim-group")
for spoke, v in spokes.items():
    if not v['cluster']:
        continue
    holder = [g for g in groups if f'cluster:{spoke}' in g['surfaces'] and 'aks/Azure Kubernetes Service RBAC Cluster Admin' in g['roles']]
    if not holder or holder[0]['object_id'] != v['cluster']:
        errors.append(f'{spoke}: its cluster admin group ID does not match the baseline')
ids = {e['role']: e['id'] for e in reg['platform_roles']['azure']}
for r in priv['azure_roles']:
    if ids.get(r['role']) != r['id']:
        errors.append(f"{r['role']}: privileged.yaml's role ID differs from the catalog's")
built = set(re.findall(r'^\s+"([^"]+)"\s*=', tfvars.split('units =')[0], re.M))
for g in groups:
    if any(r.startswith('entra/') for r in g['roles']) and g['group'] not in built:
        errors.append(f"{g['group']}: holds directory roles but the Entra root does not build it")
unit_admins = set(re.findall(r'administered_by\s*=\s*"([^"]+)"', tfvars))
for g in groups:
    unit = [r for r in g['roles'] if r in reg['unit_scoped_roles']]
    if unit and not g.get('scope'):
        errors.append(f"{g['group']}: holds unit-scoped roles, so it must state its scope")
    if g['group'] in unit_admins and set(reg['unit_scoped_roles']) - set(g['roles']):
        errors.append(f"{g['group']}: administers an administrative unit but lacks the unit-scoped roles")
for g in groups:
    if not GUID.fullmatch(g['object_id']):
        errors.append(f"{g['group']}: needs an object ID")

# (9) The AMP points here.
if 'Privileged Role Catalog / GBAC Baseline' not in amp or 'roles.yaml' not in amp:
    errors.append("the AMP's appendix no longer points to roles.yaml")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(roles)} adopted roles across {len(reg['platform_roles'])} platforms, {len(groups)} groups "
      f"covering {len(needed)} surfaces, {len(custom)} custom roles filling {len(gaps)} gaps")
