"""Check where KESTREL's backup copies are locked. RC-2.3.1.

The rules:
  (1) Every Veeam repository in jobs.yaml, and every store a non-Veeam job writes to, has
      one entry in immutability.yaml, and the file names nothing else.
  (2) Every entry is in compliance or governance mode and says who could release its
      lock. A governance entry also says why it is not in compliance mode.
  (3) Every entry's lock setting is in the file it names.
  (4) Every Veeam backup job is copied to at least one off-site repository in compliance
      mode, and every other job writes to a compliance-mode store. So every backup set has
      a copy that no account can unlock.
  (5) The compliance-mode bucket is created with S3 Object Lock and versioning, has no
      default retention, keeps at least two copies under a compliant ILM rule that uses
      no Cloud Storage Pool, and its writer's key sits in a dual control safe.
  (6) In the Arizona store, the shared home's container policy is locked for the 4h
      objective's period, and every other job's container policy is locked for its own
      system's objective's period. Blob soft delete is off as Veeam requires, and the action that
      sets a version's lock is held only by Veeam's application on its own container.
  (7) The Contingency Plan's Section 4 states each objective's lock period, and each
      repository and store with its mode.
  (8) The lock proof names its cadence, team, scope, and expected result.

Run from the repository root: python infra/backup/check_immutability.py [register]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'immutability.yaml'), encoding='utf-8'))
# The test points these at edited copies.
jobs = yaml.safe_load(open(os.environ.get('BACKUP_JOBS') or os.path.join(HERE, 'jobs.yaml'), encoding='utf-8'))
cp = open(os.environ.get('BACKUP_CP') or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read()
store_tf = open(os.environ.get('BACKUP_STORE_TF') or os.path.join(ROOT, 'infra', 'landing-zone', 'backup', 'main.tf'), encoding='utf-8').read()
policies = yaml.safe_load(open(os.path.join(HERE, 'policies.yaml'), encoding='utf-8'))['policies']
priv = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'privileged.yaml'), encoding='utf-8'))
safes = {s['name']: s for s in priv['cyberark']['safes']}
errors = []
repos = reg.get('repositories') or {}
stores = reg.get('stores') or {}
entries = {**repos, **stores}


def read(rel):
    path = os.path.join(ROOT, rel)
    return open(path, encoding='utf-8').read() if os.path.exists(path) else ''


# (1) Coverage.
defined = set(((jobs.get('veeam') or {}).get('repositories') or {}).keys())
written = {j['store']['container'] for j in jobs.get('jobs') or [] if j.get('store')}
for name in sorted(defined - set(repos)):
    errors.append(f'{name}: a Veeam repository with no entry in immutability.yaml')
for name in sorted(set(repos) - defined):
    errors.append(f'{name}: an entry for a repository jobs.yaml does not define')
for name in sorted(written - set(stores)):
    errors.append(f'{name}: a store a backup job writes to, with no entry in immutability.yaml')
for name in sorted(set(stores) - written):
    errors.append(f'{name}: an entry for a store no backup job writes to')

# (2) and (3) Each entry.
for name, e in entries.items():
    if e.get('mode') not in ('compliance', 'governance'):
        errors.append(f'{name}: mode must be compliance or governance')
    if not str(e.get('released_by') or '').strip() or not str(e.get('mechanism') or '').strip():
        errors.append(f'{name}: names its lock and who could release it')
    if e.get('mode') == 'governance' and not str(e.get('why') or '').strip():
        errors.append(f'{name}: a governance-mode copy says why it is not in compliance mode')
    v = e.get('verify') or {}
    if not v.get('text') or v['text'] not in read(v.get('file') or ''):
        errors.append(f"{name}: its lock setting is not in {v.get('file')}")

# (4) A compliance-mode copy of every backup set.
locked = {n for n, e in repos.items() if e.get('mode') == 'compliance' and e.get('offsite')}
copied = set()
for j in jobs.get('jobs') or []:
    if j.get('kind') == 'backup-copy' and locked & set(j.get('targets') or []):
        copied |= set(j.get('sources') or [])
for j in jobs.get('jobs') or []:
    if j.get('platform') == 'veeam' and j.get('repository') and j['id'] not in copied:
        errors.append(f"job {j['id']}: no copy job sends it to an off-site repository in compliance mode")
    if j.get('store') and (stores.get(j['store']['container']) or {}).get('mode') != 'compliance':
        errors.append(f"job {j['id']}: writes to a store that is not in compliance mode")

# (5) The bucket.
for name, e in repos.items():
    b = e.get('bucket')
    if b is None:
        continue
    ilm = b.get('ilm') or {}
    if b.get('object_lock') is not True or b.get('versioning') is not True:
        errors.append(f'{name}: the bucket is created with S3 Object Lock and versioning')
    if b.get('default_retention') != 'none':
        errors.append(f'{name}: the bucket has no default retention, since Veeam sets retention on each object')
    if (ilm.get('copies') or 0) < 2 or ilm.get('cloud_storage_pool') is not False:
        errors.append(f'{name}: a compliant ILM rule keeps at least two copies and uses no Cloud Storage Pool')
    if b.get('platform_services') is not False:
        errors.append(f'{name}: platform services stay off, so no copy leaves the grid')
    if not safes.get((b.get('writer') or {}).get('safe'), {}).get('dual_control'):
        errors.append(f"{name}: the writer's key sits in a dual control safe")
    if b.get('name') != (jobs['veeam']['repositories'].get(name) or {}).get('storagegrid_bucket'):
        errors.append(f'{name}: the bucket differs from the one jobs.yaml names')

# (6) The Arizona store.
pol = re.search(r'resource "azurerm_storage_container_immutability_policy" "confluence" \{(.*?)\n\}', store_tf, re.S)
if not pol or not re.search(r'^\s*locked\s*=\s*true', pol.group(1), re.M) or 'local.policies["4h"].immutable_days' not in pol.group(1):
    errors.append("the shared home's container policy must be locked for the 4h objective's period")
# Every other job's container takes the same policy for its own system's objective.
# SAR-2030-004.
svc = re.search(r'resource "azurerm_storage_container_immutability_policy" "service" \{(.*?)\n\}', store_tf, re.S)
if not svc or not re.search(r'^\s*locked\s*=\s*true', svc.group(1), re.M) or 'local.policies[each.value].immutable_days' not in svc.group(1):
    errors.append("every other job's container policy must be locked for its system's objective's period")
if re.search(r'^\s*delete_retention_policy\s*\{', store_tf, re.M):
    errors.append('blob soft delete must stay off in the Arizona store, which Veeam requires')
holders = re.findall(r'resource "azurerm_role_definition" "(\w+)" \{(?:(?!\nresource ).)*?runAsSuperUser', store_tf, re.S)
if holders != ['veeam_immutability']:
    errors.append(f'only the Veeam immutability role may carry runAsSuperUser, not {holders}')
assign = re.search(r'resource "azurerm_role_assignment" "veeam_immutability" \{(.*?)\n\}', store_tf, re.S)
if not assign or 'azurerm_storage_container.veeam.id' not in assign.group(1) or 'var.veeam_principal_id' not in assign.group(1):
    errors.append("the Veeam immutability role must be assigned to Veeam's application on its own container")

# (7) The Contingency Plan.
sec4 = re.search(r'^## 4\. .*?(?=^## )', cp, re.M | re.S)
sec4 = sec4.group(0) if sec4 else ''
for obj, p in policies.items():
    if not re.search(rf'^\| [^|]*\(`{re.escape(obj)}`\) \| {p["immutable_days"]} days \|', sec4, re.M):
        errors.append(f"{obj}: the Contingency Plan's Section 4 does not state its {p['immutable_days']}-day lock")
for name, e in entries.items():
    if not re.search(rf'^\| `{re.escape(name)}` \|.*\| {str(e.get("mode", "")).capitalize()} \|\s*$', sec4, re.M):
        errors.append(f"{name}: the Contingency Plan's Section 4 does not list it in {e.get('mode')} mode")

# (8) The proof.
proof = reg.get('proof') or {}
for k in ('cadence', 'team', 'scope', 'attempt', 'expect'):
    if not str(proof.get(k) or '').strip():
        errors.append(f'the lock proof names no {k}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
comp = sum(e['mode'] == 'compliance' for e in entries.values())
print(f'{len(entries)} backup copies registered, {comp} in compliance mode, and every backup set copied off site '
      f'to a compliance-mode copy, locked {min(p["immutable_days"] for p in policies.values())} to '
      f'{max(p["immutable_days"] for p in policies.values())} days by objective')
