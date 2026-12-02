"""Prove check_exemptions.py rejects a broken exemption register.

Each case writes an edited copy of exemptions.yaml and expects the check to fail.
Run from the repository root: python infra/policy/test_check_exemptions.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'exemptions.yaml'), encoding='utf-8').read()
CASES = {
    'a decision the board never approved': ('decision: CCB-2027-022', 'decision: CCB-2027-099'),
    'a policy outside the assignment': ('policy: kestrel-storage-public-network-disabled', 'policy: kestrel-log-aks-audit'),
    'an unknown assignment': ('assignment: kestrel-il5-baseline', 'assignment: kestrel-everything'),
    'no conditions': ('    conditions:\n', '    conditions: []\n    old_conditions:\n'),
}
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches exemptions.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8') as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_exemptions.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
