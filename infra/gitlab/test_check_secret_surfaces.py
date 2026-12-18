"""Prove check_secret_surfaces.py rejects a broken register. ID-3.5.1 and ID-3.5.2.

Each case edits a copy of surfaces.yaml and expects the check to fail.
Run from the repository root: python infra/gitlab/test_check_secret_surfaces.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(HERE, 'secret-detection', 'surfaces.yaml')
CHECK = os.path.join(HERE, 'check_secret_surfaces.py')

CASES = {
    'a named surface dropped': ('  - id: object-storage\n', '  - id: object-stores\n'),
    'chat absent with no reason': ('    why: KESTREL runs no chat or collaboration tool inside the boundary. Teams work in Jira Service Management and Confluence, which the sweep reads.', '    why: None.'),
    'a surface under the wrong activity': ('  - id: machines\n    activity: ID-3.5.1', '  - id: machines\n    activity: ID-3.5.2'),
    'a queue Splunk does not route': ('    built_in: infra/pipeline/templates/container-hardening.gitlab-ci.yml\n    queue: security-team-on-call', '    built_in: infra/pipeline/templates/container-hardening.gitlab-ci.yml\n    queue: no-such-queue'),
    'a surface built in a file that does not exist': ('    built_in: infra/pipeline/scripts/ci_variable_audit.py', '    built_in: infra/pipeline/scripts/ci_variables.py'),
    'a sweep job not in its template': ('  job: secret-exposure-sweep', '  job: secret-sweep'),
    'a report the job does not keep': ('  report: secret-sweep.json', '  report: secrets.json'),
    'a kept field that can carry the value': ('  kept_fields: [rule, surface, location, line, fingerprint]', '  kept_fields: [rule, surface, location, line, fingerprint, match]'),
    'Gitleaks without KESTREL\'s rules': ('  rules: infra/gitlab/secret-detection/gitleaks.toml', '  rules: default'),
    'a chat surface both scanned and absent': ('not_present:\n', 'not_present:\n  - id: confluence\n    why: Confluence is not used by any team inside the KESTREL boundary today at all.\n'),
}

r = subprocess.run([sys.executable, CHECK, REG], capture_output=True, text=True)
assert r.returncode == 0, f'the check fails on the committed register: {r.stdout}'
text = open(REG, encoding='utf-8').read()
failed = []
with tempfile.TemporaryDirectory() as tmp:
    for name, (old, new) in CASES.items():
        assert text.count(old) == 1, f'{name}: the case no longer matches the register'
        p = os.path.join(tmp, 'surfaces.yaml')
        open(p, 'w', encoding='utf-8').write(text.replace(old, new))
        r = subprocess.run([sys.executable, CHECK, p], capture_output=True, text=True)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
        if r.returncode == 0:
            failed.append(name)
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
