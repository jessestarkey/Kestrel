"""Check the decommissioning procedure and the orphaned resource rules. DI-2.3.1 and DI-2.3.2.

The rules:
  (1) Every component class names how it is retired, sanitized, and proven, and an owner.
      Each media type it names is one Media Protection Procedures Section 3 sanitizes,
      and every media type there belongs to some component, so no media is left without
      a retirement path.
  (2) A cloud resource's key retention matches the vault module's soft delete retention,
      with purge protection on.
  (3) Every register reclaim names exists, and the record carries a residue check and a
      sanitization certificate.
  (4) The orphan rules give an idle window, a claim window shorter than it, and a claim
      limit. Every exempt type is a lowercase resource type that carries no activity of
      its own, never a compute, storage, database, or AI resource.
  (5) The orphan job's playbook runs orphans.py with both queries, a Splunk source reads
      its result file under its sourcetype, and detections raise an overdue orphan and a
      missed run.
  (6) CMP Section 3 names both registers and states their idle and claim windows.

Run from the repository root: python infra/inventory/check_decommissioning.py [decommissioning.yaml [orphans.yaml]]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None, None]
dec = yaml.safe_load(open(args[0] or os.path.join(HERE, 'decommissioning.yaml'), encoding='utf-8'))
orp = yaml.safe_load(open(args[1] or os.path.join(HERE, 'orphans.yaml'), encoding='utf-8'))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
media = {t['id'] for t in yaml.safe_load(read('tools', 'media', 'media.yaml'))['sanitization']['types']}
errors = []
NOT_EXEMPT = re.compile(r'compute/virtualmachines|storage|sql|dbfor|cognitiveservices|machinelearning|keyvault|containerservice|web/sites')

# (1) Components.
comps = {c['id']: c for c in dec.get('components') or []}
for cid, c in comps.items():
    for f in ('what', 'owner', 'retire_by', 'sanitize', 'proof'):
        if not str(c.get(f) or '').strip():
            errors.append(f'{cid}: needs {f}')
    for m in c.get('media') or []:
        if m not in media:
            errors.append(f'{cid}: media {m} is not a type Media Protection Procedures Section 3 sanitizes')
for m in sorted(media - {m for c in comps.values() for m in c.get('media') or []}):
    errors.append(f'{m}: a media type no component retires')
if 'cloud-resource' not in comps:
    errors.append('cloud-resource: every cloud resource retires through OpenTofu, so the class is required')

# (2) Key retention.
kv = read('infra', 'landing-zone', 'modules', 'key-vault', 'main.tf')
days = re.search(r'soft_delete_retention_days\s*=\s*(\d+)', kv)
if not days or comps.get('cloud-resource', {}).get('key_retention_days') != int(days.group(1)) or not re.search(r'purge_protection_enabled\s*=\s*true', kv):
    errors.append("cloud-resource: key_retention_days must match the vault module's soft delete retention, with purge protection on")

# (3) Reclaim and the record.
for r in dec.get('reclaim') or []:
    for f in r.get('registers') or []:
        if not os.path.isfile(os.path.join(ROOT, f)):
            errors.append(f"reclaim {r.get('what')}: register {f} does not exist")
for g in dec.get('values_files') or []:
    if not glob.glob(os.path.join(ROOT, g)):
        errors.append(f'values_files: {g} matches nothing')
fields = (dec.get('record') or {}).get('fields') or []
for f in ('residue check', 'sanitization certificate', 'approver'):
    if f not in fields:
        errors.append(f'record: must carry the {f}')

# (4) Orphan rules.
if not (isinstance(orp.get('idle_days'), int) and isinstance(orp.get('claim_days'), int) and 0 < orp['claim_days'] < orp['idle_days']):
    errors.append('orphans: the claim window must be shorter than the idle window')
if not isinstance(orp.get('claim_max_days'), int) or orp['claim_max_days'] > 365:
    errors.append('orphans: a claim must lapse within a year')
if set(orp.get('reasons') or {}) != {'unowned', 'unrecorded', 'idle'}:
    errors.append('orphans: the reasons are unowned, unrecorded, and idle')
for t in orp.get('idle_exempt_types') or []:
    if t != t.lower() or '/' not in t or NOT_EXEMPT.search(t):
        errors.append(f'idle_exempt_types: {t} is not a resource type that carries no activity of its own')

# (5) The job, Splunk, and detections.
job = orp.get('job') or {}
book = os.path.join(ROOT, job.get('playbook', 'missing'))
text = open(book, encoding='utf-8').read() if os.path.isfile(book) else ''
for need in ('orphans.py', job.get('result_file', '?'), os.path.basename(job.get('activity_query', '?')), os.path.basename(job.get('discovery_query', '?'))):
    if need not in text:
        errors.append(f'the playbook must use {need}')
for q in ('activity_query', 'discovery_query'):
    if not os.path.isfile(os.path.join(ROOT, job.get(q, 'missing'))):
        errors.append(f'{q}: {job.get(q)} does not exist')
src = [s for s in yaml.safe_load(read('infra', 'splunk', 'sources.yaml'))['sources']
       if any(job.get('result_file', '?') in k for k in ((s.get('forward') or {}).get('inputs') or {}))]
if not src or src[0]['parser'].get('sourcetype') != job.get('sourcetype'):
    errors.append("no Splunk source reads the job's result file under its sourcetype")
dets = [d for p in glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'detections', '*.yaml')) for d in yaml.safe_load(open(p, encoding='utf-8'))['detections']]
mine = [d for d in dets if f'sourcetype="{job.get("sourcetype")}"' in d['search']]
if not any('status=overdue' in d['search'] for d in mine):
    errors.append('a detection must raise an orphan past its claim window')
if not any('kind=run' in d['search'] for d in mine):
    errors.append('a detection must raise a missed run')

# (6) The CMP.
cmp_text = read('tools', 'github', 'wiki', 'Configuration-Management-Plan.md')
sec3 = cmp_text.split('## 3.')[1].split('## 4.')[0] if '## 3.' in cmp_text else ''
for need in ('infra/inventory/decommissioning.yaml', 'infra/inventory/orphans.yaml', f"idle for {orp.get('idle_days')} days", f"{orp.get('claim_days')} days to claim"):
    if need not in sec3:
        errors.append(f'CMP Section 3 must name {need}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(comps)} component classes retire every media type, reclaim checks {sum(len(r['registers']) for r in dec['reclaim'])} registers, "
      f"and orphans are idle after {orp['idle_days']} days with {orp['claim_days']} to claim")
