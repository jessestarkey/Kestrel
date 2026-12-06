"""Prove check.py rejects broken dependency review criteria.

Each case writes an edited copy of criteria.yaml and expects the check to fail.
Run from the repository root: python infra/policy/dependencies/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'criteria.yaml'), encoding='utf-8').read()
CASES = {
    'a license in two decisions': ('  accepted: [MIT,', '  accepted: [GPL-3.0-only, MIT,'),
    'a license family the ASP does not accept': ('ISC, PSF-2.0', 'ISC, Unlicense, PSF-2.0'),
    'unknown licenses let through': ('  unknown: refused', '  unknown: allowed'),
    'a release age the ASP does not state': ('    value: 14\n', '    value: 7\n'),
    'a criterion nothing checks': ("    threshold: A name that does not imitate a reserved KESTREL name or a popular package\n    evaluated_by: reviewer",
                                   "    threshold: A name that does not imitate a reserved KESTREL name or a popular package\n    evaluated_by: someone"),
    'a numeric threshold with no value': ('    value: 90\n', ''),
    'a criterion the ASP does not list': ('exception_path: RK-1.4', '  - id: downloads\n    threshold: Popular enough\n    evaluated_by: reviewer\nexception_path: RK-1.4'),
    'exceptions outside the risk acceptance process': ('exception_path: RK-1.4', 'exception_path: team-lead'),
}
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches criteria.yaml'
    text = ORIG.replace(old, new)
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(text)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken criteria passed the check')
print(f'{len(CASES)} broken criteria rejected')
