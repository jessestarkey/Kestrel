"""Check KESTREL's break-glass accounts. ID-4.6.1 to ID-4.6.5.

The rules:
  (1) The cloud set has exactly two accounts on the onmicrosoft.us domain, one with a
      FIDO2 key and one with a certificate from the break-glass issuing authority.
  (2) Every Phase 1 set names two custodians and two alternates, four different people.
      The first custodian is a named Tier 0 administrator and the second an appointed
      ISSO, as AMP Section 11 says, and the same holds for their alternates.
  (3) Every console-password account is limited to named consoles, each a domain
      controller or privileged access workstation in the inventory, and the CCSD
      records tailoring action 6 as approved.
  (4) Every account names a detection that exists and searches for that account.
  (5) The Ansible role builds the same directory accounts, consoles, and session limit.
  (6) Every Conditional Access policy excludes the cloud-only break-glass group, and the
      logging root's direct alert reads this register.
  (7) AMP Section 11 and the runbook link the register, and the quarterly test is a
      recurring cycle.

Run from the repository root: python infra/identity/check_break_glass.py [register]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
def read(*p): return open(os.path.join(ROOT, *p), encoding='utf-8').read()

reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'break-glass.yaml'), encoding='utf-8'))
roles = yaml.safe_load(read('infra', 'identity', 'roles.yaml'))
appts = yaml.safe_load(read('tools', 'appointments', 'register.yaml'))
pki = yaml.safe_load(read('infra', 'crypto', 'pki', 'certificate-profiles.yaml'))
hosts = yaml.safe_load(read('infra', 'ansible', 'inventories', 'datacenter', 'hosts.yml'))
role = yaml.safe_load(read('infra', 'ansible', 'roles', 'break_glass', 'defaults', 'main.yml'))
errors = []

sets = {s['id']: s for s in reg['sets']}
accounts = [a for s in reg['sets'] for a in s['accounts']]

# (1)
cloud = sets.get('cloud', {}).get('accounts', [])
if len(cloud) != 2 or sorted(a['authenticator'] for a in cloud) != ['certificate', 'fido2']:
    errors.append('the cloud set must have exactly two accounts, one FIDO2 and one certificate')
cas = {a['id'] for a in pki['authorities']}
for a in cloud:
    if not a.get('upn', '').endswith('.onmicrosoft.us'):
        errors.append(f"{a['id']}: a cloud account must sign in on the tenant's onmicrosoft.us domain")
    if a['authenticator'] == 'certificate' and (a.get('issuer') not in cas or 'breakglass' not in a.get('issuer', '')):
        errors.append(f"{a['id']}: its certificate must come from the break-glass issuing authority")

# (2)
tier0 = set(roles['tier0_administrators'])
issos = {x['holder'] for x in appts['letters'] if x['role'] == 'ISSO'}
for s in reg['sets']:
    if s['phase'] != 1:
        continue
    people = [s['custodians']['first'], s['custodians']['second'], s['alternates']['first'], s['alternates']['second']]
    if len(set(people)) != 4:
        errors.append(f"{s['id']}: the two custodians and two alternates must be four different people")
    if s['custodians']['first'] not in tier0 or s['alternates']['first'] not in tier0:
        errors.append(f"{s['id']}: the first custodian and alternate must be named Tier 0 administrators")
    if s['custodians']['second'] not in issos or s['alternates']['second'] not in issos:
        errors.append(f"{s['id']}: the second custodian and alternate must be appointed ISSOs")
    if not s.get('sealed_at'):
        errors.append(f"{s['id']}: must say where its credentials are sealed")

# (3)
names = set()
for group in ('domain_controllers', 'privileged_access_workstations'):
    names |= {h.split('.')[0].upper() for h in hosts[group]['hosts']}
for a in accounts:
    if a['authenticator'] == 'console-password':
        if not a.get('consoles'):
            errors.append(f"{a['id']}: a console-password account must be limited to named consoles")
        for c in a.get('consoles', []):
            if c not in names:
                errors.append(f"{a['id']}: console {c} is not a domain controller or privileged access workstation")
row = next((l for l in read('docs', '02-ccsd.md').splitlines() if l.startswith(f"| {reg['tailoring_action']} | IA-2(1) |")), '')
if not re.search(r'\| Approved( on [0-9-]+)?[^|]*\|$', row.rstrip()):
    errors.append(f"tailoring action {reg['tailoring_action']} is not recorded as approved in the CCSD")

# (4)
detections = {}
for path in glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'detections', '*.yaml')):
    for d in yaml.safe_load(open(path, encoding='utf-8'))['detections']:
        detections[d['name']] = d['search']
for a in accounts:
    search = detections.get(a.get('detection'))
    if search is None:
        errors.append(f"{a['id']}: names detection {a.get('detection')!r}, which does not exist")
    elif a.get('upn', a.get('sam', '')) not in search and not (a['id'] == 'bg-dsrm' and 'Administrator' in search):
        errors.append(f"{a['id']}: its detection does not search for the account")

# (5)
directory = next((a for a in accounts if a['id'] == 'bg-directory'), {})
paw = next((a for a in accounts if a['id'] == 'bg-paw-local'), {})
if role['break_glass_directory_account']['sam'] != directory.get('sam') or role['break_glass_directory_account']['consoles'] != directory.get('consoles'):
    errors.append('the Ansible role must build the directory account with the same name and consoles')
if role['break_glass_paw_account']['name'] != paw.get('sam'):
    errors.append('the Ansible role must build the workstation account with the same name')
if role['break_glass_session_hours'] != reg['session_hours']:
    errors.append('the Ansible role must end sessions after the register\'s limit')

# (6)
for tf in ('authentication.tf', 'privileged.tf'):
    text = read('infra', 'identity', 'entra', tf)
    for block in text.split('resource "azuread_conditional_access_policy"')[1:]:
        name = block.split('"')[1]
        if 'local.break_glass_id' not in block.split('\nresource ')[0]:
            errors.append(f'{tf}: policy {name} does not exclude the break-glass group')
if 'azuread_group.break_glass.object_id' not in read('infra', 'identity', 'entra', 'authentication.tf'):
    errors.append('the policies must exclude the cloud-only break-glass group, not a synchronized one')
if 'identity/break-glass.yaml' not in read('infra', 'landing-zone', 'logging', 'main.tf'):
    errors.append("the logging root's direct alert must read the break-glass register")

# (7)
amp = read('tools', 'github', 'wiki', 'Account-Management-Plan.md').split('## 11. Emergency Access', 1)[1].split('\n## ', 1)[0]
if 'infra/identity/break-glass.yaml' not in amp:
    errors.append('AMP Section 11 must link the break-glass register')
if 'infra/identity/break-glass.yaml' not in read('tools', 'github', 'wiki', 'Break-Glass-Account-Retrieval.md'):
    errors.append('the runbook must link the break-glass register')
if "'ID-4.6.5'" not in read('tools', 'github', 'recurring.py'):
    errors.append('the quarterly break-glass test must be a recurring cycle')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
live = [s['id'] for s in reg['sets'] if s['phase'] == 1]
print(f"Break-glass: {len(accounts)} accounts in {len(live)} Phase 1 sets, each split between four named people, "
      f"limited to named consoles or two distinct cloud methods, and alerting on every use")
