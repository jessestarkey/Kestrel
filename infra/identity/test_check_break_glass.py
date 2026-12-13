"""Prove check_break_glass.py rejects a register that breaks one of its rules.

Each case edits a copy of break-glass.yaml and runs the check on the copy.
Run from the repository root: python infra/identity/test_check_break_glass.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_break_glass.py')
ORIG = open(os.path.join(HERE, 'break-glass.yaml'), encoding='utf-8').read()
CASES = {
    # (1)
    'both cloud accounts on FIDO2': ('        authenticator: certificate\n', '        authenticator: fido2\n'),
    'a cloud account on the custom domain': ('upn: bg-fido2@kestrel.onmicrosoft.us', 'upn: bg-fido2@kestrel.mil'),
    'a certificate from an online authority': ('issuer: kestrel-breakglass-ca', 'issuer: kestrel-issuing-ca-1'),
    # (2)
    'one person holding both halves': ('custodians: { first: Owen Pritchard, second: Priya Raman }', 'custodians: { first: Owen Pritchard, second: Owen Pritchard }'),
    'an alternate who is also a custodian': ('alternates: { first: Lena Marsh, second: Tomás Herrera }', 'alternates: { first: Lena Marsh, second: Priya Raman }'),
    'a first custodian outside Tier 0': ('custodians: { first: Owen Pritchard, second: Tomás Herrera }', 'custodians: { first: Ingrid Solberg, second: Tomás Herrera }'),
    'a second custodian who is not an ISSO': ('custodians: { first: Owen Pritchard, second: Priya Raman }', 'custodians: { first: Owen Pritchard, second: Dana Whitfield }'),
    # (3)
    'a password account with no consoles': ('        consoles: [DC-ADDS-01, DC-ADDS-02, ALT-ADDS-01]\n', ''),
    'a console that is not a DC or PAW': ('consoles: [KPAW-DC-01, KPAW-DC-02, KPAW-ALT-01]', 'consoles: [KPAW-DC-01, DC-APP-01, KPAW-ALT-01]'),
    'an unapproved tailoring action': ('tailoring_action: 6', 'tailoring_action: 7'),
    # (4)
    'a detection that does not exist': ('detection: Directory break-glass logon', 'detection: Directory emergency logon'),
    'a detection that misses the account': ('detection: Privileged access workstation local administrator logon', 'detection: Directory break-glass logon'),
    # (5)
    'a renamed directory account': ('sam: kbg-directory', 'sam: kbg-dir'),
    'a longer session limit': ('session_hours: 4', 'session_hours: 8'),
}

failed = []
def run(text):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'break-glass.yaml')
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
print(f'check_break_glass.py rejected all {len(CASES)} broken copies')
