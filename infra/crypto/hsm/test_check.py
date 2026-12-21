"""Prove check.py rejects a security world that breaks a KMP rule.

Each case edits one line of a copy of security-world.yaml and expects the check to
fail. Run from the repository root: python infra/crypto/hsm/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'security-world.yaml'), encoding='utf-8').read()
CASES = {
    'administrator quorum of one': ('administrator_card_set:\n  quorum: 2', 'administrator_card_set:\n  quorum: 1'),
    'row 13 set left inserted': ('  - name: root-ca\n    protects: [root certificate authority]\n    ccsd_row: 13\n    quorum: 2\n    cards: 3\n    persistent: false',
                                 '  - name: root-ca\n    protects: [root certificate authority]\n    ccsd_row: 13\n    quorum: 2\n    cards: 3\n    persistent: true'),
    'administrator also holds an operator card': ('holders: [Tier 0 administrator 4, Tier 0 administrator 5, ISSO 1]\n\n  - name: fleet-signing',
                                                  'holders: [Tier 0 administrator 1, Tier 0 administrator 5, ISSO 1]\n\n  - name: fleet-signing'),
    'remote administration on': ('remote_administration: false', 'remote_administration: true'),
    'audit logging off': ('audit_logging: true', 'audit_logging: false'),
    'module outside the inventory sites': ('site: alternate site', 'site: performer office'),
    'quorum equal to cards': ('  - name: datalink\n    protects: [datalink key-encryption keys, datalink traffic key generation, onboard model key-encryption keys]\n    ccsd_row: 13\n    quorum: 2\n    cards: 3',
                              '  - name: datalink\n    protects: [datalink key-encryption keys, datalink traffic key generation, onboard model key-encryption keys]\n    ccsd_row: 13\n    quorum: 3\n    cards: 3'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, 'hsm'))
    shutil.copy(os.path.join(HERE, 'check.py'), os.path.join(tmp, 'hsm', 'check.py'))
    shutil.copy(os.path.join(HERE, '..', 'fips-modules.yaml'), os.path.join(tmp, 'fips-modules.yaml'))
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches security-world.yaml'
        open(os.path.join(tmp, 'hsm', 'security-world.yaml'), 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(tmp, 'hsm', 'check.py')], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken worlds passed the check')
print(f'{len(CASES)} broken worlds rejected')
