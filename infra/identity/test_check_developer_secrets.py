"""Prove check_developer_secrets.py rejects a broken developer secrets workflow.

Each case writes an edited copy of the ignore baseline, or a manifest directory with one
broken container, and expects the check to fail. The real files must pass.
Run from the repository root: python infra/identity/test_check_developer_secrets.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
CHECK = os.path.join(HERE, 'check_developer_secrets.py')
BASE = open(os.path.join(INFRA, 'gitlab', 'secret-detection', 'gitignore-baseline'), encoding='utf-8').read()
POD = """apiVersion: apps/v1
kind: Deployment
metadata: {{ name: demo }}
spec:
  template:
    spec:
      containers:
        - name: demo
          env:
            - {{ name: {name}, value: "{value}" }}
"""
failures = []


def run(baseline=BASE, manifest=None):
    with tempfile.TemporaryDirectory() as d:
        man = os.path.join(d, 'kubernetes')
        shutil.copytree(os.path.join(INFRA, 'kubernetes'), man)
        if manifest:
            open(os.path.join(man, 'demo.yaml'), 'w', encoding='utf-8').write(manifest)
        bl = os.path.join(d, 'gitignore-baseline')
        open(bl, 'w', encoding='utf-8').write(baseline)
        return subprocess.run([sys.executable, CHECK, man, bl], capture_output=True, text=True).returncode


if run() != 0:
    failures.append('the real files fail the check')
cases = {
    'environment files not ignored': dict(baseline=BASE.replace('.env\n', '', 1)),
    'private keys not ignored': dict(baseline=BASE.replace('*.key\n', '')),
    'a literal database password': dict(manifest=POD.format(name='DB_PASSWORD', value='hunter2')),
    'a literal API token': dict(manifest=POD.format(name='JIRA_TOKEN', value='abc123')),
}
for name, kw in cases.items():
    if run(**kw) == 0:
        failures.append(f'{name}: not rejected')
    else:
        print(f'rejected: {name}')
if run(manifest=POD.format(name='JIRA_TOKEN_FILE', value='/mnt/secrets/jira-token')) != 0:
    failures.append('a mounted secret file path was rejected')
if failures:
    sys.exit('\n'.join(failures))
print(f'{len(cases)} broken workflows rejected, and a mounted file accepted')
