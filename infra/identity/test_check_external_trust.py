"""Prove check_external_trust.py rejects a register that breaks one of its rules.

Each case edits a copy of external-trust.yaml and runs the check on the copy.
Run from the repository root: python infra/identity/test_check_external_trust.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_external_trust.py')
ORIG = open(os.path.join(HERE, 'external-trust.yaml'), encoding='utf-8').read()
CASES = {
    # (1)
    'an ECA authority open to every user': ('subject: ECA Root CA 5, ski: NOTIONAL-ECA-ROOT-5, sha256: NOTIONAL, crl: http://crl.disa.mil/crl/ECAROOTCA5.crl, expires: 2041-12-30, scope: vendor_users', 'subject: ECA Root CA 5, ski: NOTIONAL-ECA-ROOT-5, sha256: NOTIONAL, crl: http://crl.disa.mil/crl/ECAROOTCA5.crl, expires: 2041-12-30, scope: all'),
    'an authority with no CRL': ('crl: http://crl.disa.mil/crl/DODIDCA_74.crl', 'crl: none'),
    'an expired authority': ('expires: 2034-01-15', 'expires: 2027-03-02'),
    'an authority with no key identifier': ('ski: NOTIONAL-DOD-ROOT-6, ', ''),
    'a partner authority before Phase 3': ('partners: { phase: 3, scope: partner_users, anchors: [] }', 'partners: { phase: 3, scope: partner_users, anchors: [nation-b-root] }'),
    'a root the program PKI trusts left out': ('  dod-root-ca-6: { pki: DoD PKI, role: root, subject: DoD Root CA 6,', '  dod-root-ca-6: { pki: DoD PKI, role: root, subject: DoD Root CA Six,'),
    # (2)
    'revocation not required': ('require_crl: true', 'require_crl: false'),
    'an online authority exempt from revocation': ('exempt: [kestrel-breakglass-ca]', 'exempt: [dod-id-ca-74]'),
    'a break-glass CRL the PKI does not publish': ('crl: http://pki.kestrel.mil/crl/kestrel-breakglass-ca.crl', 'crl: http://pki.kestrel.mil/crl/breakglass.crl'),
    # (3)
    'the break-glass authority open to everyone': ('expires: 2031-10-01, scope: break_glass', 'expires: 2031-10-01, scope: all'),
    # (4)
    'a vendor sign-in group the policy does not use': ('    sign_in_group: vendor_users\n', '    sign_in_group: partner_users\n'),
    'a quarterly review': ('    review: { frequency: monthly, reviewer: sponsor, on_no_decision: removeAccess }\n  partners:', '    review: { frequency: quarterly, reviewer: sponsor, on_no_decision: removeAccess }\n  partners:'),
    'access kept when no one re-attests': ('on_no_decision: removeAccess }\n  partners:', 'on_no_decision: keepAccess }\n  partners:'),
    # (5)
    'a vendor account longer than a case': ('max_days: 30', 'max_days: 90'),
    'a vendor bound by name': ('    binding: SubjectKeyIdentifier\n', '    binding: PrincipalName\n'),
    'a sponsor who does not approve the vendor pool': ("    sponsor: Fleet Operations' operations lead\n", '    sponsor: Platform Team lead\n'),
    'an OU the directory does not build': ('ou: "OU=Support,OU=External"', 'ou: "OU=Vendors,OU=External"'),
}

failed = []
def run(text):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'external-trust.yaml')
        open(p, 'w', encoding='utf-8').write(text)
        return subprocess.run([sys.executable, CHECK, p], capture_output=True, text=True, encoding='utf-8')

if run(ORIG).returncode != 0:
    failed.append('the unchanged register')
for name, (old, new) in CASES.items():
    if old not in ORIG:
        failed.append(f'{name}: the text to change is not in the register')
        continue
    r = run(ORIG.replace(old, new, 1))
    if r.returncode == 0:
        failed.append(f'{name}: the check accepted it')
    else:
        print(f'rejected {name}: {r.stdout.strip().splitlines()[0]}')

if failed:
    print('\n'.join(failed))
    sys.exit(1)
print(f'check_external_trust.py rejected all {len(CASES)} broken copies')
