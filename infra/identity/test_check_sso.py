"""Prove check_sso.py rejects a register that breaks one of its rules.

Each case edits a copy of sso.yaml and runs the check on the copy.
Run from the repository root: python infra/identity/test_check_sso.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_sso.py')
ORIG = open(os.path.join(HERE, 'sso.yaml'), encoding='utf-8').read()
CASES = {
    # (1)
    'an inventory application left out': ('  imagery-sanitizing: A data lake pipeline with no user interface.\n', ''),
    'an application not in the inventory': ('  pomerium:\n    idp: entra', '  pomerium-2:\n    idp: entra'),
    'an application listed twice': ('  alert-triage: { via: splunk,', '  splunk: { via: splunk,'),
    'reached through an application not federated': ('{ via: splunk,', '{ via: grafana,'),
    # (2)
    'a cloud application on AD FS': ('  gitlab:\n    idp: entra', '  gitlab:\n    idp: adfs'),
    'a data center application on Entra ID': ('  panorama:\n    idp: adfs', '  panorama:\n    idp: entra'),
    # (3)
    'SAML with no reason': ("    saml_only: Splunk Enterprise's web sign-in federates through SAML, and has no OIDC option\n", ''),
    'a wildcard redirect URI': ('https://gitlab.kestrel.mil/users/auth/openid_connect/callback', 'https://*.kestrel.mil/callback'),
    'a plain http endpoint': ('acs: https://panorama.kestrel.mil/SAML20/SP/ACS', 'acs: http://panorama.kestrel.mil/SAML20/SP/ACS'),
    'a localhost redirect URI': ('https://artifactory.kestrel.mil/access/api/v1/oauth2/callback', 'https://localhost:8443/callback'),
    'a public client': ('    client: spa\n', '    client: public\n'),
    'an AD FS client with no client ID': ('    client_id: 9b1c4e2a-5d7f-4a3b-8c6e-0f2d1a7b3c41\n', ''),
    # (4)
    'the implicit grant allowed': ('    implicit_grant: false\n', '    implicit_grant: true\n'),
    'plain PKCE': ('pkce: S256', 'pkce: plain'),
    'nonce not validated': ('validate: [signature, issuer, audience, nonce, expiry]', 'validate: [signature, issuer, audience, expiry]'),
    'SHA-1 SAML signatures': ('signature_algorithm: http://www.w3.org/2001/04/xmldsig-more#rsa-sha256', 'signature_algorithm: http://www.w3.org/2000/09/xmldsig#rsa-sha1'),
    'only the assertion signed': ('signed: MessageAndAssertion', 'signed: AssertionOnly'),
    'IdP-initiated sign-on allowed': ('    idp_initiated: false\n', '    idp_initiated: true\n'),
    'InResponseTo not checked': ('recipient, in_response_to, validity_window', 'recipient, validity_window'),
    'a ten-minute clock skew': ('    idp_initiated: false\n    max_clock_skew_seconds: 300', '    idp_initiated: false\n    max_clock_skew_seconds: 600'),
    'a shared-secret token signature': ('signing_algorithms: [RS256]', 'signing_algorithms: [HS256]'),
    # (5)
    'admin consoles sharing the session': ('admin: { shared_session: false, fresh_authentication: true }', 'admin: { shared_session: true, fresh_authentication: true }'),
    'admin consoles with no fresh sign-in': ('admin: { shared_session: false, fresh_authentication: true }', 'admin: { shared_session: false }'),
    'an admin console in the user session': ('    session: admin\n    identifier: https://panorama', '    session: user\n    identifier: https://panorama'),
    'a user bundle on an admin console': ('    privileged_groups: [KESTREL Platform Network Administrators, KESTREL Security Readers]\n', '    bundles: [developer]\n'),
    # (6)
    'a bundle not in the catalog': ('bundles: [security-analyst, cssp-analyst]', 'bundles: [security-analyst, auditor]'),
    'a per-team bundle on AD FS': ('bundles: [security-analyst, cssp-analyst]', 'bundles: [security-analyst, developer]'),
    'a privileged group not in the baseline': ('[KESTREL Platform Network Administrators, KESTREL Security Readers]', '[KESTREL Network Admins, KESTREL Security Readers]'),
    'a partner bundle federated': ('bundles: [security-analyst, developer]', 'bundles: [security-analyst, partner-user]'),
    # (7)
    'no consuming library': ("    library: Keyfactor Command's OAuth identity provider\n", ''),
}

failed = []
def run(text):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'sso.yaml')
        with open(p, 'w', encoding='utf-8') as f:
            f.write(text)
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
print(f'check_sso.py rejected all {len(CASES)} broken copies')
