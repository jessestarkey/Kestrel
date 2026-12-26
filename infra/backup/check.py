"""Check KESTREL's backup coverage baseline. RC-1.1.1.

The rules:
  (1) Every resource type the OpenTofu creates is covered by a system, rebuilt from
      code, or held as logs, and each type is listed once.
  (2) Every data center and alternate site segment is covered by a system or by
      another entry, and every segment a system names exists.
  (3) Every system carries a recovery objective and states why, and its objective is
      never slower than its landing zone segment's.
  (4) Every system's frequency is one the baseline defines, and runs at least as
      often as its objective's recovery point in the business impact analysis.
  (5) HSM key material never goes into Veeam, and the PKI entry names where it goes.
  (6) Every status is in-place, planned, or gap. A gap has an owner, a disposition of
      protect, accept, or retire, and a due date not yet passed. An in-place entry the
      code can show names the setting, and the file holds it.
  (7) The Contingency Plan's Section 1 points to this baseline.
  (8) policies.yaml has one policy per recovery objective, and each matches the
      Contingency Plan's Section 4 table in schedule and in copies kept. Each policy's
      immutable period covers its retention.
  (9) Every job in jobs.yaml protects a system in the baseline, runs at least as often
      as its system's policy, and names an inventory group, repository, or manifest
      that exists. A Kubernetes job's schedule in its manifest matches. A job on the HSM
      clients excludes the nShield key files, and a copy job copies only jobs that exist.
      A Kubernetes job posts each run's summary to Splunk under its own name, reading its
      collector token under its own identity and only the secrets that identity holds.
      RC-1.6.1. A service job, which a service runs with its own backup tooling, names a
      settings file for that job that runs at least as often, takes the same full
      backup, and names the same store and report. Its settings
      capture data and configuration and name a runbook, and its identity may write to
      its store's container. SAR-2030-004.

Run from the repository root: python infra/backup/check.py [baseline]
"""
import datetime, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INFRA = os.path.join(ROOT, 'infra')
base = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'coverage.yaml'), encoding='utf-8'))
bia = yaml.safe_load(open(os.path.join(INFRA, 'inventory', 'business-impact.yaml'), encoding='utf-8'))
fw = yaml.safe_load(open(os.path.join(INFRA, 'inventory', 'tagging.yaml'), encoding='utf-8'))
segments = yaml.safe_load(open(os.path.join(INFRA, 'network', 'segments.yaml'), encoding='utf-8'))['segments']
# The test points BACKUP_CP at an edited copy of the Contingency Plan.
cp = open(os.environ.get('BACKUP_CP') or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read()
policies = yaml.safe_load(open(os.environ.get('BACKUP_POLICIES') or os.path.join(HERE, 'policies.yaml'), encoding='utf-8'))
jobs = yaml.safe_load(open(os.environ.get('BACKUP_JOBS') or os.path.join(HERE, 'jobs.yaml'), encoding='utf-8'))
inventory = yaml.safe_load(open(os.path.join(INFRA, 'ansible', 'inventories', 'datacenter', 'hosts.yml'), encoding='utf-8'))
workloads = yaml.safe_load(open(os.path.join(INFRA, 'identity', 'workloads.yaml'), encoding='utf-8'))
today = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
# The objectives in the tagging framework's order, fastest first.
ORDER = {k: i for i, k in enumerate(fw['tags']['recovery-objective']['allowed'])}
FLEET = 'Fleet operating sites'
errors = []
systems = base.get('systems') or []

# (1) Resource types.
created = set()
for f in glob.glob(os.path.join(INFRA, '**', '*.tf'), recursive=True):
    if '.terraform' not in f:
        created |= set(re.findall(r'^resource "(azurerm_[a-z0-9_]+)"', open(f, encoding='utf-8').read(), re.M))
listed = {}
for where, types in [(s['name'], s.get('resource_types') or []) for s in systems] + \
                    [('rebuilt from code', base.get('rebuilt_from_code') or []), ('logs', base.get('logs') or [])]:
    for t in types:
        if t in listed:
            errors.append(f'{t}: listed under both {listed[t]} and {where}')
        listed[t] = where
for t in sorted(created - set(listed)):
    errors.append(f'{t}: the OpenTofu creates it, but no system covers it and it is not rebuilt from code or logs')
for t in sorted(set(listed) - created):
    errors.append(f'{t}: listed under {listed[t]}, but the OpenTofu creates no such resource')

# (2) Segments.
site = {s['id'] for s in segments}
zones = set(fw['segment_recovery'])
named = set()
for s in systems:
    for seg in [x.strip() for x in str(s.get('segment', '')).split(',')]:
        if seg not in site | zones | {FLEET}:
            errors.append(f"{s['name']}: segment {seg!r} is not a landing zone, data center, or alternate site segment")
        named.add(seg)
covered = named | set(base.get('covered_elsewhere') or {})
for seg in sorted(site - covered):
    errors.append(f'{seg}: no system covers it, and no entry says what covers it')
for seg in sorted(set(base.get('covered_elsewhere') or {}) - site):
    errors.append(f'{seg}: covered_elsewhere names a segment that does not exist')

# (3) Recovery objectives.
for s in systems:
    objective = s.get('recovery_objective')
    if objective not in ORDER:
        errors.append(f"{s['name']}: recovery objective {objective!r} is not one the tagging framework allows")
        continue
    if not str(s.get('why_objective') or '').strip():
        errors.append(f"{s['name']}: states no reason for its recovery objective")
    for seg in [x.strip() for x in str(s.get('segment', '')).split(',')]:
        floor = fw['segment_recovery'].get(seg)
        if floor and ORDER[objective] > ORDER[floor]:
            errors.append(f"{s['name']}: has objective {objective}, slower than its segment {seg}, which has {floor}")

# (4) Frequencies.
freq = base.get('frequencies') or {}
for s in systems:
    got = freq.get(s.get('frequency'))
    rpo = bia['objectives'].get(s.get('recovery_objective'), {}).get('rpo')
    if got is None:
        errors.append(f"{s['name']}: frequency {s.get('frequency')!r} is not one the baseline defines")
    elif rpo is not None and got > rpo:
        errors.append(f"{s['name']}: backed up {s['frequency']}, which cannot meet its objective's {rpo}-minute recovery point")
    if s.get('full') is not None and s['full'] not in freq:
        errors.append(f"{s['name']}: full backup {s['full']!r} is not a frequency the baseline defines")

# (5) HSM keys.
for s in systems:
    if 'HSM' in s['name'] and 'nShield' not in str(s.get('hsm_keys', '')):
        errors.append(f"{s['name']}: names no standby nShield for the HSM key material")
    m = str(s.get('mechanism', ''))
    for sentence in re.split(r'(?<=\.)\s+', m):
        if re.search(r'\bkey material\b|\bHSM key', sentence) and 'Veeam' in sentence and 'never into Veeam' not in sentence:
            errors.append(f"{s['name']}: sends HSM key material to Veeam")

# (6) Status.
for s in systems:
    st = s.get('status')
    if st not in ('in-place', 'planned', 'gap'):
        errors.append(f"{s['name']}: status {st!r} is not in-place, planned, or gap")
    if st == 'gap':
        g = s.get('gap') or {}
        if not g.get('owner') or g.get('disposition') not in ('protect', 'accept', 'retire') or not g.get('due'):
            errors.append(f"{s['name']}: a gap needs an owner, a disposition of protect, accept, or retire, and a due date")
        elif datetime.date.fromisoformat(str(g['due'])) < today:
            errors.append(f"{s['name']}: its gap was due {g['due']} and is still open")
    elif s.get('gap'):
        errors.append(f"{s['name']}: carries a gap but its status is {st}")
    v = s.get('verify')
    if v:
        path = os.path.join(ROOT, v['file'])
        text = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
        for h in v.get('has') or []:
            if h not in text:
                errors.append(f"{s['name']}: claims in-place, but {v['file']} does not hold {h!r}")
        if st != 'in-place':
            errors.append(f"{s['name']}: names a setting to verify but is not in-place")

# (8) Policies.
pol = policies.get('policies') or {}
if set(pol) != set(ORDER):
    errors.append(f'policies.yaml: has policies {sorted(pol)}, but the objectives are {sorted(ORDER)}')
sec4 = re.search(r'^## 4\. Backup Policy.*?(?=^## )', cp, re.M | re.S)
rows = dict(re.findall(r'^\| `([0-9a-z]+)` \| (.*?) \|$', sec4.group(0) if sec4 else '', re.M))
DAYS = {'daily': 1, 'weekly': 7, 'monthly': 31}
for obj, p in pol.items():
    row = rows.get(obj)
    if not row:
        errors.append(f"{obj}: the Contingency Plan's Section 4 table has no row for it")
        continue
    sched, kept = row.split(' | ', 1)
    if sched != p.get('schedule'):
        errors.append(f"{obj}: its schedule differs from the Contingency Plan's Section 4 table")
    for unit, n in (p.get('retention') or {}).items():
        if f'{n} {unit} copies' not in kept:
            errors.append(f"{obj}: keeps {n} {unit} copies, which the Contingency Plan's Section 4 table does not state")
    longest = max([n * DAYS[u] for u, n in (p.get('retention') or {}).items()] or [0])
    if p.get('immutable_days', 0) < min(longest, 365):
        errors.append(f'{obj}: its immutable copy is locked {p.get("immutable_days")} days, shorter than its retention')

# (9) Jobs.
def cron_minutes(s):
    """A service job's incremental interval in minutes and its full backup's period."""
    every = s.get('incremental_minutes')
    m = re.fullmatch(r'\*/(\d+) \* \* \* \*', str(s.get('incremental', '')))
    if every is None and m:
        every = int(m.group(1))
    f = str(s.get('full', ''))
    if re.fullmatch(r'\d+ \d+ \* \* \*', f):
        f = 'daily'
    elif re.fullmatch(r'\d+ \d+ \* \* \d', f):
        f = 'weekly'
    return every, f


by_name = {s['name']: s for s in systems}
groups = set()
def walk(node):
    for k, v in (node or {}).items():
        groups.add(k)
        if isinstance(v, dict):
            walk(v.get('children'))
walk(inventory)
repos = (jobs.get('veeam') or {}).get('repositories') or {}
ids = {j['id'] for j in jobs.get('jobs') or []}
for j in jobs.get('jobs') or []:
    sys_ = by_name.get(j.get('system'))
    if not sys_:
        errors.append(f"job {j['id']}: protects {j.get('system')!r}, which is not a system in the baseline")
        continue
    p = pol.get(sys_['recovery_objective'], {})
    if j.get('schedule_minutes', 10**9) > p.get('schedule_minutes', 0):
        errors.append(f"job {j['id']}: runs every {j.get('schedule_minutes')} minutes, slower than the {sys_['recovery_objective']} policy's {p.get('schedule_minutes')}")
    if j.get('full') != p.get('full'):
        errors.append(f"job {j['id']}: takes a {j.get('full')} full backup, but the {sys_['recovery_objective']} policy takes a {p.get('full')} one")
    if j['platform'] == 'veeam':
        if j.get('group') not in groups:
            errors.append(f"job {j['id']}: targets inventory group {j.get('group')!r}, which does not exist")
        for r in [j.get('repository')] + (j.get('targets') or []):
            if r and r not in repos:
                errors.append(f"job {j['id']}: names repository {r!r}, which jobs.yaml does not define")
        for src in j.get('sources') or []:
            if src not in ids:
                errors.append(f"job {j['id']}: copies job {src!r}, which does not exist")
        if j.get('group') == 'hsm_clients' and not any('nCipher' in x for x in j.get('exclude') or []):
            errors.append(f"job {j['id']}: backs up the HSM clients without excluding the nShield key files")
    elif j['platform'] == 'kubernetes':
        path = os.path.join(ROOT, j.get('manifest', ''))
        text = open(path, encoding='utf-8').read() if os.path.isfile(path) else ''
        m = re.search(r'^\s*schedule: "\*/(\d+) \* \* \* \*"', text, re.M)
        if not m:
            errors.append(f"job {j['id']}: its manifest {j.get('manifest')} holds no CronJob schedule")
        elif int(m.group(1)) != j.get('schedule_minutes'):
            errors.append(f"job {j['id']}: its manifest runs every {m.group(1)} minutes, not {j.get('schedule_minutes')}")
        # Each run reports to Splunk under its own name, with a token only its identity reads. RC-1.6.1.
        if f'"job":"{j["id"]}"' not in text or 'sourcetype=kestrel:backup:run&index=backup' not in text:
            errors.append(f"job {j['id']}: its manifest does not post each run's summary to Splunk under its name")
        docs = [d for d in yaml.safe_load_all(text) if d] if text else []
        sa = next((d for d in docs if d['kind'] == 'ServiceAccount'), {})
        spc = next((d for d in docs if d['kind'] == 'SecretProviderClass'), {})
        ident = next((w for w in workloads['identities'] if w.get('service_account') == sa.get('metadata', {}).get('name')
                      and w.get('namespace') == sa.get('metadata', {}).get('namespace')), {})
        read = sorted(re.findall(r'objectName: (\S+)', spc.get('spec', {}).get('parameters', {}).get('objects', '')))
        if not spc or spc['spec']['parameters'].get('clientID') != sa.get('metadata', {}).get('annotations', {}).get('azure.workload.identity/client-id'):
            errors.append(f"job {j['id']}: its secret provider must use the job's own identity")
        if read != sorted(g['name'] for g in ident.get('vault_grants', [])):
            errors.append(f"job {j['id']}: its secret provider reads {read}, which differs from its identity's grants")
    elif j['platform'] == 'service':
        path = os.path.join(ROOT, j.get('settings', ''))
        svc = (yaml.safe_load(open(path, encoding='utf-8')) or {}) if j.get('settings') and os.path.isfile(path) else {}
        if not svc:
            errors.append(f"job {j['id']}: names no settings file that exists")
            continue
        if svc.get('job') != j['id']:
            errors.append(f"job {j['id']}: its settings file is for job {svc.get('job')!r}")
        every, full = cron_minutes((svc.get('schedule') or {}))
        if every is None or every > j.get('schedule_minutes', 0):
            errors.append(f"job {j['id']}: its settings run every {every} minutes, less often than its {j.get('schedule_minutes')}")
        if full != j.get('full'):
            errors.append(f"job {j['id']}: its settings take a {full} full backup, not {j.get('full')}")
        if not {'data', 'configuration'} <= set(svc.get('captures') or []) or not str(svc.get('runbook') or '').strip():
            errors.append(f"job {j['id']}: its settings must capture data and configuration and name the runbook")
        if svc.get('store') != j.get('store'):
            errors.append(f"job {j['id']}: its settings write to {svc.get('store')}, not its store {j.get('store')}")
        rep = svc.get('report') or {}
        if (rep.get('sourcetype'), rep.get('index'), rep.get('job')) != ('kestrel:backup:run', 'backup', j['id']):
            errors.append(f"job {j['id']}: its settings do not report each run to Splunk's backup index under its name")
        if (j.get('store') or {}).get('storage_account'):
            ident = next((w for w in workloads['identities'] if w.get('name') == j.get('identity')), {})
            if j.get('identity') != svc.get('identity') or j['store']['container'] not in (ident.get('backup_grants') or []):
                errors.append(f"job {j['id']}: its identity {j.get('identity')!r} may not write to container {j['store']['container']}")
    else:
        errors.append(f"job {j['id']}: platform {j.get('platform')!r} is not veeam, kubernetes, or service")

# (7) The Contingency Plan.
sec1 = re.search(r'^## 1\. Essential Functions.*?(?=^## )', cp, re.M | re.S)
if not sec1 or 'blob/main/infra/backup/coverage.yaml)' not in sec1.group(0):
    errors.append("the Contingency Plan's Section 1 does not point to the coverage baseline")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
count = {k: sum(1 for s in systems if s['status'] == k) for k in ('in-place', 'planned', 'gap')}
print(f"{len(systems)} systems in the coverage baseline ({count['in-place']} in place, {count['planned']} planned, "
      f"{count['gap']} gap), {len(created)} resource types and {len(site)} site segments accounted for, "
      f"each frequency meeting its objective's recovery point, and {len(jobs.get('jobs') or [])} jobs on {len(pol)} policies")
