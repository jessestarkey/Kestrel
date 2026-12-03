"""Check KESTREL's privileged access policy against the AMP. ID-4.3 and ID-4.4.

The rules:
  (1) Nothing is standing. Tier 0 activates for at most an hour with approval, Tier 1
      for at most four hours, eligibility lasts at most 90 days, and an active
      assignment at most 15. AMP Section 10 states the same windows.
  (2) Every activation needs a justification and a fresh certificate sign-in.
  (3) Every Entra group the policy names exists in the Entra root, and a Tier 0 group
      names its approvers. Owner and User Access Administrator are Tier 0.
  (4) Every class of built-in account the plan names has a CyberArk safe, the HSM,
      PKI, and backup safes need dual control, and no dual control safe's approvers are
      its own users.
  (5) Every Master Policy rule the vault relies on is on.

Run from the repository root: python infra/identity/check_privileged.py [policy]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
pol = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'privileged.yaml'), encoding='utf-8'))
amp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
tfvars = open(os.path.join(HERE, 'entra', 'kestrel.auto.tfvars'), encoding='utf-8').read()
errors = []


def hours(d):
    m = re.fullmatch(r'PT(\d+)H', d)
    return int(m.group(1)) if m else 999


def days(d):
    m = re.fullmatch(r'P(\d+)D', d)
    return int(m.group(1)) if m else 999


# (1) Windows.
t0, t1 = pol['tiers']['tier0'], pol['tiers']['tier1']
if hours(t0['max_activation']) > 1 or not t0['require_approval']:
    errors.append('Tier 0 must activate for at most one hour, with approval')
if hours(t1['max_activation']) > 4:
    errors.append('Tier 1 must activate for at most four hours')
for name, t in pol['tiers'].items():
    if days(t['eligible_expire_after']) > 90:
        errors.append(f'{name}: eligibility must lapse within the privileged access review\'s 90 days')
    if days(t['active_expire_after']) > 15:
        errors.append(f'{name}: an active assignment must lapse within 15 days')
sec10 = amp[amp.find('## 10. Privileged Access Management'):amp.find('## 11.')]
if 'for up to one hour' not in sec10 or 'for up to four hours' not in sec10:
    errors.append('AMP Section 10 no longer states the one-hour and four-hour windows')

# (2) Activation.
if not (pol['activation']['require_justification'] and pol['activation']['require_multifactor_authentication']):
    errors.append('every activation needs a justification and a fresh certificate sign-in')

# (3) Groups and roles.
admin = set(re.findall(r'^\s+"([^"]+)"\s*=', tfvars.split('units =')[0], re.M))
for g in pol['entra_groups']:
    if g['group'] not in admin:
        errors.append(f"{g['group']}: is not a group the Entra root builds")
    if pol['tiers'][g['tier']]['require_approval'] and g.get('approvers') not in admin:
        errors.append(f"{g['group']}: a Tier 0 group must name approvers the Entra root builds")
for r in pol['azure_roles']:
    if r['role'] in ('Owner', 'User Access Administrator') and r['tier'] != 'tier0':
        errors.append(f"{r['role']}: can grant access, so it must be Tier 0")

# (4) Safes.
safes = pol['cyberark']['safes']
classes = {'HSM': 'HSM', 'Network': 'appliance', 'Hypervisors': 'KVM', 'OOB': 'management controller',
           'Databases': 'Database', 'GroundSegment': 'Ground control station'}
for key, word in classes.items():
    if not any(s['name'] == f'KESTREL-{key}' and word.lower() in s['holds'].lower() for s in safes):
        errors.append(f'no safe holds the {word} accounts the plan names')
dual = {s['name'] for s in safes if s['dual_control']}
if not {'KESTREL-HSM', 'KESTREL-PKI', 'KESTREL-Backup'} <= dual:
    errors.append('the HSM, PKI, and backup safes must need a second person')
for s in safes:
    if s['dual_control'] and s['approvers'] == s['users']:
        errors.append(f"{s['name']}: its approvers may not be its own users")

# (5) Master Policy.
off = [k for k, v in pol['cyberark']['master_policy'].items() if v is not True]
if off:
    errors.append(f'Master Policy rules must all be on: {off}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(pol['entra_groups'])} PIM groups and {len(pol['azure_roles'])} Azure roles with no standing access, "
      f"{len(safes)} CyberArk safes, {len(dual)} under dual control")
