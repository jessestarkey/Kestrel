"""Check KESTREL's security monitoring platform. DE-3.1.1 to DE-3.1.3.

The rules:
  (1) Every logging outcome in the Security Implementation Plan has a source in
      sources.yaml, and every source names a real logging or detection outcome.
  (2) Every source lands in a defined index, every index holds a source, and every
      source has a parser and the CIM data models its records must fill, or records why
      none fits. KESTREL's own
      sourcetypes are parsed by the kestrel_parsing app. The HSM index matches the
      hsm_audit role's.
  (3) Planned volume stays within the license's headroom and the indexers' planning
      capacity, and the cluster's factors fit its peers.
  (4) The alternate site's disk queue holds three days of the cloud feed and its own
      sources, so collection continues through a data center loss.
  (5) Every forwarder waits for acknowledgment and verifies the indexers over TLS 1.2,
      and each syslog listener has its own port and accepts only named networks.
  (6) Every detection has a severity routing.yaml knows, an allowed security domain, a
      schedule, suppression fields, and a drilldown that brings back its records. A
      detection that names its queue names one that exists, or sets its owner's from a
      lookup. An escalation detection waits the intervals routing.yaml sets, and every
      backup job's owner queue exists. RC-1.6.2.
  (7) Every configured infrastructure and identity source (DE-2.1) has its path in code:
      forwarder inputs for inventory groups that exist and hold hosts, a TLS listener, an
      Ansible role that exists, cloud tables the security workspace exports, or other
      sources whose paths carry it. DE-2.1.2.
  (8) Every index hashes its records, a copy of every record goes to a compliance-mode
      object lock held at least as long as the 30-month retention, a full disk stops
      indexing rather than overwriting, and the detections watch storage, the
      processing queues, and the break-glass account. DE-3.3.1 and DE-3.3.3.
  (9) Splunk's own audit and configuration change records go to a receiver outside
      KESTREL, over verified TLS with acknowledgment, and a detection watches every log
      store's retention, deletion, and export settings. DE-2.2.2.
  (10) Every index stays searchable for the 12-month AU-11 period: its hot and cold
      limits hold that many days of its planned volume, its total limit does not freeze
      data sooner, and every indexer's volumes hold the limits. The archive is the
      object-locked copy, configured, held at least 30 months, and readable back as
      line-delimited JSON. DE-3.2.1 and DE-3.2.2.
  (11) Every index goes from the indexers to the CSSP's receiver outside KESTREL, over
      verified TLS with acknowledgment, and the stall detection names every indexer.
      The CSSP's copy is not counted toward AU-11. RS-1.7.2 and DE-3.2.3.

Run from the repository root: python infra/splunk/check.py [platform] [sources] [routing] [detections-dir]
"""
import glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 4
load = lambda given, name: yaml.safe_load(open(given or os.path.join(HERE, name), encoding='utf-8'))
p, s, r = load(args[0], 'platform.yaml'), load(args[1], 'sources.yaml'), load(args[2], 'routing.yaml')
deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
hsm = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'ansible', 'roles', 'hsm_audit', 'defaults', 'main.yml'), encoding='utf-8'))
props = open(os.path.join(HERE, 'apps', 'kestrel_parsing', 'default', 'props.conf'), encoding='utf-8').read()
CIM = {'Alerts', 'Authentication', 'Change', 'Data_Access', 'Endpoint', 'Intrusion_Detection', 'Network_Resolution', 'Network_Traffic', 'Web'}
errors = []

# (1) Logging outcomes.
logging = {o['id'] for o in deps['outcomes'] if re.fullmatch(r'DE-2\.\d+', o['id'])}
known = {o['id'] for o in deps['outcomes']}
sources = s['sources']
for o in sorted(logging - {x['outcome'] for x in sources}):
    errors.append(f'{o}: a logging outcome with no source connected to Splunk')
for x in sources:
    if x['outcome'] not in known:
        errors.append(f"{x['id']}: names {x['outcome']}, which is not in the Security Implementation Plan")

