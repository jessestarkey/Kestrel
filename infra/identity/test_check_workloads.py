"""Prove check_workloads.py rejects a broken workload identity register.

Each case writes an edited copy of workloads.yaml and expects the check to fail.
Run from the repository root: python infra/identity/test_check_workloads.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'workloads.yaml'), encoding='utf-8').read()
CASES = {
    'a runner with no identity': ("  - { name: runner-mt2, spoke: plat-prod, cluster: prod, mechanism: aks-workload-identity, namespace: gitlab-runner-mt2, service_account: job-mt2, owner: Mission Team 2, purpose: Mission Team 2 pipeline jobs }\n", ''),
    'a cluster the spoke does not have': ('name: runner-ml, spoke: plat-prod, cluster: prod,', 'name: runner-ml, spoke: plat-prod, cluster: stage,'),
    'a spoke that does not exist': ('name: runner-data, spoke: plat-prod,', 'name: runner-data, spoke: plat-test,'),
    'a mechanism nobody selected': ('name: runner-platform, spoke: plat-prod, cluster: prod, mechanism: aks-workload-identity,', 'name: runner-platform, spoke: plat-prod, cluster: prod, mechanism: client-secret,'),
    'a name registered twice': ('name: runner-release,', 'name: runner-mt1,'),
    'a second Entra host': ('entra_hosts: [login.microsoftonline.us]', 'entra_hosts: [login.microsoftonline.us, graph.microsoft.us]'),
}
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches workloads.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_workloads.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
