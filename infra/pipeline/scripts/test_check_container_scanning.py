"""Prove check_container_scanning.py rejects bad acceptances or a lowered threshold.

Each case writes a register and expects the check to fail, after one well-formed
acceptance passes.
Run from the repository root: python infra/pipeline/scripts/test_check_container_scanning.py
"""
import os, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
GOOD = {'image': 'ironbank/ironbank/redhat/ubi/ubi9-minimal', 'cve': 'CVE-2025-26519', 'decision': 'CCB-2027-036', 'expires': '2028-05-01', 'review_by': '2028-02-01'}

def run(threshold, accepted):
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        yaml.safe_dump({'threshold': threshold, 'accepted': accepted}, f)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_container_scanning.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    return r.returncode

T = ['Critical', 'High']
assert run(T, [GOOD]) == 0, 'a well-formed acceptance should pass'
CASES = {
    'a threshold lowered to Critical only': run(['Critical'], []),
    'an acceptance for an image KESTREL does not pull': run(T, [{**GOOD, 'image': 'library/nginx'}]),
    'an acceptance with no single CVE': run(T, [{**GOOD, 'cve': 'all of busybox'}]),
    'an acceptance with no approved decision': run(T, [{**GOOD, 'decision': 'CCB-2027-999'}]),
    'an acceptance that runs more than a year': run(T, [{**GOOD, 'expires': '2029-12-31'}]),
    'an acceptance with no expiry': run(T, [{k: v for k, v in GOOD.items() if k != 'expires'}]),
    'an acceptance with no review date': run(T, [{k: v for k, v in GOOD.items() if k != 'review_by'}]),
    'a review more than 90 days after the decision': run(T, [{**GOOD, 'review_by': '2028-03-01'}]),
}
failed = [n for n, rc in CASES.items() if rc == 0]
for n, rc in CASES.items():
    print(f"{'rejected' if rc else 'ACCEPTED'}: {n}")
if failed:
    sys.exit(f'{len(failed)} bad registers passed the check')
print(f'{len(CASES)} bad registers rejected, and a well-formed acceptance passes')