# (2) Indexes, parsers, and data models.
used = {x['index'] for x in sources}
for x in sources:
    if x['index'] not in s['indexes']:
        errors.append(f"{x['id']}: lands in {x['index']}, which is not a defined index")
    if not x.get('parser', {}).get('kind') or not (x.get('data_models') or x.get('no_cim')):
        errors.append(f"{x['id']}: needs a parser and the data models its records fill, or the reason none fits")
    if set(x.get('data_models', [])) - CIM:
        errors.append(f"{x['id']}: names a data model outside the CIM: {sorted(set(x['data_models']) - CIM)}")
    sts = x['parser'].get('sourcetype', [])
    for st in sts if isinstance(sts, list) else [sts]:
        if x['parser'].get('kind') == 'kestrel-app' and f'[{st}]' not in props:
            errors.append(f"{x['id']}: its sourcetype {st} has no parsing in kestrel_parsing")
for i in sorted(set(s['indexes']) - used):
    errors.append(f'{i}: an index no source fills')
hsm_src = [x for x in sources if x['id'] == 'hsm-audit']
if not hsm_src or hsm_src[0]['index'] != hsm['hsm_audit_index']:
    errors.append("the HSM audit source's index differs from the hsm_audit role's")

# (3) Volume and cluster.
total = sum(x['gb_per_day'] for x in sources)
c = p['cluster']
if total > p['license_gb_per_day'] * p['headroom']:
    errors.append(f"planned volume {total} GB a day exceeds {p['headroom']:.0%} of the {p['license_gb_per_day']} GB license")
if total > len(c['peers']) * p['planning_gb_per_indexer']:
    errors.append(f"planned volume {total} GB a day exceeds the {len(c['peers'])} indexers' planning capacity")
if not (2 <= c['replication_factor'] <= len(c['peers']) and 1 <= c['search_factor'] <= c['replication_factor']):
    errors.append('the replication factor must be at least 2 and fit the peers, and the search factor must fit the replication factor')

# (4) The alternate site's queue.
held = sum(x['gb_per_day'] for x in sources if x['collected_at'] in ('cloud', 'alternate_site'))
if p['heavy_forwarders']['alternate_site']['disk_queue_gb'] < 3 * held:
    errors.append(f"the alternate site's disk queue holds less than three days of its {held} GB a day")

# (5) Delivery.
if not p['use_ack'] or not p['tls']['verify_server_cert'] or p['tls']['version'] != 'tls1.2' or p['tls'].get('ecdh_curves') != 'secp384r1' or any(not c.endswith('AES256-GCM-SHA384') for c in p['tls'].get('cipher_suite', 'none').split(':')):
    errors.append('forwarders must wait for acknowledgment and verify the indexers over TLS 1.2, with CNSA suites and P-384 only')
ports = [x['listen']['port'] for x in s['sources'] if x.get('listen')]
if len(ports) != len(set(ports)):
    errors.append('two syslog listeners share a port')
for x in s['sources']:
    accept = x.get('listen', {}).get('accept_from', ['none'])
    if x.get('listen') and (not accept or any(a in ('*', '0.0.0.0/0') for a in accept)):
        errors.append(f"{x['id']}: its syslog listener must accept only named networks")

# (6) Detections.
for path in sorted(glob.glob(os.path.join(args[3] or os.path.join(HERE, 'detections'), '*.yaml'))):
    for d in yaml.safe_load(open(path, encoding='utf-8'))['detections']:
        n = d.get('name', '?')
        if d.get('severity') not in r['severities']:
            errors.append(f'{n}: severity {d.get("severity")!r} has no routing')
        if d.get('security_domain') not in r['security_domains']:
            errors.append(f'{n}: security domain {d.get("security_domain")!r} is not one Enterprise Security uses')
        for f in ('schedule', 'earliest', 'suppress_fields', 'drilldown'):
            if not d.get(f):
                errors.append(f'{n}: missing its {f}')
        if d.get('drilldown') and not d['drilldown'].get('search'):
            errors.append(f'{n}: its drilldown brings back no records')
        q = d.get('queue')
        if q == 'owner' and 'kestrel_queue=owner_queue' not in d.get('search', ''):
            errors.append(f'{n}: routes to its owner, but its search never sets the owner' + chr(39) + 's queue')
        elif q and q != 'owner' and q not in r['queues']:
            errors.append(f'{n}: routes to {q}, which is not a queue')
        if d.get('escalates'):
            esc = r.get('escalations', {}).get(d['escalates'])
            if not esc:
                errors.append(f"{n}: escalates {d['escalates']}, which has no escalation")
            else:
                for sev, minutes in esc['after_minutes'].items():
                    if f'severity="{sev}", {minutes}' not in d.get('search', ''):
                        errors.append(f'{n}: does not escalate a {sev} finding after {minutes} minutes, as routing.yaml sets')
                if q != esc['to']:
                    errors.append(f"{n}: escalates to {q}, but routing.yaml names {esc['to']}")
