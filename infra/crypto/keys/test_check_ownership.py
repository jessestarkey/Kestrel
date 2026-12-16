"""Prove check_ownership.py rejects a key ownership mapping that breaks one of its rules.

Each case edits a copy of ownership.yaml and runs the check on the copy.
Run from the repository root: python infra/crypto/keys/test_check_ownership.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'ownership.yaml'), encoding='utf-8').read()
CASES = {
    'a CCSD row with no tier': ('  16: { name: Fleet and ground equipment maintenance records, tier: customer-managed }\n', ''),
    'command link keys in the cloud': ('  13: { name: Command link and root signing key material, tier: hsm-only }', '  13: { name: Command link and root signing key material, tier: customer-managed }'),
    'mission data on platform keys': ('  1: { name: Raw sensor collection, tier: customer-managed }', '  1: { name: Raw sensor collection, tier: platform-managed }'),
    'platform keys opened to ML Dev/Test': ('    allowed_spokes: []', '    allowed_spokes: [ml-devtest]'),
    'a tier with no separation of duties': ('    separation: key-vault\n', ''),
    'a rotation the key register does not use': ('    rotation_days: 365\n    notify_days: 30\n', '    rotation_days: 730\n    notify_days: 30\n'),
    'a backup rotation the backup keys do not use': ('    keys: One key pair per Veeam backup job in KeyControl, rooted in the nShield security world\n    availability: The KeyControl node at each site, either of which decrypts every copy\n    rotation_days: 365',
                                                    '    keys: One key pair per Veeam backup job in KeyControl, rooted in the nShield security world\n    availability: The KeyControl node at each site, either of which decrypts every copy\n    rotation_days: 180'),
    'a denied type with no definition in the initiative': ('  Microsoft.Sql/servers: kestrel-sql-cmk', '  Microsoft.Sql/servers: kestrel-sql-tde'),
    'a definition that evaluates another type': ('  Microsoft.Search/searchServices: kestrel-search-cmk', '  Microsoft.Search/searchServices: kestrel-storage-cmk'),
    'a reported type counted as denied': ('  Microsoft.ContainerInstance/containerGroups: kestrel-aci-cmk\n', '  Microsoft.ContainerInstance/containerGroups: kestrel-aci-cmk\n  Microsoft.MachineLearningServices/workspaces: kestrel-ml-cmk\n'),
    'a register exemption with no recorded limit': ('  api-management:\n    service: API Management\n', '  apim:\n    service: API Management\n'),
    'a limit with no decision': ('    decision: No key needed\n  spoke-vaults:', '  spoke-vaults:'),
    'a mapping the KMP table disagrees with': ('  17: { name: Backup and archive copies, tier: backup-escrowed }', '  17: { name: Backup and archive copies, tier: customer-managed }'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'ownership.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches ownership.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ownership.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken mappings passed the check')
print(f'{len(CASES)} broken mappings rejected')
