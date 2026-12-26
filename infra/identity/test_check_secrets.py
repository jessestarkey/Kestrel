"""Proves check_secrets.py rejects a secrets register, vault, or manifest that breaks a rule.

Each case edits one file in a copy of the files the check reads, then runs the check on
the copy. Run from the repository root: python infra/identity/test_check_secrets.py
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
COPY = ['infra/identity', 'infra/kubernetes', 'infra/pipeline/manifests', 'infra/landing-zone/spokes',
        'infra/landing-zone/deploy.yaml', 'infra/crypto/pki/renewal.yaml']
REG = 'infra/identity/secrets.yaml'
PLAT = 'infra/landing-zone/spokes/plat-prod.tfvars'
WORK = 'infra/identity/workloads.yaml'
ROT = 'infra/kubernetes/secret-rotation/rotator.yaml'
CASES = {
    'a secret the vault holds but the register omits': (REG, '  - { name: dtrack-kek, vault: plat-prod, class: generated, rotation: pipeline, cadence_days: 365, owner: Platform Team }\n', ''),
    'a registered secret the vault does not hold': (PLAT, '  confluence-license          = "Confluence Data Center\'s license key"\n', ''),
    'a rotator secret on a yearly cadence': (REG, 'name: confluence-db-password, vault: plat-prod, class: generated, rotation: rotator, cadence_days: 30,', 'name: confluence-db-password, vault: plat-prod, class: generated, rotation: rotator, cadence_days: 365,'),
    'an issued secret given to the rotator': (REG, 'name: confluence-license, vault: plat-prod, class: issued, rotation: owner,', 'name: confluence-license, vault: plat-prod, class: issued, rotation: rotator,'),
    'an issued secret with no issuer': (REG, ', issuer: Atlassian }', ' }'),
    'a token kept for two years': (REG, 'name: dtrack-jira-token, vault: plat-prod, class: issued, rotation: owner, cadence_days: 90,', 'name: dtrack-jira-token, vault: plat-prod, class: issued, rotation: owner, cadence_days: 730,'),
    'a grant on an unregistered secret': (WORK, '      - { spoke: plat-prod, kind: secret, name: splunk-hec-backup-token, role: Key Vault Secrets User }\n    azure_roles: []\n    backup_grants: [confluence-shared-home]', '      - { spoke: plat-prod, kind: secret, name: splunk-hec-admin-token, role: Key Vault Secrets User }\n    azure_roles: []\n    backup_grants: [confluence-shared-home]'),
    'another identity writing a secret': (WORK, '      - { spoke: plat-prod, kind: secret, name: splunk-hec-backup-token, role: Key Vault Secrets User }\n    azure_roles: []\n    backup_grants: [confluence-shared-home]', '      - { spoke: plat-prod, kind: secret, name: splunk-hec-backup-token, role: Key Vault Secrets Officer }\n    azure_roles: []\n    backup_grants: [confluence-shared-home]'),
    'the rotator missing a write grant': (WORK, '      - { spoke: plat-prod, kind: secret, name: dtrack-db-password, role: Key Vault Secrets Officer }\n', ''),
    'a mount of an unregistered secret': ('infra/kubernetes/confluence/backup.yaml', '          objectName: splunk-hec-backup-token', '          objectName: splunk-hec-admin-token'),
    'a Secret written into a manifest': (ROT, '---\napiVersion: v1\nkind: ServiceAccount', '---\napiVersion: v1\nkind: Secret\nmetadata:\n  name: leaked\n  namespace: secret-rotation\nstringData:\n  password: hunter2\n---\napiVersion: v1\nkind: ServiceAccount'),
    'the rotator allowed to restart another workload': (ROT, '    resourceNames: [confluence]', '    resourceNames: [confluence, service-desk]'),
    'the rotator allowed to delete': (ROT, '    resourceNames: [dependency-track-api-server]\n    verbs: [get, patch]', '    resourceNames: [dependency-track-api-server]\n    verbs: [get, patch, delete]'),
    'a pair with one role': (REG, '    roles: [dtrack_a, dtrack_b]', '    roles: [dtrack_a, dtrack_a]'),
    'a Tier 0 passphrase outside the safe': (REG, '    - { name: tofu-state-hub, class: generated, rotation: pipeline, cadence_days: 365, owner: Platform Team }\n', ''),
    'a safe that does not exist': (REG, '  safe: KESTREL-Tier0State', '  safe: KESTREL-Tier0'),
    'a stale rotator plan': ('infra/kubernetes/secret-rotation/config.yaml', '"lead_days": 7', '"lead_days": 30'),
    'a registered secret named twice': (REG, '  - { name: dtrack-kek,', '  - { name: dtrack-github-app-key, vault: plat-prod, class: issued, rotation: owner, cadence_days: 365, owner: Platform Team, issuer: GitHub }\n  - { name: dtrack-kek,'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    for name, (rel, old, new) in CASES.items():
        work = os.path.join(tmp, 'repo')
        shutil.rmtree(work, ignore_errors=True)
        for p in COPY:
            src, dst = os.path.join(ROOT, p), os.path.join(work, p)
            if os.path.isdir(src):
                shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__', '.terraform'))
            else:
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy(src, dst)
        target = os.path.join(work, rel)
        text = open(target, encoding='utf-8', newline='').read().replace('\r\n', '\n')
        assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
        open(target, 'w', encoding='utf-8', newline='\n').write(text.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(work, 'infra', 'identity', 'check_secrets.py'), work], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken copies passed the check')
print(f'{len(CASES)} broken copies rejected')