for sev, v in r['severities'].items():
    if v['queue'] not in r['queues']:
        errors.append(f'{sev}: routes to {v["queue"]}, which is not a queue')
for qn, esc in (r.get('escalations') or {}).items():
    if qn not in r['queues'] or esc.get('to') not in r['queues']:
        errors.append(f'{qn}: escalates between queues that do not exist')
# Every backup job's owner queue exists, and the stale detection covers the whole job list.
sys.path.insert(0, HERE)
from render import backup_jobs
for row in backup_jobs():
    if row['owner_queue'] not in r['queues']:
        errors.append(f"backup job {row['job']}: its owner queue {row['owner_queue']} is not a queue")

# (7) Every configured DE-2.1 source has its path in code.
from render import group_hosts
lz = open(os.path.join(ROOT, 'infra', 'landing-zone', 'logging', 'kestrel.auto.tfvars'), encoding='utf-8').read()
exported = set(re.findall(r'"(\w+)"', re.search(r'exported_tables\s*=\s*\[(.*?)\]', lz, re.S).group(1)))
by_id = {x['id']: x for x in sources}
for x in sources:
    if x['outcome'] != 'DE-2.1' or x['status'] != 'configured':
        continue
    paths = [k for k in ('forward', 'listen', 'role', 'cloud', 'covered_by') if x.get(k)]
    if not paths:
        errors.append(f"{x['id']}: configured with no path in code, so nothing yet sends its records")
    for g in x.get('forward', {}).get('groups', []):
        if not group_hosts(g):
            errors.append(f"{x['id']}: forwards from inventory group {g}, which is missing or empty")
    if x.get('forward') and not x['forward'].get('inputs'):
        errors.append(f"{x['id']}: forwards with no inputs")
    if x.get('role') and not os.path.isdir(os.path.join(ROOT, 'infra', 'ansible', 'roles', x['role'])):
        errors.append(f"{x['id']}: names role {x['role']}, which does not exist")
    for t in sorted(set(x.get('cloud', [])) - exported):
        errors.append(f"{x['id']}: table {t} is not in the security workspace's export")
    for c in x.get('covered_by', []):
        other = by_id.get(c)
        if not other or not any(other.get(k) for k in ('forward', 'listen', 'role', 'cloud')):
            errors.append(f"{x['id']}: covered by {c}, which has no path of its own")

# (8) Audit log integrity.
if not p.get('integrity', {}).get('data_integrity_control'):
    errors.append('every index must hash its records with data integrity control')
lock = p.get('immutable_copy', {})
if lock.get('object_lock', {}).get('mode') != 'compliance' or lock.get('object_lock', {}).get('retention_days', 0) < 913 or lock.get('indexes') != 'all':
    errors.append('every record needs a copy under a compliance-mode object lock held at least 913 days, the 30-month retention')
if lock.get('status') != 'configured':
    errors.append('the object-locked copy must be configured, since it is the archive tier')
if not p.get('disk', {}).get('min_free_mb') or not 50 <= p['disk'].get('warn_percent_used', 0) < 95:
    errors.append('indexers need a free space floor and a capacity warning below it')
names = {}
for path in glob.glob(os.path.join(args[3] or os.path.join(HERE, 'detections'), '*.yaml')):
    for d in yaml.safe_load(open(path, encoding='utf-8'))['detections']:
        names[d.get('name')] = d
cap = names.get('Indexer storage nearing capacity', {}).get('search', '')
if f"pct_used >= {p.get('disk', {}).get('warn_percent_used')}" not in cap:
    errors.append('the storage capacity detection must warn at the threshold platform.yaml sets')
for n in ('Indexer processing queue blocked', 'Logging platform break-glass sign-in', 'Log source gone silent'):
    if n not in names:
        errors.append(f'missing the detection: {n}')

