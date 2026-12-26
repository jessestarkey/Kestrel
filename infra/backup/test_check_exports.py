"""Prove check_exports.py rejects a broken export register. RC-1.3.1 and RC-1.3.2.

Each case edits a copy of exports.yaml and expects the check to fail for its own reason.
Run from the repository root: python infra/backup/test_check_exports.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'exports.yaml'), encoding='utf-8').read()
CASES = {
    'a system the baseline lacks': ('    system: Automation platform\n', '    system: Automation platforms\n', 'not a system in the coverage baseline'),
    'an export slower than its policy': ('    schedule_minutes: 1440\n    lands_in: D:\\Exports\\aap', '    schedule_minutes: 10080\n    lands_in: D:\\Exports\\aap', 'slower than the 24h policy'),
    'a primary export behind a 4h system run daily': ('    secondary_to: the rule base as code\n', '', 'slower than the 4h policy'),
    'an export left in its service': ('    lands_in: D:\\Exports\\configmgr', '    lands_in: E:\\SiteBackup', 'outside the staging share'),
    'an export no file job copies': ('    job: dc-apic-exports', '    job: dc-config-exports', 'no Veeam file job copies'),
    'an export with no code behind it': ("    built_in: { file: infra/ansible/roles/service_exports/tasks/configmgr.yml, has: ['-MaintenanceTask BackupSiteServer', '-DaysOfWeek $days'] }",
                                         "    built_in: { file: infra/ansible/roles/service_exports/tasks/configmgr.yml, has: ['-MaintenanceTask BackupSiteServer', 'Set-CMSchedule'] }", 'does not hold'),
    'a custom export with no named owner': ('    owner: Ravi Menon, Platform Team automation lead', '    owner: Platform Team', 'names the person'),
    'a custom export with no vaulted credential': ('    credential: { safe: KESTREL-BackupOps, object: export-sftp-key-aap }', '    credential: { file: /root/.ssh/id_rsa }', 'neither CyberArk'),
    'a custom export that checks nothing': ('    verify: { format: pgdump, min_bytes: 1048576 }', '    verify: { format: pgdump, min_bytes: 0 }', 'no format and minimum size'),
    'a custom export that reports elsewhere': ('    signal: { sourcetype: "kestrel:backup:run", index: backup, job: aap-database }', '    signal: { sourcetype: "kestrel:backup:run", index: main, job: aap-database }', 'backup index'),
    'a custom export the detections miss': ('    signal: { sourcetype: "kestrel:backup:run", index: backup, job: aap-database }', '    signal: { sourcetype: "kestrel:backup:run", index: backup, job: aap-db }', 'do not list'),
    # No export is planned since Jira's left the register, so the case turns the grid's
    # export back into a planned one, past its date, under a system that claims in place.
    'a planned export past its date': ('    status: in-place\n    built_in: { file: infra/ansible/roles/service_exports/tasks/storagegrid.yml', '    status: planned\n    due: 2027-12-31\n    built_in: { file: infra/ansible/roles/service_exports/tasks/storagegrid.yml', 'clock has not passed'),
    'a planned export under a system in place': ('    status: in-place\n    built_in: { file: infra/ansible/roles/service_exports/tasks/storagegrid.yml', '    status: planned\n    due: 2099-12-31\n    built_in: { file: infra/ansible/roles/service_exports/tasks/storagegrid.yml', 'but Mission data lake claims in-place'),
    'a recovery package with no zip check': ('    verify: { format: zip, min_bytes: 4096 }', '    verify: { format: zip, min_bytes: 0 }', 'no format and minimum size'),
    'an omission with no reason': ('    reason: Their configuration is code and their weights are the provider\'s, so a deployment is rebuilt rather than restored.', '    reason: ""', 'states no reason'),
}
check = os.path.join(HERE, 'check_exports.py')
failed = []
for name, (old, new, expect) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches exports.yaml'
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'exports.yaml')
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, check, path], capture_output=True, text=True)
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check or failed for another reason')
print(f'{len(CASES)} broken cases rejected, each for its own reason')
