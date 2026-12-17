"""Prove check.py rejects a broken runtime baseline.

Each case writes an edited copy of baseline.yaml and expects the check to fail.
Run from the repository root: python infra/kubernetes/runtime-baseline/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'baseline.yaml'), encoding='utf-8').read()
CASES = {
    'a decision the board never approved': ('approved: CCB-2027-090', 'approved: CCB-2027-999'),
    'an area with no setting': ('    area: cookies\n', '    area: headers\n'),
    'two settings sharing an ID': ('  - id: RB-17\n', '  - id: RB-16\n'),
    'a setting with no required value': ('    required: runAsNonRoot is true\n', ''),
    'a setting nothing enforces': ('    required: Debug endpoints, profilers, and stack traces in responses are off\n    enforced_by: { kind: stage }',
                                   '    required: Debug endpoints, profilers, and stack traces in responses are off\n    enforced_by: { kind: someday }'),
    'an admission setting naming a rule no cluster runs': ('rule: kestrel-read-only-root }', 'rule: kestrel-read-only-root-v2 }'),
    'an admission rule no setting names': ('    enforced_by: { kind: admission, rule: kestrel-resource-limits }', '    enforced_by: { kind: stage }'),
    'a stage setting with no evaluator': ('  - id: RB-17\n', '  - id: RB-90\n'),
    'an evaluated setting moved to admission': ('    required: Strict-Transport-Security set, and X-Content-Type-Options nosniff\n    enforced_by: { kind: stage }',
                                                '    required: Strict-Transport-Security set, and X-Content-Type-Options nosniff\n    enforced_by: { kind: admission, rule: kestrel-resource-limits }'),
    'a cookie value the ASP does not state': ('Secure, HttpOnly, and SameSite=Strict on every cookie', 'Secure, HttpOnly, and SameSite=Lax on every cookie, and never SameSite=None'),
}
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches baseline.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken baselines passed the check')
print(f'{len(CASES)} broken baselines rejected')
