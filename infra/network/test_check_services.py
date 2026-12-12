"""Prove check_services.py rejects a register that breaks one of its rules.

Each case edits a copy of service-integration.yaml and runs the check on the copy.
Run from the repository root: python infra/network/test_check_services.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'service-integration.yaml'), encoding='utf-8').read()
CASES = {
    'a connection the rule base does not allow': ('      - { to: ml-prod, flows: [F9, F16], ports: [443] }\n      - { to: datacenter, flows: [F8, F10], ports: [443] }\n    owner: Mission Team 1',
                                                  '      - { to: mt2-prod, flows: [F7], ports: [443] }\n      - { to: datacenter, flows: [F8, F10], ports: [443] }\n    owner: Mission Team 1'),
    'a connection with no flow': ('      - { to: plat-prod, flows: [F25], ports: [443] }', '      - { to: plat-prod, flows: [], ports: [443] }'),
    'a flow that does not exist': ('      - { to: mt2-prod, flows: [F7], ports: [443] }\n    owner: Platform Team\n    reviewed: 2028-01-14\n\n  - id: aks-plat-prod',
                                   '      - { to: mt2-prod, flows: [F77], ports: [443] }\n    owner: Platform Team\n    reviewed: 2028-01-14\n\n  - id: aks-plat-prod'),
    'a subnet the spoke does not have': ('    subnet: training\n', '    subnet: gpu\n'),
    'a delegation the spoke file lacks': ('    delegation: Microsoft.ContainerInstance/containerGroups\n', '    delegation: Microsoft.Web/serverFarms\n'),
    'a connection with no ports': ('      - { to: plat-prod, flows: [F14, F38, F40, F44], ports: [443] }', '      - { to: plat-prod, flows: [F14, F38, F40, F44] }'),
    'a stale review': ('    owner: ML Team\n    reviewed: 2028-01-14\n\n  - id: aks-mt1-prod', '    owner: ML Team\n    reviewed: 2027-03-01\n\n  - id: aks-mt1-prod'),
    'an ended connection with no reason': ('terminated: []', 'terminated:\n  - { service: report-index, date: 2027-07-01 }'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'service-integration.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches service-integration.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_services.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
