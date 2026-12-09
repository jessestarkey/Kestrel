"""Prove check.py rejects a Continuous Monitoring Plan that has drifted from its sources.

Each case writes an edited copy of the plan and expects the check to fail.
Run from the repository root: python tools/conmon/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PLAN = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Continuous-Monitoring-Plan.md'), encoding='utf-8').read()
CASES = {
    'a metric starting before its outcome': ('| Any review past its due date | ISSM | Phase 2 |', '| Any review past its due date | ISSM | Phase 1 |'),
    'a metric starting after its outcome': ('| AP-2.13 | Any | Platform Team | Phase 1 |', '| AP-2.13 | Any | Platform Team | Phase 2 |'),
    'a metric from no SIP outcome': ('| Break-glass account use | ID-4.6 |', '| Break-glass account use | ID-4.99 |'),
    'a vague monitoring frequency': ('| Dormancy | Every 24 hours |', '| Dormancy | Regularly |'),
    'a vague assessment frequency': ('| CP, IR, AT, PL, PM, and CA | Year 3 of each cycle |', '| CP, IR, AT, PL, PM, and CA | Periodically |'),
    'a family with no assessment tier': ('| CP, IR, AT, PL, PM, and CA |', '| CP, IR, AT, PL, and PM |'),
    'a High row left out of reporting': ('- A threshold breach on CCSD row 6, 8, 10, or 13', '- A threshold breach on CCSD row 6, 8, or 10'),
    'the stale tailoring action 3 date': ('not fielded by 2028-12-31', 'not fielded by 2027-07-31'),
}
failed = []
for name, (old, new) in CASES.items():
    assert PLAN.count(old) == 1, f'{name}: the case no longer matches the plan'
    with tempfile.NamedTemporaryFile('w', delete=False, encoding='utf-8', dir=HERE, suffix='.tmp') as f:
        f.write(PLAN.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken plans passed the check')
print(f'{len(CASES)} broken plans rejected')
