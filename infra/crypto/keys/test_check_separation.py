"""Prove check_separation.py rejects a key service that joins administration, use, and
audit, or leaves an escape hatch open. DA-3.6.1.

Each case edits one line of a copy of one file the check reads and expects the check to
fail. Run from the repository root: python infra/crypto/keys/test_check_separation.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
FILES = ['crypto/keys/check_separation.py', 'crypto/keys/separation.yaml',
         'policy/azure/definitions/kestrel-keyvault-role-separation.json',
         'policy/azure/definitions/kestrel-keyvault-rbac-authorization.json',
         'policy/azure/initiatives/kestrel-il5-secure-configuration.json',
         'landing-zone/modules/key-vault/main.tf', 'landing-zone/modules/key-vault/variables.tf',
         'identity/privileged.yaml', 'identity/roles.yaml', 'crypto/hsm/security-world.yaml',
         'ansible/roles/adcs_authority/defaults/main.yml']
REG = 'crypto/keys/separation.yaml'
CASES = {
    'an auditor who also administers': (REG, '      holders: [administrator card set]', '      holders: [KESTREL Security Readers]'),
    'a service with no auditor': (REG, "    audit:\n      holders: [KESTREL Security Readers]\n      via: The modules' signed audit log", "    audit:\n      holders: []\n      via: The modules' signed audit log"),
    'administrators who approve themselves': (REG, 'authorized_by: another member of KESTREL Tier 0 Identity Administrators, through PIM', 'authorized_by: KESTREL Tier 0 Identity Administrators'),
    'use with no authorizer': (REG, '      authorized_by: the card set' + chr(39) + 's own quorum, so no one holder can use a key\n', ''),
    'a card-holding ISSO with no independent auditor': (REG, '  - { holder: ISSO 2, holds: [fleet-signing, datalink], reviewed_by: ISSO 3 }\n', ''),
    'an auditor who holds a card': (REG, 'holder: ISSM, holds: [administrator card set], reviewed_by: ISSO 3', 'holder: ISSM, holds: [administrator card set], reviewed_by: ISSO 1'),
    'escrow approvers who also perform': (REG, 'performers: two administrator card holders other than either approver', 'performers: any two administrator card holders'),
    'AD CS role separation off': ('ansible/roles/adcs_authority/defaults/main.yml', 'adcs_authority_role_separation: true', 'adcs_authority_role_separation: false'),
    'a key administrator who can decrypt': ('landing-zone/modules/key-vault/main.tf', '      "Microsoft.KeyVault/vaults/keys/rotate/action",\n', '      "Microsoft.KeyVault/vaults/keys/rotate/action",\n      "Microsoft.KeyVault/vaults/keys/decrypt/action",\n'),
    'a key administrator who can read secrets': ('landing-zone/modules/key-vault/main.tf', '      "Microsoft.KeyVault/vaults/secrets/readMetadata/action",\n', '      "Microsoft.KeyVault/vaults/secrets/getSecret/action",\n'),
    'activation with no approver': ('landing-zone/modules/key-vault/main.tf', '    require_approval                   = true', '    require_approval                   = false'),
    'a workload granted Key Vault Administrator': ('landing-zone/modules/key-vault/variables.tf', '"Key Vault Crypto User", "Key Vault Secrets User"', '"Key Vault Crypto User", "Key Vault Administrator"'),
    'Purge Operator assignable': ('policy/azure/definitions/kestrel-keyvault-role-separation.json', '          "a68e7c17-0ab2-4c09-9a58-125dae29748c",\n', ''),
    'a person allowed Secrets User': ('policy/azure/definitions/kestrel-keyvault-role-separation.json', ',\n          "4633458b-17de-408a-b874-0445c86b69e6"', ''),
    'the separation policy only auditing': ('policy/azure/definitions/kestrel-keyvault-role-separation.json', '"defaultValue": "Deny"', '"defaultValue": "Audit"'),
    'access policies allowed': ('policy/azure/definitions/kestrel-keyvault-rbac-authorization.json', '"defaultValue": "Deny"', '"defaultValue": "Audit"'),
    'the separation policy left out of the baseline': ('policy/azure/initiatives/kestrel-il5-secure-configuration.json', '"policyDefinitionName": "kestrel-keyvault-role-separation"', '"policyDefinitionName": "kestrel-keyvault-purge-protection"'),
    'an auditor group with a write role': ('identity/roles.yaml', 'roles: [entra/Global Reader, entra/Security Reader, entra/Reports Reader, azure/Reader,', 'roles: [entra/Global Reader, entra/Security Reader, entra/Reports Reader, azure/Contributor,'),
}


def mirror(tmp):
    for f in FILES:
        os.makedirs(os.path.dirname(os.path.join(tmp, f)), exist_ok=True)
        shutil.copy(os.path.join(INFRA, f), os.path.join(tmp, f))


failed = []
with tempfile.TemporaryDirectory() as tmp:
    mirror(tmp)
    check = os.path.join(tmp, 'crypto', 'keys', 'check_separation.py')
    r = subprocess.run([sys.executable, check], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'the unedited files fail the check:\n{r.stdout}')
    for name, (rel, old, new) in CASES.items():
        orig = open(os.path.join(INFRA, rel), encoding='utf-8', newline='').read().replace('\r\n', '\n')
        assert orig.count(old) == 1, f'{name}: the case no longer matches {rel}'
        open(os.path.join(tmp, rel), 'w', encoding='utf-8').write(orig.replace(old, new))
        r = subprocess.run([sys.executable, check], capture_output=True, text=True)
        shutil.copy(os.path.join(INFRA, rel), os.path.join(tmp, rel))
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
