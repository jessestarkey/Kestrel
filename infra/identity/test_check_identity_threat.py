"""Prove check_identity_threat.py rejects a baseline or risk policy that breaks one of its rules.

Each case edits a copy of tenant-baseline.yaml or authentication.yaml and runs the check on it.
Run from the repository root: python infra/identity/test_check_identity_threat.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_identity_threat.py')
BASE = open(os.path.join(HERE, 'tenant-baseline.yaml'), encoding='utf-8').read()
AUTH = open(os.path.join(HERE, 'authentication.yaml'), encoding='utf-8').read()

# Every policy is now met, a deviation, or not applicable, so the gap cases turn
# MS.AAD.8.3v1's deviation back into a gap on an outcome not yet Done.
DEV83 = next(l for l in BASE.splitlines() if 'id: MS.AAD.8.3v1,' in l)
GAP83 = "  - { id: MS.AAD.8.3v1, level: SHOULD, status: gap, outcome: ID-4.5, note: A gap held open for the test. }"
BASE_CASES = {
    # (1)
    'a policy left out': ('  - { id: MS.AAD.1.1v1, level: SHALL, status: met, by: infra/identity/entra/authentication.tf, setting: block_legacy }\n', ''),
    'a policy listed twice': ('  - { id: MS.AAD.2.1v1,', '  - { id: MS.AAD.1.1v1,'),
    'a policy the baseline does not have': ('id: MS.AAD.9.1v1,', 'id: MS.AAD.9.2v1,'),
    # (2)
    'a met policy citing a missing file': ('by: infra/identity/entra/authentication.tf, setting: block_legacy', 'by: infra/identity/entra/legacy.tf, setting: block_legacy'),
    'a met policy citing a missing setting': ('setting: block_legacy', 'setting: block_basic_auth'),
    'a policy marked not applicable with no reason': (', reason: CISA states the policy does not apply to GCC High or DoD tenants.', ''),
    'a gap naming an unknown outcome': (DEV83, GAP83.replace('outcome: ID-4.5,', 'outcome: ID-9.9,')),
    'a deviation with no board decision': ('ccb: CCB-2027-082, ', ''),
    'a deviation citing a missing setting': ('by: infra/identity/entra/device-compliance.tf, setting: compliance_policy', 'by: infra/identity/entra/device-compliance.tf, setting: compliant_only'),
    'a gap waiting on a done outcome': (DEV83, GAP83.replace('outcome: ID-4.5,', 'outcome: ID-1.2,')),
    'a gap with no note': (DEV83, GAP83.replace(', note: A gap held open for the test.', '')),
    'an unknown status': ('id: MS.AAD.1.1v1, level: SHALL, status: met,', 'id: MS.AAD.1.1v1, level: SHALL, status: planned,'),
    # (3)
    'SMS left enabled': ('disabled_methods: [Sms, Voice, Email, MicrosoftAuthenticator]', 'disabled_methods: [Voice, Email, MicrosoftAuthenticator]'),
    'Authenticator enabled while 3.3 is waived': ('disabled_methods: [Sms, Voice, Email, MicrosoftAuthenticator]', 'disabled_methods: [Sms, Voice, Email]'),
    # (5)
    'a cited detection that does not exist': ('setting: Entra ID Protection rated a user high risk', 'setting: Entra ID Protection rated a user risky'),
    # (8)
    'user consent allowed': ('  user_consent_policies: []', '  user_consent_policies: [managePermissionGrantsForSelf.microsoft-user-default-low]'),
    'a reviewer group the root does not build': ('  reviewers: KESTREL Tier 0 Identity Administrators', '  reviewers: KESTREL Developers'),
    'consent requests that never expire': ('  request_days: 14', '  request_days: 0'),
    'application passwords allowed': ('    block_password_addition: true', '    block_password_addition: false'),
    'year-long application passwords': ('    password_max_days: 180', '    password_max_days: 365'),
}
AUTH_CASES = {
    # (4)
    'high-risk users only reauthenticated': ('  block_user_risk: [high]\n', '  block_user_risk: []\n'),
    'medium-risk sign-ins let through': ('  reauthenticate_sign_in_risk: [medium]\n', '  reauthenticate_sign_in_risk: []\n'),
    'device code sign-in allowed': ('  block_device_code: true\n', '  block_device_code: false\n'),
}


def run(base, auth):
    with tempfile.TemporaryDirectory() as d:
        b, a = os.path.join(d, 'b.yaml'), os.path.join(d, 'a.yaml')
        open(b, 'w', encoding='utf-8').write(base)
        open(a, 'w', encoding='utf-8').write(auth)
        return subprocess.run([sys.executable, CHECK, b, a], capture_output=True, text=True)


failed = []
if run(BASE, AUTH).returncode != 0:
    failed.append('the unchanged files')
for cases, which in ((BASE_CASES, 'base'), (AUTH_CASES, 'auth')):
    for name, (old, new) in cases.items():
        src = BASE if which == 'base' else AUTH
        if src.count(old) < 1:
            failed.append(f'{name}: the text to change is not in the file')
            continue
        edited = src.replace(old, new, 1)
        r = run(edited, AUTH) if which == 'base' else run(BASE, edited)
        if r.returncode == 0:
            failed.append(f'{name}: the check accepted it')
        else:
            print(f'rejected {name}: {r.stdout.strip().splitlines()[0]}')

if failed:
    print('\n'.join(failed))
    sys.exit(1)
print(f'check_identity_threat.py rejected all {len(BASE_CASES) + len(AUTH_CASES)} broken copies')
