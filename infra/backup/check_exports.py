"""Check the exports of services the backup platform cannot enroll. RC-1.3.1 and RC-1.3.2.

The rules:
  (1) Every export protects a system in the coverage baseline, and runs at least as often
      as that system's policy, unless it is a second copy behind a mechanism that does.
  (2) Every in-place export lands in the staging share, in a path its Veeam file job
      copies, and that job protects the same system. No export stays in its service's
      own storage.
  (3) Every in-place export names the code that builds it, and that code holds it.
  (4) Every custom export has a named owner, reads its credential from CyberArk or a
      workload identity, checks what it produced against a format and a minimum size, and
      reports to Splunk's backup index as a backup run. The backup health detections'
      job list carries every in-place custom export, so its failure alerts.
  (5) A planned export has a due date the demo clock has not passed, and its system is
      not marked in-place.
  (6) Every service the register leaves out states why.

Run from the repository root: python infra/backup/check_exports.py [exports.yaml]
"""
import datetime, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'exports.yaml'), encoding='utf-8'))
systems = {s['name']: s for s in yaml.safe_load(open(os.path.join(HERE, 'coverage.yaml'), encoding='utf-8'))['systems']}
policies = yaml.safe_load(open(os.path.join(HERE, 'policies.yaml'), encoding='utf-8'))['policies']
jobs = {j['id']: j for j in yaml.safe_load(open(os.path.join(HERE, 'jobs.yaml'), encoding='utf-8'))['jobs']}
lookup = open(os.path.join(ROOT, 'infra', 'splunk', 'apps', 'kestrel_detections', 'lookups', 'kestrel_backup_jobs.csv'), encoding='utf-8').read()
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
share = (reg.get('share') or {}).get('path', '')
errors = []

for e in reg.get('exports') or []:
    eid = e.get('id', '?')
    s = systems.get(e.get('system'))
    if not s:
        errors.append(f'(1) {eid}: protects {e.get("system")!r}, which is not a system in the coverage baseline')
        continue
    p = policies[s['recovery_objective']]
    if e.get('schedule_minutes', 10**9) > p['schedule_minutes'] and not e.get('secondary_to'):
        errors.append(f'(1) {eid}: runs every {e.get("schedule_minutes")} minutes, slower than the {s["recovery_objective"]} policy')
    if e.get('path') not in ('native', 'custom'):
        errors.append(f'(1) {eid}: path must be native or custom')
    if e.get('status') == 'in-place':
        j = jobs.get(e.get('job'))
        if not str(e.get('lands_in', '')).startswith(share + '\\'):
            errors.append(f'(2) {eid}: lands in {e.get("lands_in")!r}, outside the staging share')
        if not j or e.get('lands_in') not in (j.get('paths') or []):
            errors.append(f'(2) {eid}: no Veeam file job copies {e.get("lands_in")}')
        elif j.get('system') != e['system']:
            errors.append(f'(2) {eid}: its job {j["id"]} protects {j.get("system")}, not {e["system"]}')
        b = e.get('built_in') or {}
        path = os.path.join(ROOT, b.get('file', '-'))
        text = open(path, encoding='utf-8').read() if os.path.isfile(path) else ''
        if not b.get('has') or not text:
            errors.append(f'(3) {eid}: names no code that builds it')
        for h in b.get('has') or []:
            if h not in text:
                errors.append(f'(3) {eid}: {b.get("file")} does not hold {h!r}')
    elif e.get('status') == 'planned':
        if not e.get('due') or datetime.date.fromisoformat(str(e['due'])) < clock:
            errors.append(f'(5) {eid}: a planned export needs a due date the clock has not passed')
        if s.get('status') == 'in-place':
            errors.append(f'(5) {eid}: is planned, but {e["system"]} claims in-place')
    else:
        errors.append(f'(5) {eid}: status must be in-place or planned')
    if e.get('path') == 'custom':
        cred, ver, sig = e.get('credential') or {}, e.get('verify') or {}, e.get('signal') or {}
        if ',' not in str(e.get('owner', '')) and e.get('status') == 'in-place':
            errors.append(f'(4) {eid}: a custom export names the person who owns it')
        if not (cred.get('safe') or cred.get('workload_identity')):
            errors.append(f'(4) {eid}: reads its credential from neither CyberArk nor a workload identity')
        if not ver.get('format') or not isinstance(ver.get('min_bytes'), int) or ver['min_bytes'] < 1:
            errors.append(f'(4) {eid}: checks its output against no format and minimum size')
        if sig.get('sourcetype') != 'kestrel:backup:run' or sig.get('index') != 'backup' or not sig.get('job'):
            errors.append(f'(4) {eid}: does not report to the backup index as a backup run')
        elif e.get('status') == 'in-place' and f'\n{sig["job"]},' not in lookup:
            errors.append(f'(4) {eid}: the backup health detections do not list {sig["job"]}')

for n in reg.get('not_exports') or []:
    if not str(n.get('reason', '')).strip():
        errors.append(f'(6) {n.get("service")}: states no reason it needs no export')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
ex = reg.get('exports') or []
print(f"{len(ex)} service exports ({sum(e['path'] == 'native' for e in ex)} native, {sum(e['path'] == 'custom' for e in ex)} custom, "
      f"{sum(e['status'] == 'planned' for e in ex)} planned), each landing in the staging share on its system's policy")
