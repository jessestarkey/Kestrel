"""Prove check_authentication.py rejects a broken authentication policy.

Each case writes an edited copy of authentication.yaml and expects the check to fail.
Run from the repository root: python infra/identity/test_check_authentication.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'authentication.yaml'), encoding='utf-8').read()
CASES = {
    'a strength allowing passwords': ('    combinations: [x509CertificateMultiFactor]\n    # id-eca', '    combinations: [x509CertificateMultiFactor, password]\n    # id-eca'),
    'the deprecated PIV-Auth OID': ('policy_oids: [2.16.840.1.101.2.1.11.42,', 'policy_oids: [2.16.840.1.101.2.1.11.10, 2.16.840.1.101.2.1.11.42,'),
    'a population with an undefined strength': ('    strength: eca-hardware\n', '    strength: eca-software\n'),
    'a group with no ID': ('    group: partner_users\n', '    group: coalition_users\n'),
    'a second population with no group': ('    strength: eca-hardware\n    group: vendor_users\n', '    strength: eca-hardware\n'),
    'a tier below AAL3': ('  - sensitivity: Mission data, releases, and Tier 1\n    aal: AAL3', '  - sensitivity: Mission data, releases, and Tier 1\n    aal: AAL2'),
    'five invalid attempts': ('  - population: Server, workstation, and domain logons\n    limit: 3', '  - population: Server, workstation, and domain logons\n    limit: 5'),
    'short residual passwords': ('min_password_length: 15', 'min_password_length: 8'),
    'a banner set by nothing': ('    enforced_by: nios_banner role', '    enforced_by: by hand'),
}
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches authentication.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_authentication.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken policies passed the check')
print(f'{len(CASES)} broken policies rejected')
