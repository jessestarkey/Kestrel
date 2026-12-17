"""Check KESTREL's entitlement catalog and access request workflow. ID-1.7.1 to ID-1.7.3.

The rules:
  (1) Every role in the system description's People table has exactly one bundle, and
      every bundle is for a role the table names.
  (2) A mission team's raw collection is reached only by that team's own bundle, so no
      bundle spans both payload vendors' data.
  (3) No one approves and provisions the same access. No approver is IT Operations, the
      request workflow approves before it provisions, and the request refuses a
      provisioner who is the approver of record.
  (4) A request needs the training and rules of behavior acknowledgment AMP Section 4
      requires, and a role change or departure removes the old bundle.
  (5) Every approved AI use case that can act has exactly one bundle approving its
      actions, and every agent approval names such a use case.
  (6) No bundle grants a privileged group. Privileged access stays in roles.yaml.
  (7) Every VDI host pool's access package matches the Entra root: the same pools, a
      180-day assignment, a quarterly review that removes undecided members, and
      requestors that are bundles.
  (8) AMP Section 5 and the Appendix link this file.
  (9) Unused permissions are proposed for removal after at most 90 days, the approver
      decides within 14, an undecided proposal is removed, the analysis covers bundles and
      cloud roles daily, and AMP Section 5 states the same terms (ID-1.7.3).

Run from the repository root: python infra/identity/check_entitlements.py [catalog]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
cat = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'entitlements.yaml'), encoding='utf-8'))
sysdesc = open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read()
amp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
uses = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'ai', 'use-cases.yaml'), encoding='utf-8'))['use_cases']
roles = yaml.safe_load(open(os.path.join(HERE, 'roles.yaml'), encoding='utf-8'))
tf = open(os.path.join(HERE, 'entra', 'entitlements.tf'), encoding='utf-8').read()
tfvars = open(os.path.join(HERE, 'entra', 'kestrel.auto.tfvars'), encoding='utf-8').read()
errors = []
bundles = cat['bundles']
ids = {b['id'] for b in bundles}

# (1) One bundle per role.
people = sysdesc.split('### People', 1)[1].split('###', 1)[0]
table = re.findall(r'^\| ([^|]+?) \| [^|]+ \|$', people, re.M)
table = [r for r in table if r not in ('Role', ':---')]
have = [b['role'] for b in bundles]
for r in table:
    if have.count(r) != 1:
        errors.append(f'role {r!r}: needs exactly one bundle, has {have.count(r)}')
for r in set(have) - set(table):
    errors.append(f'bundle role {r!r}: is not in the system description')

# (2) Raw collection stays with its own mission team.
mission = {'Mission Team 1', 'Mission Team 2'}
for b in bundles:
    raw = b.get('raw_collection')
    if raw is None:
        errors.append(f"{b['id']}: must say whose raw collection it reaches, or none")
    elif raw != 'none' and (raw not in mission or b.get('team') != raw):
        errors.append(f"{b['id']}: reaches {raw}'s raw collection but is not that team's bundle")
    if b.get('per_team') and raw != 'none':
        errors.append(f"{b['id']}: a bundle repeated across teams cannot reach raw collection")

# (3) Approver and provisioner stay apart.
prov = cat.get('provisioner', '')
req = cat.get('request', {})
for b in bundles:
    if prov.lower() in b.get('approver', '').lower() or not b.get('approver'):
        errors.append(f"{b['id']}: its approver must be named and must not be {prov}, which provisions")
flow = req.get('workflow', [])
if not ('Approved' in flow and 'Provisioned' in flow and flow.index('Approved') < flow.index('Provisioned')):
    errors.append('the request workflow must approve before it provisions')
if req.get('approver_is_not_provisioner') is not True:
    errors.append('the request must refuse a provisioner who is the approver of record')
for f in ('Approver', 'Provisioned by', 'Justification'):
    if f not in req.get('fields', []):
        errors.append(f'the request must record {f}')

# (4) Prerequisites and removal.
if set(req.get('prerequisites', [])) != {'Training complete', 'Rules of behavior acknowledged'} or 'training and the rules of behavior acknowledgment' not in amp:
    errors.append('a request needs training and the rules of behavior acknowledgment, as AMP Section 4 says')
if 'remove' not in req.get('on_role_change', '') or 'remove' not in req.get('on_departure', ''):
    errors.append('a role change or departure must remove the old bundle')

# (5) Agent approvals.
acting = {u['id'] for u in uses if u['status'] == 'approved' and u['criteria']['acts'] != 'none'}
held = [a['use_case'] for b in bundles for a in b.get('agent_approvals', [])]
for u in sorted(acting):
    if held.count(u) != 1:
        errors.append(f'{u}: an acting AI use case needs exactly one bundle approving its actions, has {held.count(u)}')
for u in set(held) - acting:
    errors.append(f'{u}: an agent approval must name an approved use case that can act')

# (6) Nothing privileged.
privileged = {g['group'] for g in roles['groups']}
for b in bundles:
    if b['group'] in privileged or not b['group'].startswith('KESTREL-'):
        errors.append(f"{b['id']}: {b['group']} is not a bundle group; privileged groups stay in roles.yaml")

# (7) The VDI access packages.
co = cat.get('cloud_only', {})
pools = {p['pool'] for p in co.get('packages', [])}
block = re.search(r'^vdi_access = \{(.*?)^\}', tfvars, re.M | re.S)
built = set(re.findall(r'^\s+(\w+)\s+= \{', block.group(1), re.M)) if block else set()
if pools != built:
    errors.append(f'the VDI packages {sorted(pools)} do not match the Entra root\'s {sorted(built)}')
for p in co.get('packages', []):
    if not p.get('requestors') or not set(p['requestors']) <= ids:
        errors.append(f"VDI pool {p['pool']}: its requestors must be bundles")
    if prov.lower() in p.get('approver', '').lower():
        errors.append(f"VDI pool {p['pool']}: its approver must not be {prov}")
if f"duration_in_days  = {co.get('duration_days')}" not in tf:
    errors.append('the access package duration must match the Entra root')
if f'review_frequency                = "{co.get("review")}"' not in tf or f'access_review_timeout_behavior  = "{co.get("on_no_decision")}"' not in tf:
    errors.append('the access package review must match the Entra root')
if co.get('review') != 'quarterly' or co.get('on_no_decision') != 'removeAccess':
    errors.append('VDI access is reviewed quarterly and removed without a decision')

# (8) The AMP links this file.
link = 'infra/identity/entitlements.yaml'
s5 = amp.split('## 5.', 1)[1].split('\n## ', 1)[0]
appx = amp.split('## Appendix', 1)[1].split('\n## ', 1)[0]
if link not in s5 or link not in appx:
    errors.append('AMP Section 5 and the Appendix must link entitlements.yaml')

# (9) Permissions management.
pm = cat.get('permissions_management') or {}
if not 0 < pm.get('unused_days', 0) <= 90 or not 0 < pm.get('decision_days', 0) <= 14:
    errors.append('permissions management: unused grants are proposed within 90 days and decided within 14')
if pm.get('on_no_decision') != 'remove' or pm.get('decided_by') != "the bundle's approver" or pm.get('runs') != 'daily':
    errors.append("permissions management: runs daily, the bundle's approver decides, and an undecided proposal is removed")
if set(pm.get('signals') or {}) != {'bundle', 'cloud_role'}:
    errors.append('permissions management: must read both bundle use and cloud role use')
if f"{pm.get('unused_days')} days" not in s5 or f"{pm.get('decision_days')} days" not in s5 or 'right_size.py' not in s5:
    errors.append('AMP Section 5 must state the unused and decision periods and link the analysis')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(bundles)} bundles for {len(table)} roles, {len(held)} agent approvals, {len(pools)} VDI access packages')
