"""Check KESTREL's storage and database baselines. DI-3.3.1 to DI-3.3.4.

The rules, from the SADD's design for DI-3.3:
  (1) Every cloud storage and database service the platform baselines' storage, sql, and
      postgresql classes cover is listed here, and each is reached only through a private
      endpoint in its own spoke, with no connection out of it.
  (2) Every Azure Policy definition named here exists and is one the matching platform
      baseline class names, so the two files cannot drift. Each cloud part blocks public
      access and sends access logs to Splunk through the security export.
  (3) The object store states each grid setting with its value and its reason, and covers
      TLS, the endpoints, legacy protocols, management interfaces, platform services,
      Object Lock, and audit.
  (4) Every data lake segment has exactly one zone. A zone admits its own mission team's
      workloads, the Data Team, the catalog's scan identity, and the backup service, and
      never the other payload vendor's team. The training zone's read of a mission
      zone is limited to a released prefix. Read-only principals hold only read access.
      The training zone's raw/ prefix is reached only by the person reviewers and by
      principals that only read (AI-2.3.2).
  (5) Every self-hosted database engine names a DISA STIG, its application record, and
      its accounts, grants, network, and audit settings, and an Ansible role it names
      exists.

Run from the repository root: python infra/storage/check.py [baselines.yaml]
"""
import os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
doc = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'baselines.yaml'), encoding='utf-8'))
platform = yaml.safe_load(open(os.path.join(INFRA, 'policy', 'azure', 'platform-baselines.yaml'), encoding='utf-8'))
services = {s['id']: s for s in yaml.safe_load(open(os.path.join(INFRA, 'network', 'service-integration.yaml'), encoding='utf-8'))['services']}
segments = yaml.safe_load(open(os.path.join(INFRA, 'network', 'segments.yaml'), encoding='utf-8'))['segments']
apps = yaml.safe_load(open(os.path.join(INFRA, 'inventory', 'hosting-baselines.yaml'), encoding='utf-8'))['third_party']
defs = {f[:-5] for f in os.listdir(os.path.join(INFRA, 'policy', 'azure', 'definitions'))}
classes = {b['class']: b for b in platform['baselines']}
errors = []


def class_policies(names):
    out = set()
    for n in names:
        for area in platform['areas'] + ['least_functionality']:
            out |= set((classes.get(n, {}).get(area) or {}).get('policies', []))
    return out


# (1) and (2) The cloud parts.
for part, names in (('cloud_storage', [doc['cloud_storage']['platform_class']]),
                    ('cloud_databases', doc['cloud_databases']['platform_classes'])):
    p = doc[part]
    want = {s for n in names for s in classes.get(n, {}).get('services', [])}
    if set(p['services']) != want:
        errors.append(f"{part}: lists {sorted(p['services'])}, but the platform baselines cover {sorted(want)}")
    for sid in p['services']:
        s = services.get(sid)
        if not s:
            errors.append(f'{part}: {sid} is not in service-integration.yaml')
        elif s['mode'] != 'private-endpoint' or s.get('subnet') != 'private-endpoints' or s.get('connections'):
            errors.append(f'{part}: {sid} must be reached only at a private endpoint in its own spoke, with no connection out')
    allowed = class_policies(names)
    for key in ('public_access', 'access_logging', 'authentication'):
        for d in (p.get(key) or {}).get('policies', []):
            if d not in defs:
                errors.append(f'{part}: {key} names {d}, which has no definition')
            elif d not in allowed:
                errors.append(f'{part}: {key} names {d}, which no platform baseline class of {names} holds')
    if not (p.get('public_access') or {}).get('policies'):
        errors.append(f'{part}: blocks no public access')
    if not p.get('private_network'):
        errors.append(f'{part}: states no private network rule')
    if (p.get('access_logging') or {}).get('reaches_splunk_through') not in services:
        errors.append(f'{part}: its access logs must reach Splunk through a registered export')

# (3) The grid's settings.
store = doc['on_premises_storage']
needed = {'TLS policy', 'Load balancer endpoints', 'Legacy protocols', 'Management interfaces',
          'Local accounts', 'Platform services', 'S3 Object Lock', 'Audit'}
