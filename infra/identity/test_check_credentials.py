"""Prove check_credentials.py rejects a register that breaks one of its rules.

Each case edits a copy of credentials.yaml and runs the check on the copy.
Run from the repository root: python infra/identity/test_check_credentials.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_credentials.py')
ORIG = open(os.path.join(HERE, 'credentials.yaml'), encoding='utf-8').read()
CASES = {
    # (1)
    'KESTREL issuing cards': ('issued_by_kestrel: false', 'issued_by_kestrel: true'),
    'an ECA issuer for CACs': ('issuing: [dod-id-ca-72, dod-id-ca-73]', 'issuing: [dod-id-ca-72, widepoint-orc-eca-9]'),
    'an intermediate as an anchor': ('anchors: [dod-root-ca-3, dod-root-ca-6]', 'anchors: [dod-root-ca-3, dod-id-ca-72]'),
    'a strength with no policy OIDs': ('strength: dod-hardware', 'strength: partner-hardware'),
    # (2)
    'a weak directory mapping': ('directory: X509IssuerSerialNumber', 'directory: X509IssuerSubject'),
    'an Entra binding unlike the trust store': ('entra: PrincipalName', 'entra: RFC822Name'),
    'two cards per account': ('cards_per_account: 1', 'cards_per_account: 2'),
    # (3)
    'a program authority in NTAuth': ('ntauth: [dod-id-ca-72, dod-id-ca-73]', 'ntauth: [dod-id-ca-72, kestrel-breakglass-ca]'),
    'a root in NTAuth': ('ntauth: [dod-id-ca-72, dod-id-ca-73]', 'ntauth: [dod-id-ca-72, dod-root-ca-3]'),
    # (4)
    'a slow departure': ('case: departure, unbind_within_hours: 24', 'case: departure, unbind_within_hours: 72'),
    'a slow lost card': ('case: lost or stolen card, unbind_within_hours: 1', 'case: lost or stolen card, unbind_within_hours: 24'),
    'sessions left running': ('revoke_sessions: true', 'revoke_sessions: false'),
    'no rebind on reissue': ('rebind_on_reissue: true', 'rebind_on_reissue: false'),
    # (5)
    'no break-glass for a long outage': ('action: Break-glass under AMP Section 11', 'action: Wait for the conduit'),
    # (6)
    'Entra ID on OCSP': ('relying_party: Entra ID certificate-based authentication, source: crl', 'relying_party: Entra ID certificate-based authentication, source: ocsp'),
    'unknown status ignored': ('name: UseCachedCRLOnlyAndIgnoreRevocationUnknownErrors, data: 0', 'name: UseCachedCRLOnlyAndIgnoreRevocationUnknownErrors, data: 1'),
    'an endpoint the firewall blocks': ('revocation_endpoints: [crl.disa.mil, ocsp.disa.mil]', 'revocation_endpoints: [crl.disa.mil, ocsp.example.com]'),
}

failed = []
def run(text):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'credentials.yaml')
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
print(f'check_credentials.py rejected all {len(CASES)} broken copies')