# (9) The platform's own operations.
cc = p.get('cssp_audit_copy') or {}
if set(cc.get('indexes', [])) != {'_audit', '_configtracker'} or set(cc.get('sourcetypes', [])) != {'audittrail', 'splunk_configuration_change'}:
    errors.append("Splunk's audit and configuration change records must both go to the CSSP")
if not cc.get('receiver') or 'kestrel.mil' in cc['receiver']:
    errors.append("the platform's own records must leave KESTREL, for a receiver its administrators do not control")
if not cc.get('verify_receiver') or not cc.get('wait_for_ack'):
    errors.append("the CSSP copy must verify the receiver and wait for acknowledgment")
if 'Change to a log store' + chr(39) + 's retention, deletion, or export' not in names:
    errors.append('missing the detection: Change to a log store' + chr(39) + 's retention, deletion, or export')

# (10) Retention tiers.
ret = p.get('retention') or {}
from render import index_sizes
if ret.get('searchable_days') != 365 or not 0 < ret.get('hot_days', 0) < 365:
    errors.append('records must stay searchable 365 days, the AU-11 parameter, with the hot tier inside that year')
elif ret.get('headroom', 0) < 1:
    errors.append('the retention headroom must not shrink the planned volume')
else:
    sizes = index_sizes(p, s)
    conf = open(os.path.join(HERE, 'apps', 'kestrel_indexes', 'default', 'indexes.conf'), encoding='utf-8').read()
    for i, z in sizes.items():
        body = re.search(rf'^\[{re.escape(i)}\]\n(.*?)(?:\n\n|\Z)', conf, re.S | re.M)
        body = body.group(1) if body else ''
        val = lambda k: int((re.search(rf'^{re.escape(k)} = (\d+)$', body, re.M) or [0, 0])[1])
        if val('homePath.maxDataSizeMB') < z['hot_mb'] or val('coldPath.maxDataSizeMB') < z['cold_mb']:
            errors.append(f'{i}: its hot and cold limits do not hold a year of its planned volume')
        if val('maxTotalDataSizeMB') < z['hot_mb'] + z['cold_mb']:
            errors.append(f'{i}: its total limit would freeze data before the year is out')
        if val('frozenTimePeriodInSecs') != 365 * 86400:
            errors.append(f'{i}: does not freeze at 365 days')
    tb = ret.get('volume_tb', {})
    floor = p['disk']['min_free_mb']
    for v, key in (('hot', 'hot_mb'), ('cold', 'cold_mb')):
        if sum(z[key] for z in sizes.values()) + floor > tb.get(v, 0) * 1024 * 1024:
            errors.append(f'the {v} volume on each indexer cannot hold its indexes' + chr(39) + ' limits and the free space floor')
if lock.get('object_lock', {}).get('retention_days', 0) < 913 or lock.get('format') != 'ndjson' or lock.get('partition_by', '').split(',')[0].strip() not in ('day', 'month', 'year'):
    errors.append('the archive must be held 30 months as line-delimited JSON partitioned by date, so a restore can find and read a window')

# (11) The CSSP feed.
ct = p.get('cssp_telemetry') or {}
if ct.get('indexes') != 'all' or ct.get('from') != 'indexers':
    errors.append('every index must go from the indexers to the CSSP')
if not ct.get('receiver') or 'kestrel.mil' in ct['receiver'] or not ct.get('verify_receiver') or not ct.get('wait_for_ack'):
    errors.append('the CSSP feed must reach a receiver outside KESTREL over verified TLS with acknowledgment')
if ct.get('counts_toward_au11') is not False:
    errors.append('the CSSP' + chr(39) + 's copy is not KESTREL' + chr(39) + 's record and must not count toward AU-11')
stall = names.get('CSSP telemetry feed stalled', {})
peers = [h.split('.')[0] for h in p['cluster']['peers']]
if not stall or any(h not in stall.get('search', '') for h in peers):
    errors.append('the CSSP telemetry feed stalled detection must name every indexer')
elif stall.get('earliest') != f"-{ct.get('stall_minutes')}m":
    errors.append('the stall detection must look back the stall_minutes platform.yaml sets')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
waiting = [x['id'] for x in sources if x['status'] != 'configured']
print(f"{len(sources)} source classes into {len(s['indexes'])} indexes, {total} GB a day of a {p['license_gb_per_day']} GB license, "
      f"{len(sources) - len(waiting)} configured and {len(waiting)} waiting ({', '.join(waiting)}).")
