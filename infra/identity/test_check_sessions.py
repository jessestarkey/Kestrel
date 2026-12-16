"""Prove check_sessions.py rejects a register that breaks one of its rules.

Each case edits a copy of sessions.yaml and runs the check on the copy.
Run from the repository root: python infra/identity/test_check_sessions.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_sessions.py')
ORIG = open(os.path.join(HERE, 'sessions.yaml'), encoding='utf-8').read()
CASES = {
    # (1)
    'a longer user session': ('single sign-on\n    max_hours: 8', 'single sign-on\n    max_hours: 12'),
    'a longer VDI idle timeout': ('session: VDI sessions\n    max_hours: 8\n    idle_minutes: 15', 'session: VDI sessions\n    max_hours: 8\n    idle_minutes: 30'),
    'a Tier 0 window unlike PIM': ('session: Tier 0 activation\n    max_hours: 1', 'session: Tier 0 activation\n    max_hours: 2'),
    # (2)
    'a sign-in frequency unlike the session': ('sign_in_frequency_hours: 8', 'sign_in_frequency_hours: 12'),
    'a persistent browser': ('persistent_browser: never', 'persistent_browser: always'),
    'day-long access tokens': ('access_token_minutes: 60', 'access_token_minutes: 1440'),
    'web apps idle for an hour': ('m365_web_idle_minutes: 15', 'm365_web_idle_minutes: 60'),
    # (3)
    'a VDI idle limit the image does not set': ('vdi:\n  idle_minutes: 15', 'vdi:\n  idle_minutes: 10'),
    'a VDI session longer than the image allows': ('  max_minutes: 480', '  max_minutes: 600'),
    # (4)
    'a device that locks late': ('class: RHEL 9 servers\n    lock_minutes: 15', 'class: RHEL 9 servers\n    lock_minutes: 30'),
    'an exception the CCSD does not approve': ('exception: CCSD tailoring action 2', 'exception: CCSD tailoring action 5'),
    'a longer lock than the AMP states': ('lock_minutes: 15\ndevices:', 'lock_minutes: 20\ndevices:'),
    'a Tier 0 idle timeout the PAW does not use': ('session: Tier 0 activation\n    max_hours: 1\n    idle_minutes: 10', 'session: Tier 0 activation\n    max_hours: 1\n    idle_minutes: 5'),
}

failed = []
def run(text):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'sessions.yaml')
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
print(f'check_sessions.py rejected all {len(CASES)} broken copies')
