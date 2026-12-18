"""Check KESTREL's configuration monitoring register. DI-4.3.1 to DI-4.6.2.

The rules:
  (1) Every class of managed service in the platform baselines is watched by exactly one
      monitor: compute, storage, or platform. Storage watches the classes the storage
      baselines extend, and leaves encryption to the KMP.
  (2) Every area a monitor watches is held by a policy the job can read, or names what
      catches a live departure instead, and nothing is listed that needs no entry.
  (3) Every reader a monitor names exists, each query file exists, and each compute
      class names a baseline that exists in this repository.
  (4) Every detection a monitor names exists, reads the job's results or the cluster
      runtime logs, and the stale-job detection exists. The Splunk source reads the file
      the playbook writes, under the register's sourcetype.
  (5) Each severity routes to a queue that exists, a critical or high one reaches the
      Security Team at once, and the deadlines match CMP Section 6's table.
  (6) The services monitor holds hosts to the service restriction policy, and its
      high-risk classes exist in the segment plan.
  (7) The prompt logging property is the one the AI services baseline's exemption is
      verified by.
  (8) Every monitor appears on one dashboard, shown to the Platform Team, the Security
      Team, the PMO ISSE, and the CSSP.
  (9) CMP Sections 4 and 6 name this register.

Run from the repository root: python infra/drift/check.py [monitoring.yaml]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'monitoring.yaml'), encoding='utf-8'))
load = lambda *p: yaml.safe_load(open(os.path.join(INFRA, *p), encoding='utf-8'))
platform = {b['class']: b for b in load('policy', 'azure', 'platform-baselines.yaml')['baselines']}
storage = load('storage', 'baselines.yaml')
segments = load('network', 'segments.yaml')
routing = load('splunk', 'routing.yaml')
sources = load('splunk', 'sources.yaml')['sources']
cmp_text = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read()
AREAS = ['network', 'authentication', 'encryption', 'logging']
CATCHERS = {'plan', 'defender'}
errors = []
mons = reg.get('monitors') or {}

# (1) Every class watched once.
owner = {}
for name, m in mons.items():
    for c in m.get('classes', []):
        cid = c['id'] if isinstance(c, dict) else c
        if cid in owner:
            errors.append(f'{cid}: watched by both {owner[cid]} and {name}')
        owner[cid] = name
for cls in sorted(set(platform) - set(owner)):
    errors.append(f'{cls}: a platform baseline class no monitor watches')
want = {storage['cloud_storage']['platform_class'], *storage['cloud_databases']['platform_classes']}
got = {c for c in mons.get('storage', {}).get('classes', [])}
if got != want:
    errors.append(f'storage: must watch the classes the storage baselines extend, {sorted(want)}, not {sorted(got)}')
if 'encryption' in mons.get('storage', {}).get('areas', []):
    errors.append('storage: encryption belongs to the KMP and DA-1, not this monitor')

# (2) Each watched area is readable or names its catcher.
needed = set()
for name, m in mons.items():
    for c in m.get('classes', []):
        cid = c['id'] if isinstance(c, dict) else c
        if cid not in platform:
            continue
        for area in m.get('areas', AREAS):
            if not (platform[cid].get(area) or {}).get('policies'):
                needed.add(f'{cid}.{area}')
nbp = reg.get('not_by_policy') or {}
for k in sorted(needed - set(nbp)):
    errors.append(f'{k}: held by a mechanism no policy state shows, so it must name what catches a departure')
for k in sorted(set(nbp) - needed):
    errors.append(f'{k}: listed as not held by policy, but it is either held by one or not watched')
for k, v in nbp.items():
    if not v or set(v) - CATCHERS:
        errors.append(f'{k}: must name its catchers from {sorted(CATCHERS)}')

# (3) Readers, queries, and compute baselines.
readers = reg.get('readers') or {}
for rid, r in readers.items():
    if r.get('query') and not os.path.isfile(os.path.join(ROOT, r['query'])):
        errors.append(f"reader {rid}: query {r['query']} does not exist")
for name, m in mons.items():
    named = set(m.get('readers', [])) | {x for c in m.get('classes', []) if isinstance(c, dict) for x in c.get('readers', [])}
    for x in sorted(named - set(readers)):
        errors.append(f'{name}: names reader {x}, which is not in readers')
    for c in m.get('classes', []):
        if isinstance(c, dict) and not os.path.exists(os.path.join(ROOT, c.get('baseline', ''))):
            errors.append(f"{name}: class {c['id']}'s baseline {c.get('baseline')} does not exist")

# (4) Detections and the Splunk source.
job = reg.get('job') or {}
dets = {}
for path in glob.glob(os.path.join(INFRA, 'splunk', 'detections', '*.yaml')):
    for d in yaml.safe_load(open(path, encoding='utf-8'))['detections']:
        dets[d['name']] = d
reads = (f'sourcetype="{job.get("sourcetype")}"', 'PodNamespace="kube-bench"', 'PodNamespace="gatekeeper-system"')
for name, m in mons.items():
    if not m.get('detections'):
        errors.append(f'{name}: names no detection')
    for d in m.get('detections', []):
        if d not in dets:
            errors.append(f'{name}: detection {d!r} does not exist')
        elif not any(x in dets[d]['search'] for x in reads):
            errors.append(f'{name}: detection {d!r} reads neither the drift results nor the cluster runtime logs')
if job.get('stale_detection') not in dets:
    errors.append('the job needs a detection that fires when it stops writing results')
src = [x for x in sources if any(job.get('result_file', '?') in k for k in ((x.get('forward') or {}).get('inputs') or {}))]
if not src or job.get('sourcetype') not in str(src[0]['parser'].get('sourcetype')):
    errors.append("no Splunk source reads the job's result file under its sourcetype")
book = os.path.join(ROOT, job.get('playbook', ''))
if not os.path.isfile(book) or job.get('result_file', '?') not in open(book, encoding='utf-8').read() or 'drift.py' not in open(book, encoding='utf-8').read():
    errors.append('the playbook must run drift.py and write the result file the source reads')

# (5) Severities, queues, and deadlines.
sev = reg.get('severities') or {}
if set(sev) != {'critical', 'high', 'medium', 'low'}:
    errors.append('severities: must rate critical, high, medium, and low')
for s, v in sev.items():
    if v.get('queue') not in routing['queues']:
        errors.append(f"severity {s}: queue {v.get('queue')} is not a queue in routing.yaml")
    if s in ('critical', 'high') and not v.get('security_team_at_once'):
        errors.append(f'severity {s}: must reach the Security Team at once')
sec6 = cmp_text.split('## 6.')[1].split('## 7.')[0] if '## 6.' in cmp_text else ''
for s, words in (('high', 'within 24 hours'), ('medium', 'within 7 days'), ('low', 'within 30 days')):
    hours = {'within 24 hours': 24, 'within 7 days': 168, 'within 30 days': 720}[words]
    if sev.get(s, {}).get('fix_within_hours') != hours or words not in sec6:
        errors.append(f'severity {s}: its deadline must be {words}, as CMP Section 6 sets')
if [r['severity'] for r in reg.get('severity_rules', [])][:1] != ['critical']:
    errors.append('severity_rules: the critical rule must come first, since the first match wins')

# (6) Services.
svc = mons.get('services', {})
if svc.get('baseline') != 'infra/network/service-restriction.yaml':
    errors.append('services: must hold hosts to the service restriction policy')
for k in reg.get('high_risk_classes', []):
    if k not in segments['high_risk_classes']:
        errors.append(f'high_risk_classes: {k} is not a class in the segment plan')

# (7) Prompt logging.
ex = (platform.get('ai-services') or {}).get('exemption', {})
props = mons.get('platform', {}).get('properties', [])
if not any(p.get('class') == 'ai-services' and p.get('capability', '?') in ex.get('verified_by', '') and p.get('expected') == 'false' for p in props):
    errors.append("platform: must check the capability the AI services exemption is verified by, reading false")

# (8) Dashboards.
dash = reg.get('dashboards') or {}
shown = [m for k, v in dash.items() if k != 'audience' for m in v.get('monitors', [])]
for name, m in mons.items():
    if shown.count(name) != 1 or m.get('dashboard') not in dash or name not in dash[m['dashboard']].get('monitors', []):
        errors.append(f'{name}: must appear on exactly one dashboard, the one it names')
if not {'Platform Team', 'Security Team', 'PMO ISSE', 'CSSP'} <= set(dash.get('audience', [])):
    errors.append('dashboards: must be shown to the Platform Team, the Security Team, the PMO ISSE, and the CSSP')

# (9) The CMP.
sec4 = cmp_text.split('## 4.')[1].split('## 5.')[0] if '## 4.' in cmp_text else ''
for label, sec in (('Section 4', sec4), ('Section 6', sec6)):
    if 'infra/drift/monitoring.yaml' not in sec:
        errors.append(f'CMP {label}: must name infra/drift/monitoring.yaml')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(mons)} monitors watch {len(owner)} classes through {len(readers)} readers, "
      f"with {len({d for m in mons.values() for d in m['detections']})} detections and {len(dash) - 1} dashboards")
