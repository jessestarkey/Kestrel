"""Check the key separation of duties register. DA-3.6.1, under KMP Section 5.

The rules:
  (1) Every key service names who administers, uses, and audits it, and no holder appears
      in two roles anywhere in the register.
  (2) Administration and use each name who authorizes them, and that authorizer is never
      the holder alone, so no identity both authorizes and performs a key operation.
  (3) The Key Vault administrator role reads no secret and uses no key, needs another Tier
      0 administrator's approval to activate, and workloads hold only user roles.
  (4) Azure Policy denies Key Vault Administrator, Purge Operator, and Data Access
      Administrator to everyone, denies every key or secret user role to people, and
      denies a vault on access policies. Both policies sit in the IL5 baseline initiative.
  (5) Every Security Team member holding an HSM card has an auditor who holds none, and
      escrow recovery's approvers are never its performers.
  (6) The auditors hold only read roles, and the administrator groups are Tier 0.
  (7) AD CS role separation is on, in the register and in the adcs_authority role.

Run from the repository root: python infra/crypto/keys/check_separation.py [register]
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'separation.yaml'), encoding='utf-8'))
policy_dir = os.path.join(INFRA, 'policy', 'azure')
vault_tf = open(os.path.join(INFRA, 'landing-zone', 'modules', 'key-vault', 'main.tf'), encoding='utf-8').read()
vault_vars = open(os.path.join(INFRA, 'landing-zone', 'modules', 'key-vault', 'variables.tf'), encoding='utf-8').read()
priv = yaml.safe_load(open(os.path.join(INFRA, 'identity', 'privileged.yaml'), encoding='utf-8'))
roles = yaml.safe_load(open(os.path.join(INFRA, 'identity', 'roles.yaml'), encoding='utf-8'))
world = yaml.safe_load(open(os.path.join(INFRA, 'crypto', 'hsm', 'security-world.yaml'), encoding='utf-8'))
adcs = yaml.safe_load(open(os.path.join(INFRA, 'ansible', 'roles', 'adcs_authority', 'defaults', 'main.yml'), encoding='utf-8'))
errors = []

# Microsoft's published IDs for the Key Vault data-plane roles.
NEVER = {'Key Vault Administrator': '00482a5a-887f-4fb3-b363-3b7fe8e74483',
         'Key Vault Purge Operator': 'a68e7c17-0ab2-4c09-9a58-125dae29748c',
         'Key Vault Data Access Administrator': '8b54135c-b56d-4d72-a534-26097cfdc8d8'}
WORKLOAD = {'Key Vault Certificates Officer': 'a4417e6f-fecd-4de8-b567-7b0420556985',
            'Key Vault Certificate User': 'db79e9a7-68ee-4b58-9aeb-b90e7c24fcba',
            'Key Vault Crypto Officer': '14b46e9e-c2b7-41b4-b07b-48a6ebf60603',
            'Key Vault Crypto Service Encryption User': 'e147488a-f6f5-4113-8e2d-b22465e65bf6',
            'Key Vault Crypto User': '12338af0-0e69-4776-bea7-57ae8d297424',
            'Key Vault Secrets Officer': 'b86a8fe4-44ce-4948-aee5-eccb2c155cd7',
            'Key Vault Secrets User': '4633458b-17de-408a-b874-0445c86b69e6'}
USE_ACTIONS = ('secrets/getSecret/action', 'keys/encrypt/action', 'keys/decrypt/action', 'keys/sign/action',
               'keys/wrap/action', 'keys/unwrap/action', 'keys/release/action', 'keys/backup/action',
               'secrets/backup/action', 'purge/action', '/*')

# (1) Three roles per service, and no holder in two of them.
seen = {}
for s in reg['services']:
    for role in ('administer', 'use', 'audit'):
        r = s.get(role) or {}
        if not r.get('holders') or not r.get('via'):
            errors.append(f"{s['id']}: names no holder or means for {role}")
            continue
        for h in r['holders']:
            if h in seen and seen[h] != role:
                errors.append(f"{h}: holds both {seen[h]} and {role}")
            seen.setdefault(h, role)

# (2) A named authorizer, other than the holder, for administration and use.
for s in reg['services']:
    for role in ('administer', 'use'):
        r = s.get(role) or {}
        who = r.get('authorized_by', '')
        if not who:
            errors.append(f"{s['id']}: names no one who authorizes {role}")
        elif any(who.strip() == h for h in r.get('holders', [])):
            errors.append(f"{s['id']}: the holders of {role} authorize themselves")
kv = next((s for s in reg['services'] if s['id'] == 'key-vault'), None)
if kv is None:
    errors.append('key-vault: missing from the register')
elif not kv['administer'].get('authorized_by', '').startswith('another member'):
    errors.append('key-vault: activating key administration needs another Tier 0 administrator')

# (3) The vault module's administrator role and workload roles.
block = re.search(r'resource "azurerm_role_definition" "key_admin" \{(.*?)\n\}', vault_tf, re.S)
actions = re.findall(r'"(Microsoft\.KeyVault/[^"]+)"', block.group(1)) if block else []
if not actions:
    errors.append('modules/key-vault: no key administrator role found')
for a in actions:
    if a.endswith(USE_ACTIONS):
        errors.append(f'modules/key-vault: the key administrator role may {a}, which is use, not administration')
policy = re.search(r'resource "azurerm_role_management_policy" "key_admin" \{(.*?)\n\}', vault_tf, re.S)
if not policy or 'require_approval                   = true' not in policy.group(1) or not priv['tiers']['tier0']['require_approval']:
    errors.append('modules/key-vault: activating key administration must need an approver')
granted = set(re.findall(r'"(Key Vault [A-Za-z ]+)"', vault_vars))
for g in sorted(granted - set(WORKLOAD)):
    errors.append(f'modules/key-vault: workloads may hold {g}, which is not a user role')

# (4) The policies that close the escape hatches.
def definition(name):
    path = os.path.join(policy_dir, 'definitions', f'{name}.json')
    return json.load(open(path, encoding='utf-8'))['properties'] if os.path.exists(path) else None
sep = definition('kestrel-keyvault-role-separation')
rbac = definition('kestrel-keyvault-rbac-authorization')
if not sep:
    errors.append('kestrel-keyvault-role-separation: no such policy')
else:
    p = sep['parameters']
    if p['effect']['defaultValue'] != 'Deny':
        errors.append('kestrel-keyvault-role-separation: must deny by default')
    for n, i in NEVER.items():
        if i not in p['neverAssigned']['defaultValue']:
            errors.append(f'kestrel-keyvault-role-separation: lets someone hold {n}')
    for n, i in WORKLOAD.items():
        if i not in p['workloadOnly']['defaultValue']:
            errors.append(f'kestrel-keyvault-role-separation: lets a person hold {n}')
    if '"notEquals": "ServicePrincipal"' not in json.dumps(sep['policyRule']).replace('":"', '": "'):
        errors.append('kestrel-keyvault-role-separation: must limit user roles to service principals')
if not rbac or rbac['parameters']['effect']['defaultValue'] != 'Deny':
    errors.append('kestrel-keyvault-rbac-authorization: must exist and deny by default')
il5 = json.load(open(os.path.join(policy_dir, 'initiatives', 'kestrel-il5-secure-configuration.json'), encoding='utf-8'))
inside = {d['policyDefinitionName'] for d in il5['properties']['policyDefinitions']}
for h in reg['escape_hatches']:
    if h['closed_by'].startswith('kestrel-') and h['closed_by'] not in inside:
        errors.append(f"{h['closed_by']}: closes an escape hatch but is not in the IL5 baseline initiative")
for n in ('kestrel-keyvault-role-separation', 'kestrel-keyvault-rbac-authorization'):
    if n not in inside:
        errors.append(f'{n}: not in the IL5 baseline initiative')

# (5) Card-holding auditors, and escrow recovery.
holders = set(world['administrator_card_set']['holders'])
for s in world['operator_card_sets']:
    holders |= set(s['holders'])
security = {h for h in holders if h == 'ISSM' or h.startswith('ISSO')}
listed = {c['holder']: c for c in reg.get('card_holding_auditors', [])}
for h in sorted(security - set(listed)):
    errors.append(f'{h}: a Security Team member holds an HSM card with no auditor named who holds none')
for h, c in listed.items():
    if c.get('reviewed_by') in holders or not c.get('reviewed_by'):
        errors.append(f'{h}: reviewed by {c.get("reviewed_by")}, who holds a card')
er = reg.get('escrow_recovery', {})
if 'other than' not in er.get('performers', ''):
    errors.append('escrow recovery: its performers must be other than its approvers')

# (6) Auditors read, and administrators are Tier 0.
groups = {g['group']: g for g in roles['groups']}
READ = re.compile(r'Reader|Auditors|splunk/user')
for s in reg['services']:
    for h in s['audit']['holders']:
        g = groups.get(h)
        if not g:
            errors.append(f'{h}: audits {s["id"]} but is not in the identity baseline')
        elif not all(READ.search(r) for r in g['roles']):
            errors.append(f'{h}: audits {s["id"]} but holds a role that is not read-only')
    for h in s['administer']['holders']:
        if h in groups and groups[h]['tier'] != 'tier0':
            errors.append(f'{h}: administers {s["id"]} but is not Tier 0')

# (7) AD CS role separation.
pki = next((s for s in reg['services'] if s['id'] == 'pki'), {})
if not pki.get('role_separation') or not adcs.get('adcs_authority_role_separation'):
    errors.append('pki: AD CS role separation must be on, in the register and in the adcs_authority role')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(reg['services'])} key services keep administration, use, and audit apart, and {len(reg['escape_hatches'])} escape hatches are closed")
