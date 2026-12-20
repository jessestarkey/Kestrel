"""Prove check_inventory.py rejects a broken cryptographic inventory.

Each case writes an edited copy of inventory.yaml and expects the check to fail.
Run from the repository root: python infra/crypto/test_check_inventory.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'inventory.yaml'), encoding='utf-8').read()
CASES = {
    'RSA-2048 claimed as CNSA 1.0': ('    certificate: DoD PKI, inherited\n    flags: [mission-critical, widely-depended]\n    status: below-cnsa1\n',
                                     '    certificate: DoD PKI, inherited\n    flags: [mission-critical, widely-depended]\n    status: cnsa1\n'),
    'an unverified entry with no mitigation': ('    status: unverified\n    pqc_path: { route: update, depends_on: the datalink crypto modules\' manufacturer }\n    mitigation: M7\n',
                                               '    status: unverified\n    pqc_path: { route: update, depends_on: the datalink crypto modules\' manufacturer }\n'),
    'a signing key not marked as code signing': ("supporting LMS or ML-DSA-87 }\n    code_signing: true\n", "supporting LMS or ML-DSA-87 }\n"),
    'a root that does not match the PKI profiles': ('    signature: RSA-4096\n', '    signature: RSA-3072\n'),
    'a signing curve that does not match the vault': ('    product: Azure Key Vault Premium, key devtest-signing in Platform Dev/Test\n    module: keyvault-premium\n    owner: Platform\n    key_establishment: none\n    signature: ECDSA P-384\n',
                                                     '    product: Azure Key Vault Premium, key devtest-signing in Platform Dev/Test\n    module: keyvault-premium\n    owner: Platform\n    key_establishment: none\n    signature: ECDSA P-256\n'),
    'a mitigation with no review date': ('    review_by: 2029-03-01\n  - id: M2\n', '  - id: M2\n'),
    'an entry naming a module that is not in the module inventory': ('    module: rhel9-openssl\n', '    module: rhel8-openssl\n'),
    'an entry naming no module': ('    module: rhel9-openssl\n', ''),
    'an owner the tagging framework does not know': ('    owner: Fleet Operations\n    key_establishment: none\n    signature: not yet recorded\n', '    owner: Fleet Ops\n    key_establishment: none\n    signature: not yet recorded\n'),
}
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches inventory.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_inventory.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken inventories passed the check')
print(f'{len(CASES)} broken inventories rejected')
