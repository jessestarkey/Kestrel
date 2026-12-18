"""Check who may operate KESTREL's backups and how every copy is encrypted. RC-2.1.1,
RC-2.1.2, RC-2.2.1, and RC-2.2.2.

The rules:
  (1) Every Veeam role binds to an Active Directory group and a Tier 0 CyberArk safe. The
      roles match the ones the role catalog adopts, and the catalog's group holding them
      is both safes' users. A role that can delete copies or shorten retention sits only
      in a dual control safe, apart from the roles that run jobs and restore, and the
      safes differ.
  (2) The local and domain administrator groups hold no Veeam role, the console requires
      MFA and FIPS mode, and the services run as LocalSystem. The MFA-exempt automation
      account sits in the dual control safe and says why it is exempt.
  (3) The repositories' root accounts sit in the dual control safe, with no SSH after
      deployment. Only Veeam's application and the no-delete writer role hold data roles
      on the immutable store.
  (4) Every Veeam job encrypts under its own key, a copy job keeps its sources' keys, and
      a job outside Veeam writes only to a store with a customer-managed key. The
      veeam_security role applies the key manager, the traffic rule, and each job's key,
      and fails on an unencrypted job.
  (5) Veeam encrypts all traffic, and the immutable store takes only HTTPS at TLS 1.2,
      with infrastructure encryption and its customer-managed key. The Confluence job
      writes to it over HTTPS.
  (6) The key manager has a node at each site, rooted in the nShield HSMs, and is in the
      inventory and the cryptographic inventory. The staged exports sit on the backup
      server, on a KVM host volume the storage encryption role encrypts.
  (7) Each Veeam job key rotates within a year, and a retired key stays able to decrypt
      for the longest retention or immutable period of any policy. Its escrow and its
      yearly recovery test are recorded. Every Azure backup key is in the key register
      and rotates within a year.
  (8) The Contingency Plan's Section 4 and the KMP's Section 3 point to this file.
  (9) Four-eyes authorization is on, approved by the Security Administrator account in a
      safe the backup operators do not hold. Every destructive operation names its
      guards: dual control for each Veeam operation, four-eyes only where Veeam applies
      it, and the Resource Guard for each Azure Backup vault operation. The guard excludes
      no operation and sits under a delete lock, every Recovery Services vault is
      associated with it, and a detection raises each destructive request. RC-2.1.2.

Run from the repository root: python infra/backup/check_security.py [security.yaml]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INFRA = os.path.join(ROOT, 'infra')


def load(env, path):
    return yaml.safe_load(open(os.environ.get(env) or path, encoding='utf-8'))


def read(rel):
    p = os.path.join(ROOT, rel)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''


sec = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'security.yaml'), encoding='utf-8'))
# The test points these at edited copies.
jobs = load('BACKUP_JOBS', os.path.join(HERE, 'jobs.yaml'))
priv = load('BACKUP_PRIVILEGED', os.path.join(INFRA, 'identity', 'privileged.yaml'))
role_code = open(os.environ.get('BACKUP_ROLE') or os.path.join(INFRA, 'ansible', 'roles', 'veeam_security', 'tasks', 'main.yml'), encoding='utf-8').read()
policies = yaml.safe_load(open(os.path.join(HERE, 'policies.yaml'), encoding='utf-8'))['policies']
catalog = yaml.safe_load(open(os.path.join(INFRA, 'identity', 'roles.yaml'), encoding='utf-8'))
inventory = yaml.safe_load(open(os.path.join(INFRA, 'ansible', 'inventories', 'datacenter', 'hosts.yml'), encoding='utf-8'))
cmk = yaml.safe_load(open(os.path.join(INFRA, 'crypto', 'keys', 'cmk-register.yaml'), encoding='utf-8'))
crypto = yaml.safe_load(open(os.path.join(INFRA, 'crypto', 'inventory.yaml'), encoding='utf-8'))
store_tf = read('infra/landing-zone/backup/main.tf')
errors = []

access, enc, keys = sec.get('access') or {}, sec.get('encryption') or {}, sec.get('keys') or {}
veeam = access.get('veeam') or {}
safes = {s['name']: s for s in priv['cyberark']['safes']}

# (1) Roles, groups, and safes.
roles = veeam.get('roles') or []
adopted = {e['role'] for e in catalog['platform_roles'].get('veeam', []) if e['adopted']}
if {r['role'] for r in roles} != adopted:
    errors.append(f"the Veeam roles {sorted(r['role'] for r in roles)} differ from the ones the role catalog adopts {sorted(adopted)}")
holders = [g for g in catalog['groups'] if any(x.startswith('veeam/') for x in g['roles'])]
for r in roles:
    name = r['role']
    if not re.fullmatch(r'KESTREL\\[A-Za-z0-9-]+', str(r.get('principal', ''))):
        errors.append(f'{name}: must bind to a KESTREL directory group, never a local account')
    s = safes.get(r.get('safe'))
    if not s:
        errors.append(f"{name}: its safe {r.get('safe')!r} is not in privileged.yaml")
        continue
    if s['tier'] != 'tier0':
        errors.append(f"{name}: the backup server is Tier 0, so {s['name']} must be a Tier 0 safe")
    if r.get('destructive') and not s['dual_control']:
        errors.append(f"{name}: can delete copies or shorten retention, so {s['name']} needs dual control")
    if s.get('retrieve'):
        errors.append(f"{name}: {s['name']} lets its users retrieve the password, so a session would escape PSM")
    if not any(g['group'] == s['users'] and f'veeam/{name}' in g['roles'] for g in holders):
        errors.append(f"{name}: the role catalog's group holding it must be {s['name']}'s users")
destructive = [r for r in roles if r.get('destructive')]
running = [r for r in roles if not r.get('destructive')]
if [r['role'] for r in destructive] != ['Veeam Backup Administrator'] or any(r['role'] == 'Veeam Backup Administrator' for r in running):
    errors.append('only the Backup Administrator role may delete copies or change retention')
if {r['safe'] for r in destructive} & {r['safe'] for r in running}:
    errors.append('the roles that run jobs and restore must sit in a different safe from the role that deletes')
if len({r['principal'] for r in roles}) != len(roles):
    errors.append('each Veeam role binds to its own group')

# (2) Removed principals and console settings.
if not {'BUILTIN\\Administrators', 'KESTREL\\Domain Admins'} <= set(veeam.get('removed') or []):
    errors.append('the local Administrators and Domain Admins groups must hold no Veeam role')
console = veeam.get('console') or {}
if console.get('mfa') is not True or console.get('fips_mode') is not True:
    errors.append('the console must require MFA and run in FIPS mode')
if console.get('service_account') != 'LocalSystem':
    errors.append("Veeam's services must run as LocalSystem, or their account gains full console access")
auto = veeam.get('automation_account') or {}
if not safes.get(auto.get('safe'), {}).get('dual_control') or not str(auto.get('reason') or '').strip():
    errors.append('the MFA-exempt automation account must sit in a dual control safe and say why it is exempt')

# (3) Repositories and the immutable store.
repo = access.get('repositories') or {}
if not safes.get(repo.get('root_safe'), {}).get('dual_control') or repo.get('ssh_after_deployment') is not False:
    errors.append('the repositories keep no SSH after deployment, and their root accounts sit in a dual control safe')
# The account's own identity reads its key, which is not a data role on the copies.
given = set()
for name, custom in re.findall(r'role_definition_(?:name|id)\s*=\s*(?:"([^"]+)"|azurerm_role_definition\.(\w+))', store_tf):
    given.add(name or {'writer': 'KESTREL Backup Writer', 'veeam_immutability': 'KESTREL Veeam Immutability'}.get(custom, custom))
given -= {'Key Vault Crypto Service Encryption User'}
if given - set((access.get('immutable_store') or {}).get('data_roles') or []):
    errors.append(f'the immutable store grants data roles {sorted(given)}, beyond the ones this file allows')
if re.search(r'blobs/delete', store_tf):
    errors.append("the immutable store's writer role must not delete")

# (4) Each job's key.
seen = set()
for j in jobs.get('jobs') or []:
    e = j.get('encryption')
    if j['platform'] == 'veeam' and j.get('kind') == 'backup-copy':
        if e != 'source':
            errors.append(f"job {j['id']}: a copy job keeps each source job's key, so its copies stay in their sets")
    elif j['platform'] == 'veeam':
        if e != 'job-key':
            errors.append(f"job {j['id']}: must encrypt under its own key in the key manager")
        seen.add(j['id'])
    elif e != 'store' or 'customer_managed_key' not in store_tf:
        errors.append(f"job {j['id']}: must write only to a store with a customer-managed key")
for need in ('Add-VBRKMSServer', 'New-VBREncryptionOptions', '-KMSServer', 'Add-VBRNetworkTrafficRule', '-EnableEncryption', 'Remove-VBRUserRoleAssignment'):
    if need not in role_code:
        errors.append(f'the veeam_security role does not apply {need}')
if 'failed_when: veeam_security_unencrypted.output | length > 0' not in role_code:
    errors.append('the veeam_security role must fail on an unencrypted job')

# (5) In transit.
rule = (enc.get('in_transit') or {}).get('veeam_traffic_rule') or {}
if rule.get('encrypt') is not True or rule.get('source') != '0.0.0.0-255.255.255.255' or rule.get('target') != '0.0.0.0-255.255.255.255':
    errors.append("Veeam's traffic rule must encrypt every path, inside one network too")
for need in ('min_tls_version                   = "TLS1_2"', 'https_traffic_only_enabled        = true', 'infrastructure_encryption_enabled = true', 'customer_managed_key {'):
    if need not in store_tf:
        errors.append(f'the immutable store must set {need.split()[0]}')
if 'https://stkestrelbackupaz.blob.core.usgovcloudapi.net/' not in read('infra/kubernetes/confluence/backup.yaml'):
    errors.append('the Confluence job must write to the immutable store over HTTPS')

# (6) The key manager and the staged exports.
groups = {}


def walk(node):
    for k, v in (node or {}).items():
        groups[k] = set((v or {}).get('hosts') or {}) | groups.get(k, set())
        if isinstance(v, dict):
            walk(v.get('children'))


walk(inventory)
km = enc.get('key_manager') or {}
nodes = groups.get(km.get('group'), set())
if set(km.get('nodes') or []) != nodes or not any(n.startswith('dc-') for n in nodes) or not any(n.startswith('alt-') for n in nodes):
    errors.append('the key manager needs one node at each site, and the inventory must hold the same nodes')
if 'nShield' not in str(km.get('root_of_trust')):
    errors.append('the key manager must be rooted in the nShield HSMs')
if not any(e['id'] == 'backup-encryption' for e in crypto['entries']):
    errors.append('the cryptographic inventory must record backup encryption')
st = enc.get('staging') or {}
file_paths = {p for j in jobs.get('jobs') or [] if j.get('kind') == 'file' for p in j.get('paths') or []}
if set(st.get('paths') or []) != file_paths or st.get('host_group') != 'veeam_backup_servers' or not os.path.isdir(os.path.join(ROOT, st.get('at_rest', '-'))):
    errors.append("the staged exports must be every file job's paths, on the backup server, under the KVM storage encryption role")

# (7) Key lifecycle.
DAYS = {'daily': 1, 'weekly': 7, 'monthly': 31}
longest = max(max([n * DAYS[u] for u, n in p['retention'].items()] + [p['immutable_days']]) for p in policies.values())
vk = keys.get('veeam') or {}
if vk.get('rotate_days', 10**6) > 365:
    errors.append('each Veeam job key rotates within a year')
if vk.get('retired_kept_days', 0) < longest:
    errors.append(f"a retired Veeam job key is kept {vk.get('retired_kept_days')} days, shorter than the longest copy's {longest}")
if '{job}' not in str(vk.get('name')) or not vk.get('escrow') or not vk.get('recovery_test'):
    errors.append('each Veeam job key is named for its job, with its escrow and its yearly recovery test recorded')
register = {(k['spoke'], k['name']): k for k in cmk['keys']}
rotate = cmk['defaults']['rotate_days']
for k in keys.get('azure') or []:
    r = register.get((k['spoke'], k['name']))
    if not r:
        errors.append(f"{k['spoke']}/{k['name']}: a backup key that is not in the key register")
    elif r.get('rotate_days', rotate) > 365:
        errors.append(f"{k['spoke']}/{k['name']}: a backup key must rotate within a year")

# (8) The plans.
cp = open(os.environ.get('BACKUP_CP') or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read()
kmp = read('tools/github/wiki/Key-Management-Plan.md')
sec4 = re.search(r'^## 4\. .*?(?=^## )', cp, re.M | re.S)
sec3 = re.search(r'^## 3\. .*?(?=^## )', kmp, re.M | re.S)
for name, s in (("the Contingency Plan's Section 4", sec4), ("the KMP's Section 3", sec3)):
    if not s or 'blob/main/infra/backup/security.yaml)' not in s.group(0):
        errors.append(f'{name} does not point to infra/backup/security.yaml')

# (9) Destructive operations. RC-2.1.2.
if console.get('four_eyes') is not True or not 1 <= int(console.get('four_eyes_expiry_days') or 0) <= 30:
    errors.append("Veeam's four-eyes authorization must be on, with requests expiring within 1 to 30 days")
approver = next((r for r in roles if r['role'] == 'Veeam Security Administrator'), None)
admin_safe = safes.get(next((r['safe'] for r in destructive), None), {})
if not approver or approver.get('destructive'):
    errors.append('the Veeam Security Administrator approves four-eyes requests and must hold no destructive duty')
elif safes.get(approver['safe'], {}).get('users') == admin_safe.get('users'):
    errors.append("the four-eyes approver's safe must be held by a group outside the backup operators")
ops = sec.get('destructive_operations') or []
GUARDS = {'four-eyes', 'dual-control', 'lock', 'resource-guard'}
# Four-eyes covers deletion and user changes only, so retention, job state, and locks
# must rest on dual control.
for need in ('Delete a backup', 'retention period', 'Disable or delete a job', 'immutability lock', 'Azure Backup vault'):
    if not any(need in o.get('operation', '') for o in ops):
        errors.append(f'the destructive operations name nothing for {need!r}')
for o in ops:
    g = set(o.get('guards') or [])
    if not g or not g <= GUARDS:
        errors.append(f"{o.get('operation')}: guards {sorted(g)} must be some of {sorted(GUARDS)}")
    if 'Azure' in o.get('operation', ''):
        if 'resource-guard' not in g:
            errors.append(f"{o['operation']}: an Azure Backup vault's operation must need the Resource Guard")
    elif 'dual-control' not in g:
        errors.append(f"{o['operation']}: a Veeam operation must need dual control on the Backup Administrator's safe")
    if 'four-eyes' in g and not re.search(r'Delete a backup|Remove a repository|user, role, or MFA', o['operation']):
        errors.append(f"{o['operation']}: Veeam's four-eyes authorization does not cover it")
ab = access.get('azure_backup') or {}
guard = (ab.get('resource_guard') or {})
if 'resource "azurerm_data_protection_resource_guard" "backup"' not in store_tf or not re.search(r'vault_critical_operation_exclusion_list\s*=\s*\[\]', store_tf):
    errors.append("the backup store's root must build the Resource Guard with no operation excluded")
if ab.get('excluded_operations') != []:
    errors.append('the Resource Guard excludes no operation')
if not re.search(r'lock_level\s*=\s*"CanNotDelete"', store_tf):
    errors.append('the Resource Guard must sit under a delete lock')
for f in glob.glob(os.path.join(INFRA, '**', '*.tf'), recursive=True):
    text = open(f, encoding='utf-8').read()
    for name in re.findall(r'^resource "azurerm_recovery_services_vault" "(\w+)"', text, re.M):
        if not re.search(rf'vault_id\s*=\s*azurerm_recovery_services_vault\.{name}\.id', text) or 'azurerm_recovery_services_vault_resource_guard_association' not in text:
            errors.append(f'{os.path.relpath(f, ROOT)}: vault {name} is not associated with the Resource Guard')
    if re.search(r'^resource "azurerm_data_protection_backup_vault"', text, re.M):
        errors.append(f'{os.path.relpath(f, ROOT)}: a Backup vault has no Resource Guard association in OpenTofu, so use a Recovery Services vault')
det = read('infra/splunk/detections/backup-health.yaml')
if 'name: Backup destructive operation requested' not in det:
    errors.append('no detection raises each destructive backup request')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(roles)} Veeam roles bound to Tier 0 safes, {len(destructive)} of them under dual control, "
      f"{len(seen)} Veeam jobs each under its own key, keys kept {vk['retired_kept_days']} days against the longest copy's {longest}, "
      f"and {len(keys.get('azure') or [])} cloud backup keys in the register")
