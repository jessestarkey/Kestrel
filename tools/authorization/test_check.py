"""Prove check.py rejects an authorization record that breaks one of its rules.

Each case edits a copy of iatt.yaml and runs the check on the copy.
Run from the repository root: python tools/authorization/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'iatt.yaml'), encoding='utf-8').read()
CASES = {
    'a grant after the demo clock': ('  granted: 2028-02-04\n', '  granted: 2099-02-04\n'),
    'an end after the ATO decision': ('  ends: 2029-06-30\n', '  ends: 2029-12-31\n'),
    'a flow the system description lacks': ('  - { flow: F28, purpose:', '  - { flow: F99, purpose:'),
    'a flow both connected and excluded': ('  - { flow: F7, reason:', '  - { flow: F14, reason:'),
    'an aircraft flow not limited to the test assets': ('  limited_to_test_assets: [F1, F2, F3, F6, F34]\n', '  limited_to_test_assets: [F1, F2, F3, F6]\n'),
    'no test assets': ('  test_assets: [spare aircraft, the simulator]\n', '  test_assets: []\n'),
    'an owner the SIP does not assign': ('    poam: POAM-2028-003\n', '    poam: POAM-2028-003\n    owner: Contractor X\n'),
    'a POA&M item that does not exist': ('    poam: POAM-2028-001\n', '    poam: POAM-2028-009\n'),
    'a POA&M item finishing after its condition': ('    due: 2028-06-30\n    poam: POAM-2028-001\n', '    due: 2028-05-31\n    poam: POAM-2028-001\n'),
    # C2 and C3 closed on 2029-02-28, so the case moves open condition C4's date back.
    'an open condition past due': ("    due: 2029-06-30\n    poam: null\n    status: Open\n  - id: C5", "    due: 2028-01-31\n    poam: null\n    status: Open\n  - id: C5"),
    'a closed condition with no closing date': ('    poam: null\n    status: Open\n  - id: C5', '    poam: null\n    status: Closed\n  - id: C5'),
    'a condition due after the authorization ends': ("    due: 2029-06-30\n    poam: null\n    status: Open\n  - id: C5", "    due: 2029-09-30\n    poam: null\n    status: Open\n  - id: C5"),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'iatt.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches iatt.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken records passed the check')
print(f'{len(CASES)} broken records rejected')
