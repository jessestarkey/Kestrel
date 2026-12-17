"""Prove check.py rejects a key register that breaks one of its rules.

Each case edits a copy of cmk-register.yaml and runs the check on the copy.
Run from the repository root: python infra/crypto/keys/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'cmk-register.yaml'), encoding='utf-8').read()
CASES = {
    'a 2048-bit key': ('  size: 3072', '  size: 2048'),
    'a two-year rotation': ('  rotate_days: 365', '  rotate_days: 730'),
    'a key generated outside the HSMs': ('  source: nshield', '  source: key-vault'),
    'a cluster without its disk key': ('  - spoke: mt1-prod\n    name: aks-disks\n    protects: Node disks of the prod cluster\n    clusters: [prod]\n    data_class: workload data on node disks\n    classes: [2, 3, 4]\n    owner: Mission Team 1\n', ''),
    'a cluster key missing a cluster': ('  - spoke: mt2-devtest\n    name: aks-etcd\n    protects: Kubernetes secrets in the dev, test, and stage clusters\' etcd\n    clusters: [dev, test, stage]', '  - spoke: mt2-devtest\n    name: aks-etcd\n    protects: Kubernetes secrets in the dev, test, and stage clusters\' etcd\n    clusters: [dev, test]'),
    'a data service with no key or exemption': ('    consumers: [portal-database, report-index]', '    consumers: [portal-database]'),
    'a key for a service in another spoke': ('    consumers: [aci-agent-tools]', '    consumers: [aci-agent-tools, portal-database]'),
    'ML Dev/Test data on platform keys': ('    consumers: [aml-training]', '    consumers: []'),
    'a command link key in the cloud': ('    data_class: mission data, labeled training sets, and model checkpoints', '    data_class: command link key material'),
    'a key with no owner for its tags': ('    data_class: mission data, labeled training sets, and model checkpoints\n    classes: [7, 8]\n    owner: ML Team', '    data_class: mission data, labeled training sets, and model checkpoints\n    classes: [7, 8]'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'cmk-register.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches cmk-register.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
