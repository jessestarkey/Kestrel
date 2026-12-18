"""Check that every stored backup copy is verified for integrity each month. RC-1.6.3.

The rules:
  (1) jobs.yaml sets a monthly health check, and it covers every kind of Veeam job.
  (2) Every job outside Veeam names how its copies are verified, and the Confluence job
      stores each file's MD5 with its copy.
  (3) The veeam_jobs role builds the health check from jobs.yaml and applies it to every
      agent, file, and copy job.
  (4) A detection raises each failed check as a finding against the job's system, in its
      owner's queue at its objective's severity, and an unworked one escalates.
  (5) The Contingency Plan's Section 4 states the monthly check.

Run from the repository root: python infra/backup/check_verification.py [jobs.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
jobs = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'jobs.yaml'), encoding='utf-8'))
# The test points these at edited copies.
role = open(os.environ.get('BACKUP_JOBS_ROLE') or os.path.join(ROOT, 'infra', 'ansible', 'roles', 'veeam_jobs', 'tasks', 'main.yml'), encoding='utf-8').read()
det_text = open(os.environ.get('BACKUP_DETECTIONS') or os.path.join(ROOT, 'infra', 'splunk', 'detections', 'backup-health.yaml'), encoding='utf-8').read()
cp = open(os.environ.get('BACKUP_CP') or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read()
errors = []

# (1) The health check.
hc = jobs.get('health_check') or {}
if hc.get('cadence') != 'Periodic (Monthly)' or (hc.get('schedule') or {}).get('type') != 'Monthly':
    errors.append('the health check runs monthly, on a Periodic (Monthly) cadence')
kinds = {j.get('kind') for j in jobs.get('jobs') or [] if j['platform'] == 'veeam'}
if kinds - set(hc.get('kinds') or []):
    errors.append(f"the health check leaves out Veeam job kinds {sorted(kinds - set(hc.get('kinds') or []))}")

# (2) Copies outside Veeam.
outside = hc.get('outside_veeam') or {}
for j in jobs.get('jobs') or []:
    if j['platform'] != 'veeam' and not str(outside.get(j['id']) or '').strip():
        errors.append(f"job {j['id']}: is outside Veeam and names no way its copies are verified")
    if j['platform'] == 'kubernetes':
        path = os.path.join(ROOT, j.get('manifest', ''))
        text = open(path, encoding='utf-8').read() if os.path.isfile(path) else ''
        if '--put-md5' not in text:
            errors.append(f"job {j['id']}: its manifest does not store each file's MD5 with its copy")

# (3) The role.
for need in ('New-VBRHealthCheckOptions', 'Set-VBRComputerBackupJob -Job $j -HealthCheckOptions', 'Set-VBRBackupCopyJob -Job $j -HealthCheckOptions',
             'veeam_jobs.health_check.schedule.type'):
    if need not in role:
        errors.append(f'the veeam_jobs role does not apply {need}')

# (4) The detection.
dets = {d['name']: d for d in (yaml.safe_load(det_text) or {}).get('detections') or []}
d = dets.get('Backup health check failed')
if not d:
    errors.append('no detection raises a failed health check')
else:
    if d.get('queue') != 'owner' or 'lookup kestrel_backup_jobs' not in d['search'] or 'kestrel_queue=owner_queue' not in d['search']:
        errors.append("a failed health check must go to the job's owner, from the backup job list")
    if 'objective severity' not in d['search']:
        errors.append("a failed health check takes its severity from the job's objective")
esc = dets.get('Backup finding not picked up', {})
if '"Backup health check failed"' not in esc.get('search', ''):
    errors.append('an unworked health check finding does not escalate')

# (5) The plan.
sec4 = re.search(r'^## 4\. .*?(?=^## )', cp, re.M | re.S)
if not sec4 or 'full health check' not in sec4.group(0) or 'each month' not in sec4.group(0):
    errors.append("the Contingency Plan's Section 4 does not state the monthly health check")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Monthly health check on {len(kinds)} Veeam job kinds, {len(outside)} job outside Veeam verified its own way, "
      f"and each failure raised to its job's owner")
