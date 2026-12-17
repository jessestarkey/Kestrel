"""Prove check_ot_authentication.py rejects broken OT authentication entries. ID-2.1.6.

Each case writes an edited copy of ot-authentication.yaml and expects the check to fail.
The unedited file must pass. Run from the repository root:
    python infra/identity/test_check_ot_authentication.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_ot_authentication.py')
ORIG = open(os.path.join(HERE, 'ot-authentication.yaml'), encoding='utf-8').read()
LRE_MON = '      - { kind: monitored, how: "Each checkout and each brokered session is recorded and raised in Splunk with the window\'s change record" }\n'
CASES = {
    'an OT component left out': ('  - component: Aircraft\n', '  - component: Spare aircraft\n'),
    'no reason a component cannot take a CAC': ('    why_not: "The manufacturer\'s controller supports one local maintenance account with a password, and no smart card or certificate sign-in"\n', ''),
    'an unmonitored weak sign-in': (LRE_MON, ''),
    'a password not vaulted': ('      - { kind: vaulted, how: "The password sits in the ground segment safe, checked out for the window and changed at check-in" }\n', ''),
    'an unknown control kind': ('{ kind: physical, how: "Key loading', '{ kind: trusted, how: "Key loading'),
    'a safe CyberArk does not build': ('  safe: KESTREL-GroundSegment', '  safe: KESTREL-FleetMaintenance'),
    'one control kind only': ('      - { kind: physical, how: "Key loading takes two Tier 0 Key Custodians present at the module, under the KMP\'s ceremony" }\n', ''),
}
failures = []


def run(text):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'ot-authentication.yaml')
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
