"""Prove check_npe_governance.py rejects broken non-person entity governance.

Each case writes an edited copy of npe-governance.yaml and expects the check to fail.
The unedited file must pass. Run from the repository root:
    python infra/identity/test_check_npe_governance.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_npe_governance.py')
ORIG = open(os.path.join(HERE, 'npe-governance.yaml'), encoding='utf-8').read()
CASES = {
    'a window longer than 90 days': ('  unused_after_days: 90', '  unused_after_days: 180'),
    'no usage source for directory grants': ('    directory: Domain controller security events 4624 and 4769 for the account, in the wineventlog index\n', ''),
    'an infrequent grant the entity does not hold': ('grant: "azure:dmz/Contributor"', 'grant: "azure:ml-prod/Owner"'),
    'an infrequent grant with no reason': (', reason: "Read at start-up only" }', ' }'),
    'a service account with no entitlements': ('    svc-panos-ldap:\n      - { right: read-administrators, granted_by: "Authenticated Users\' default read of user and group objects", needed_for: "Looks up administrators at sign-in" }\n', ''),
    'an entitlement with no need': (', needed_for: "Sets the Grid\'s DNS settings" }', ' }'),
    'a privileged group with no reason': ('granted_by: "An Infoblox admin group holding DNS permissions only"', 'granted_by: "Membership of DnsAdmins"'),
    'a recertification cadence over 184 days': ('  cadence_days: 182', '  cadence_days: 365'),
    'a team with no attester': ('    Data Team: Hannah Okafor\n', ''),
    'an eliminated credential whose setting is gone': ('setting: "local_authentication_enabled = false"', 'setting: "local_authentication_enabled = true"'),
    'a denied credential with a policy not in the initiative': ('policy: kestrel-servicebus-local-auth-disabled', 'policy: kestrel-servicebus-keys-off'),
    'a vaulted credential not in the register': ('secret: confluence-db-password', 'secret: confluence-db-secret'),
    'an unknown status': ('Container registry admin user, status: denied', 'Container registry admin user, status: tolerated'),
}
failures = []


def run(text):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'npe-governance.yaml')
        open(path, 'w', encoding='utf-8').write(text)
        return subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True).returncode


if run(ORIG) != 0:
    failures.append('the real register fails the check')
for name, (old, new) in CASES.items():
    if old not in ORIG:
        failures.append(f'{name}: the text to edit is not in the register')
    elif run(ORIG.replace(old, new, 1)) == 0:
        failures.append(f'{name}: not rejected')
    else:
        print(f'rejected: {name}')
if failures:
    sys.exit('\n'.join(failures))
print(f'{len(CASES)} broken registers rejected')
