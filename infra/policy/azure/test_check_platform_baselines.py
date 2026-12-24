"""Prove check_platform_baselines.py rejects a broken set of platform baselines.

Each case edits a copy of platform-baselines.yaml and runs the check on the copy.
Run from the repository root: python infra/policy/azure/test_check_platform_baselines.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'platform-baselines.yaml'), encoding='utf-8').read()
CASES = {
    'a managed service with no baseline': ('    services: [report-index, agent-memory]\n', '    services: []\n'),
    'a baseline for a service that does not exist': ('    services: [portal-database]\n', '    services: [portal-database, reporting-database]\n'),
    'two baselines for one resource type': ('    type: Microsoft.Sql/servers\n', '    type: Microsoft.Search/searchServices\n'),
    'a baseline with nothing for authentication': ('    authentication: { policies: [kestrel-search-local-auth-disabled] }\n', ''),
    'a definition that does not exist': ('kestrel-servicebus-public-network-disabled] }', 'kestrel-servicebus-private-endpoint] }'),
    'a misspelled logging definition': ('    logging: { policies: [kestrel-log-search] }', '    logging: { policies: [kestrel-log-search, kestrel-search-cmk-unassigned] }'),
    'a definition for another provider': ('    network: { policies: [kestrel-ml-public-network-disabled] }', '    network: { policies: [kestrel-storage-public-network-disabled] }'),
    'a DI-3.4.1 definition no baseline uses': ('    least_functionality: { policies: [kestrel-web-ftp-disabled, kestrel-web-remote-debugging-off] }', '    least_functionality: { policies: [kestrel-web-remote-debugging-off] }'),
    'a prompt logging exemption with no evidence': ("      evidence: Microsoft's approval of KESTREL's application for each subscription that holds a deployment\n", ''),
    'a prompt logging exemption reviewed every two years': ('      review_days: 365\n', '      review_days: 730\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'platform-baselines.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches platform-baselines.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_platform_baselines.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken baselines passed the check')
print(f'{len(CASES)} broken baselines rejected')