seen = set()
for g in store['grid']:
    seen.add(g.get('setting'))
    if not g.get('value') or not g.get('why'):
        errors.append(f"grid: {g.get('setting')} needs its value and its reason")
for s in sorted(needed - seen):
    errors.append(f'grid: states nothing for {s}')

# (4) The zones.
lake = [s['id'] for s in segments if s['site'] == 'data_center'
        and any(k in s['id'] for k in ('data-lake', 'training-zone', 'shared-reports'))]
zones = store['zones']
for seg in sorted(set(lake) - {z['segment'] for z in zones}):
    errors.append(f'zones: {seg} has no bucket policy')
for z in zones:
    if z['segment'] not in lake:
        errors.append(f"zones: {z['segment']} is not a data lake segment")
    if sum(1 for y in zones if y['segment'] == z['segment']) > 1:
        errors.append(f"zones: {z['segment']} has more than one bucket")
    granted = {g['principal']: g for g in z['grants']}
    for need in ('data-team', 'catalog-scan', 'backup-service'):
        if need not in granted:
            errors.append(f"{z['bucket']}: does not admit {need}")
    for g in z['grants']:
        p = store['principals'].get(g['principal'])
        if not p:
            errors.append(f"{z['bucket']}: admits {g['principal']}, which is not a known principal")
            continue
        if g['access'] not in store['access']:
            errors.append(f"{z['bucket']}: grants {g['access']}, which is not an access level")
        elif p.get('read_only') and any(a not in store['access']['read'] for a in store['access'][g['access']]):
            errors.append(f"{z['bucket']}: {g['principal']} is read-only but is granted {g['access']}")
    if z.get('vendor'):
        own = 'mt1-workloads' if 'mt1' in z['segment'] else 'mt2-workloads'
        other = 'mt2-workloads' if own == 'mt1-workloads' else 'mt1-workloads'
        if own not in granted:
            errors.append(f"{z['bucket']}: does not admit its own team's workloads")
        if other in granted:
            errors.append(f"{z['bucket']}: admits the other payload vendor's team, which crosses the vendor split")
        t = granted.get('ml-training')
        if t and (t['access'] != 'released' or not t.get('prefix')):
            errors.append(f"{z['bucket']}: the training zone may read only a released prefix, under F18")
    # AI-2.3.2. Frames waiting for person review sit under the training zone's raw prefix.
    # Only the reviewers' principal and principals that only read may reach it, so no other
    # person sees an unreviewed frame. tools/privacy/training.py names the reviewers.
    if z['bucket'] == 'kestrel-ml-training':
        raw = [g for g in z['grants'] if g['principal'] == 'training-raw' and g.get('prefix') == 'raw/']
        if not raw:
            errors.append(f"{z['bucket']}: has no raw/ prefix for the person reviewers")
        for g in z['grants']:
            reaches = not g.get('prefix') or 'raw/'.startswith(g['prefix'])
            if reaches and g['principal'] != 'training-raw' and not store['principals'].get(g['principal'], {}).get('read_only'):
                errors.append(f"{z['bucket']}: {g['principal']} reaches raw/, where frames wait for person review")
if not os.path.exists(os.path.join(INFRA, 'ansible', os.path.basename(store['verified_by']))):
    errors.append(f"on_premises_storage: {store['verified_by']} does not exist")

# (5) The self-hosted databases.
for db in doc['on_premises_databases']:
    where = db.get('engine', '?')
    if not str(db.get('stig', '')).startswith('DISA '):
        errors.append(f'{where}: names no DISA STIG')
    if db.get('application') not in apps:
        errors.append(f"{where}: {db.get('application')} has no hosting baseline")
    for k in ('accounts', 'grants', 'network', 'audit'):
        if not db.get(k):
            errors.append(f'{where}: states nothing for {k}')
    if db.get('role') and not os.path.isdir(os.path.join(INFRA, db['role'].split('infra/', 1)[-1])):
        errors.append(f"{where}: {db['role']} does not exist")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Storage baselines: {len(doc['cloud_storage']['services'])} storage and {len(doc['cloud_databases']['services'])} database services private to their spokes, "
      f"{len(store['grid'])} grid settings, {len(zones)} zones with their bucket policies, and {len(doc['on_premises_databases'])} self-hosted database engines under DISA STIGs")
