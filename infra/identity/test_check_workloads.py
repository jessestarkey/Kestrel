"""Prove check_workloads.py rejects a broken workload identity register.

Each case writes an edited copy of workloads.yaml and expects the check to fail.
Run from the repository root: python infra/identity/test_check_workloads.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'workloads.yaml'), encoding='utf-8').read()
CASES = {
    'a runner with no identity': ('    namespace: gitlab-runner-mt2\n    service_account: job-mt2\n', '    namespace: gitlab-runner-mt2-old\n    service_account: job-mt2\n'),
    'a cluster the spoke does not have': ('  - name: runner-ml\n    spoke: plat-prod\n    cluster: prod\n', '  - name: runner-ml\n    spoke: plat-prod\n    cluster: stage\n'),
    'a spoke that does not exist': ('  - name: runner-data\n    spoke: plat-prod\n', '  - name: runner-data\n    spoke: plat-test\n'),
    'a mechanism nobody selected': ('  - name: runner-platform\n    spoke: plat-prod\n    cluster: prod\n    mechanism: aks-workload-identity\n', '  - name: runner-platform\n    spoke: plat-prod\n    cluster: prod\n    mechanism: client-secret\n'),
    'a name registered twice': ('  - name: runner-release\n', '  - name: runner-mt1\n'),
    'a team pipeline reaching a prod spoke': ('azure_roles: [{ spoke: mt1-devtest, role: Contributor }]', 'azure_roles: [{ spoke: mt1-prod, role: Contributor }]'),
    'a role broader than a pipeline needs': ('azure_roles: [{ spoke: ml-devtest, role: Contributor }]', 'azure_roles: [{ spoke: ml-devtest, role: Owner }]'),
    'an evidence grant that could delete': ("    azure_roles: [{ spoke: plat-devtest, role: Contributor }]\n    evidence_grants: [append]", "    azure_roles: [{ spoke: plat-devtest, role: Contributor }]\n    evidence_grants: [append, delete]"),
    'an evidence grant on a team runner': ('    azure_roles: [{ spoke: mt1-devtest, role: Contributor }]\n', '    azure_roles: [{ spoke: mt1-devtest, role: Contributor }]\n    evidence_grants: [append]\n'),
    'a vault administrator grant': ('{ spoke: plat-prod, kind: key, name: release-signing, role: Key Vault Crypto User }', '{ spoke: plat-prod, kind: key, name: release-signing, role: Key Vault Administrator }'),
    'a grant on a key the vault does not hold': ('{ spoke: plat-prod, kind: key, name: release-signing,', '{ spoke: plat-prod, kind: key, name: release-signing-old,'),
    'a second Entra host': ('entra_hosts: [login.microsoftonline.us]', 'entra_hosts: [login.microsoftonline.us, graph.microsoft.us]'),
    'the rotator writing a secret it does not rotate': ('      - { spoke: plat-prod, kind: secret, name: confluence-db-password, role: Key Vault Secrets Officer }', '      - { spoke: plat-prod, kind: secret, name: confluence-license, role: Key Vault Secrets Officer }'),
    'a team runner reading the directory': ('    azure_roles: [{ spoke: mt2-devtest, role: Contributor }]\n', '    azure_roles: [{ spoke: mt2-devtest, role: Contributor }]\n    graph_roles: [User.Read.All]\n'),
    'the release runner writing the directory': ('graph_roles: [User.Read.All, GroupMember.Read.All]', 'graph_roles: [User.Read.All, GroupMember.ReadWrite.All]'),
    'another workload writing a secret': ('      - { spoke: plat-prod, kind: secret, name: confluence-db-password, role: Key Vault Secrets User }', '      - { spoke: plat-prod, kind: secret, name: confluence-db-password, role: Key Vault Secrets Officer }'),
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
