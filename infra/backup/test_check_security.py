"""Prove check_security.py rejects broken backup access and encryption.

Each case edits a copy of security.yaml, jobs.yaml, the CyberArk safes, the
veeam_security role, or the Contingency Plan, and expects the check to fail for its own
reason.
Run from the repository root: python infra/backup/test_check_security.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FILES = {'security': os.path.join(HERE, 'security.yaml'),
         'jobs': os.path.join(HERE, 'jobs.yaml'),
         'privileged': os.path.join(ROOT, 'infra', 'identity', 'privileged.yaml'),
         'role': os.path.join(ROOT, 'infra', 'ansible', 'roles', 'veeam_security', 'tasks', 'main.yml'),
         'cp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md')}
ORIG = {k: open(p, encoding='utf-8').read() for k, p in FILES.items()}
ENV = {'jobs': 'BACKUP_JOBS', 'privileged': 'BACKUP_PRIVILEGED', 'role': 'BACKUP_ROLE', 'cp': 'BACKUP_CP'}
# Each case is (file, text to replace, its replacement, a phrase the failure must contain).
CASES = {
    'a role the catalog does not adopt': ('security', '      - role: Veeam Restore Operator', '      - role: Veeam Tape Operator', 'differ from the ones the role catalog adopts'),
    'a role bound to a local account': ('security', 'principal: KESTREL\\KESTREL-T0-Veeam-Operators', 'principal: DC-VBR-01\\veeamop', 'never a local account'),
    'a safe CyberArk does not have': ('security', '    safe: KESTREL-BackupOps\n        duties: Start', '    safe: KESTREL-Ops\n        duties: Start', 'is not in privileged.yaml'),
    'a Tier 1 safe for a Tier 0 server': ('privileged', "holds: \"The Veeam Backup Operator and Restore Operator accounts\", tier: tier0", "holds: \"The Veeam Backup Operator and Restore Operator accounts\", tier: tier1", 'must be a Tier 0 safe'),
    'deletion without a second person': ('privileged', 'users: KESTREL Tier 0 Backup Operators, approvers: KESTREL ISSOs, dual_control: true', 'users: KESTREL Tier 0 Backup Operators, approvers: KESTREL ISSOs, dual_control: false', 'needs dual control'),
    'deleting and running jobs from one safe': ('security', '    safe: KESTREL-Backup\n        duties: Edit', '    safe: KESTREL-BackupOps\n        duties: Edit', 'different safe'),
    'an operator who can delete': ('security', '        destructive: false\n      - role: Veeam Restore Operator', '        destructive: true\n      - role: Veeam Restore Operator', 'only the Backup Administrator role'),
    'two roles in one group': ('security', 'principal: KESTREL\\KESTREL-T0-Veeam-Restore', 'principal: KESTREL\\KESTREL-T0-Veeam-Operators', 'its own group'),
    'domain administrators keeping a role': ('security', 'removed: [BUILTIN\\Administrators, KESTREL\\Domain Admins, KESTREL\\Enterprise Admins]', 'removed: [KESTREL\\Enterprise Admins]', 'Domain Admins groups must hold no'),
    'a console without MFA': ('security', '      mfa: true', '      mfa: false', 'require MFA'),
    'services under a named account': ('security', 'service_account: LocalSystem', 'service_account: KESTREL\\svc-veeam', 'LocalSystem'),
    'an MFA exemption with no reason': ('security', "      reason: Veeam's MFA does not apply to PowerShell, so the account that applies jobs.yaml and this file must be marked as a service account\n", '', 'say why it is exempt'),
    'SSH left on a repository': ('security', 'ssh_after_deployment: false', 'ssh_after_deployment: true', 'no SSH after deployment'),
    'a copy job with its own key': ('jobs', '    encryption: source', '    encryption: job-key', 'keeps each source'),
    'an unencrypted Veeam job': ('jobs', '    encryption: job-key\n    group: domain_controllers', '    encryption: none\n    group: domain_controllers', 'under its own key'),
    'a role that never uses the key manager': ('role', '-KMSServer $kms -KMSSourceName', '-KMSSourceName', 'does not apply -KMSServer'),
    'a role that passes an unencrypted job': ('role', 'failed_when: veeam_security_unencrypted.output | length > 0', 'failed_when: false', 'fail on an unencrypted job'),
    'traffic left in the clear inside a network': ('security', 'target: 0.0.0.0-255.255.255.255, encrypt: true }', 'target: 0.0.0.0-255.255.255.255, encrypt: false }', 'must encrypt every path'),
    'a key manager at one site': ('security', 'nodes: [dc-kc-01.kestrel.mil, alt-kc-01.kestrel.mil]', 'nodes: [dc-kc-01.kestrel.mil]', 'one node at each site'),
    'keys not rooted in the HSMs': ('security', 'root_of_trust: nShield security world', 'root_of_trust: software', 'rooted in the nShield'),
    'a staged export left out': ('security', 'paths: [D:\\Exports\\panorama, D:\\Exports\\infoblox, D:\\Exports\\apic, D:\\Exports\\configmgr, D:\\Exports\\aap, D:\\Exports\\ot-captures, D:\\Exports\\storagegrid]', 'paths: [D:\\Exports\\panorama, D:\\Exports\\infoblox]', 'staged exports'),
    'a key rotating every two years': ('security', '    rotate_days: 365\n    retired_kept_days', '    rotate_days: 730\n    retired_kept_days', 'rotates within a year'),
    'a retired key destroyed before its copies': ('security', 'retired_kept_days: 400', 'retired_kept_days: 90', "shorter than the longest copy"),
    'no escrow recorded': ('security', "    escrow: The alternate site's KeyControl node holds every key, and KeyControl's own encrypted backup, sealed under the nShield security world, is kept at the alternate site and never written to Veeam\n", '', 'escrow'),
    'a cloud backup key the register lacks': ('security', '    - { spoke: plat-prod, name: backup }', '    - { spoke: plat-prod, name: backups }', 'not in the key register'),
    'four-eyes turned off': ('security', '      four_eyes: true', '      four_eyes: false', 'four-eyes authorization must be on'),
    'an approver among the backup operators': ('privileged', 'holds: "The Veeam Security Administrator account", tier: tier0, users: KESTREL Tier 0 Key Custodians', 'holds: "The Veeam Security Administrator account", tier: tier0, users: KESTREL Tier 0 Backup Operators', 'outside the backup operators'),
    'retention guarded by four-eyes alone': ('security', '  - operation: Shorten a retention period or edit a policy\n    guards: [dual-control]', '  - operation: Shorten a retention period or edit a policy\n    guards: [four-eyes]', 'must need dual control'),
    'an Azure vault operation without the guard': ('security', '    guards: [resource-guard]', '    guards: [dual-control]', 'must need the Resource Guard'),
    'a guard that excludes an operation': ('security', '    excluded_operations: []', '    excluded_operations: [Restore]', 'excludes no operation'),
    'no named operation for job state': ('security', '  - operation: Disable or delete a job', '  - operation: Pause a job', "nothing for 'Disable or delete a job'"),
    'a Contingency Plan that does not point here': ('cp', 'blob/main/infra/backup/security.yaml)', 'blob/main/infra/backup/)', "Contingency Plan's Section 4 does not point"),
}
check = os.path.join(HERE, 'check_security.py')
failed = []
for name, (which, old, new, expect) in CASES.items():
    assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches its file'
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        paths = {k: os.path.join(tmp, os.path.basename(p)) for k, p in FILES.items()}
        for key, path in paths.items():
            open(path, 'w', encoding='utf-8').write(ORIG[key].replace(old, new) if key == which else ORIG[key])
        env = dict(os.environ, **{v: paths[k] for k, v in ENV.items()})
        r = subprocess.run([sys.executable, check, paths['security']], capture_output=True, text=True, env=env)
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check or failed for another reason')
print(f'{len(CASES)} broken cases rejected, each for its own reason')
