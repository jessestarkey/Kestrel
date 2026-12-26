"""Prove check_verification.py rejects broken integrity verification.

Each case edits a copy of jobs.yaml, the veeam_jobs role, the backup detections, or the
Contingency Plan, and expects the check to fail for its own reason.
Run from the repository root: python infra/backup/test_check_verification.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FILES = {'jobs': os.path.join(HERE, 'jobs.yaml'),
         'role': os.path.join(ROOT, 'infra', 'ansible', 'roles', 'veeam_jobs', 'tasks', 'main.yml'),
         'detections': os.path.join(ROOT, 'infra', 'splunk', 'detections', 'backup-health.yaml'),
         'cp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md')}
ORIG = {k: open(p, encoding='utf-8').read() for k, p in FILES.items()}
ENV = {'role': 'BACKUP_JOBS_ROLE', 'detections': 'BACKUP_DETECTIONS', 'cp': 'BACKUP_CP'}
# Each case is (file, text to replace, its replacement, a phrase the failure must contain).
CASES = {
    'a quarterly check': ('jobs', '  cadence: Periodic (Monthly)', '  cadence: Periodic (Quarterly)', 'runs monthly'),
    'copy jobs left unchecked': ('jobs', '  kinds: [agent-windows, agent-linux, file, file-linux, backup-copy]', '  kinds: [agent-windows, agent-linux, file, file-linux]', 'leaves out Veeam job kinds'),
    'a job outside Veeam with no verification': ('jobs', "    confluence-shared-home: The run summary's", "    other-job: The run summary's", 'names no way its copies are verified'),
    'a role that never builds the check': ('role', '$check = New-VBRHealthCheckOptions @opts', '$check = $null', 'does not apply New-VBRHealthCheckOptions'),
    'a role that skips copy jobs': ('role', 'Set-VBRBackupCopyJob -Job $j -HealthCheckOptions $check', 'Set-VBRBackupCopyJob -Job $j', 'Set-VBRBackupCopyJob -Job $j -HealthCheckOptions'),
    'no detection for a failed check': ('detections', '  - name: Backup health check failed', '  - name: Backup health check noted', 'no detection raises a failed health check'),
    'a failure sent to a shared queue': ('detections', '    severity: high\n    queue: owner\n    security_domain: audit\n    schedule: "0 * * * *"',
                                         '    severity: high\n    queue: security-team-triage\n    security_domain: audit\n    schedule: "0 * * * *"', "must go to the job's owner"),
    'a failure that never escalates': ('detections', '"Backup job running slow", "Backup health check failed")', '"Backup job running slow")', 'does not escalate'),
    'a plan that omits the check': ('cp', "Veeam's full health check rereads", "Veeam's full verification rereads", 'does not state the monthly health check'),
}
check = os.path.join(HERE, 'check_verification.py')
failed = []
for name, (which, old, new, expect) in CASES.items():
    assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches its file'
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        paths = {k: os.path.join(tmp, os.path.basename(p)) for k, p in FILES.items()}
        for key, path in paths.items():
            open(path, 'w', encoding='utf-8').write(ORIG[key].replace(old, new) if key == which else ORIG[key])
        env = dict(os.environ, **{v: paths[k] for k, v in ENV.items()})
        r = subprocess.run([sys.executable, check, paths['jobs']], capture_output=True, text=True, env=env)
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check or failed for another reason')
print(f'{len(CASES)} broken cases rejected, each for its own reason')
