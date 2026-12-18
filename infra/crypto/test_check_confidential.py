"""Prove check_confidential.py rejects a broken confidential-computing evaluation.

Each case writes an edited copy of confidential-computing.yaml and expects the check to fail.
Run from the repository root: python infra/crypto/test_check_confidential.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'confidential-computing.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'a workload left out': ('  - component: Partner API\n    rows: [4]\n    required: false\n    grounds: [cleared-operator, dedicated-hosts, customer-keys]\n', ''),
    'a component the spokes do not hold': ('  - component: Signals workbench\n', '  - component: Signals console\n'),
    'a workload listed twice': ('  - component: Mission report index\n', '  - component: Analyst portal\n'),
    'no rows named': ('  - component: Embedding model endpoint\n    rows: [3]\n', '  - component: Embedding model endpoint\n    rows: []\n'),
    'a ground the file does not define': ('    grounds: [managed-service, cleared-operator]', '    grounds: [too-expensive]'),
    'a required deployment with no size': ('  - component: Mission-planning agent\n    rows: [5]\n    required: false\n', '  - component: Mission-planning agent\n    rows: [5]\n    required: true\n'),
    'no answer on whether it is required': ('  - component: Feedback endpoints\n    rows: [3]\n    required: false\n', '  - component: Feedback endpoints\n    rows: [3]\n'),
    'no triggers': ('triggers:\n  - A payload vendor agreement', 'old_triggers:\n  - A payload vendor agreement'),
    'attestation after keys are released': ('  attestation: Guest attestation through Microsoft Azure Attestation, verified before the workload receives any key', '  attestation: Guest attestation through Microsoft Azure Attestation, checked weekly'),
    'no performance measurement': ('  performance: Measure', '  note: Measure'),
    'a store with no cover': ("    covered_by: Its customer-managed key, cmk-data in the Mission Team 1 Prod spoke", "    covered_by: ''"),
}
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches confidential-computing.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_confidential.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken evaluations passed the check')
print(f'{len(CASES)} broken evaluations rejected')
