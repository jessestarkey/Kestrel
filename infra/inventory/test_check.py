"""Prove check.py rejects a license register that breaks one of its rules.

Each case edits a copy of licenses.yaml and runs the check on the copy.
Run from the repository root: python infra/inventory/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'licenses.yaml'), encoding='utf-8').read()
CASES = {
    'a contract with no register entry': ('  C14: { kind: hardware, metric: per sensor, quantity: 4 sensors, usage: Corelight fleet manager, owner: Security Team }\n', ''),
    'a contract with no owner': ('usage: Bastille sensor list, owner: Security Team }', 'usage: Bastille sensor list }'),
    'a contract with no usage measure': ('usage: Veeam license usage report, ', ''),
    'a stale review': ('reviewed: 2027-10-24', 'reviewed: 2027-03-01'),
    'a source-available product with no terms': ("  packer: { license: Business Source License 1.1, use: Building KESTREL's own images, which the license permits since KESTREL offers no competing service, owner: Platform Team }\n", ''),
    'no control enforcing the peer-to-peer ban': ('  enforced_by:\n    - App Control for Business and fapolicyd allow only listed software on every host\n    - The shared firewall rule base names its applications and denies everything else\n    - Defender for Endpoint alerts on any peer-to-peer client it detects\n', '  enforced_by: []\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'licenses.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches licenses.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
