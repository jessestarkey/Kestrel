"""Check KESTREL's Splunk reports and dashboards, and the lookups the searches read.
NE-3.1.2, NE-3.5.1, NE-3.5.2, DE-2.7.4, and DE-2.7.5.

The rules:
  (1) Every report names its search, schedule, and window, and every dashboard has a
      unique id, a label, and panels that each name a title, a search, and a table,
      chart, or single value.
  (2) Every lookup a detection, report, or dashboard reads is defined in the detections
      or parsing app, or is a file a report writes with outputlookup. Every index they
      search is one sources.yaml defines.
  (3) The stitched session report joins the firewall traffic and URL logs, the sensors'
      connection records, the cloud flow analytics, and the resolvers' answers, keys
      translated addresses, and writes into a defined index.
  (4) The sinkhole the DNS detection watches is the one dns.yaml names.
  (5) The posture dashboard shows segmentation coverage, rule health, DoS floods, WAF
      blocks, and intrusion prevention. The flow dashboard shows top talkers, the
      volume baseline, first-seen conversations, and unexpected egress. The backup
      dashboard shows job success and copy age by objective, failed health checks, and
      open gaps. RC-1.6.4. The security operations dashboard shows ingestion health per
      source and volume against the plan, the finding queue by age, response times, and
      the improvement items. DE-3.1.5. The leadership posture dashboard shows the risk
      register, the POA&M, compliance status, open findings, the AI governance measures,
      and the steering committee's open items. GV-1.4.4. The identity posture dashboard
      shows dormant accounts against the AMP's thresholds from the last sign-in record,
      the orphaned and dormant accounts the hygiene job acted on, entitlement sprawl,
      access review completion, and duplicate identity reconciliation. ID-1.8.5. The
      risk posture dashboard shows the register by rating band and owner, the POA&M
      against its next milestone, and the threshold breaches with how each is held.
      RK-1.3.5.
  (6) A dashboard limited to readers names roles, and the backup and risk posture
      dashboards are limited.

Run from the repository root: python infra/splunk/check_views.py [reports-dir] [dashboards-dir] [detections-dir]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 3
REP = args[0] or os.path.join(HERE, 'reports')
DASH = args[1] or os.path.join(HERE, 'dashboards')
DET = args[2] or os.path.join(HERE, 'detections')
load = lambda p: yaml.safe_load(open(p, encoding='utf-8'))
errors = []

reports = [r for p in sorted(glob.glob(os.path.join(REP, '*.yaml'))) for r in load(p)['reports']]
dashboards = [load(p) for p in sorted(glob.glob(os.path.join(DASH, '*.yaml')))]
detections = [d for p in sorted(glob.glob(os.path.join(DET, '*.yaml'))) for d in load(p)['detections']]

# (1) Shape.
for r in reports:
    for f in ('name', 'description', 'search', 'schedule', 'earliest'):
        if not r.get(f):
            errors.append(f"report {r.get('name', '?')}: missing its {f}")
ids = [d.get('id') for d in dashboards]
for i in sorted({i for i in ids if ids.count(i) > 1}):
    errors.append(f'dashboard {i}: two dashboards share the id')
panels = {}
for d in dashboards:
    if not d.get('id') or not d.get('label') or not d.get('rows'):
        errors.append(f"dashboard {d.get('id')}: needs an id, a label, and rows")
    for row in d.get('rows') or []:
        for p in row:
            if not p.get('title') or not p.get('search') or p.get('viz') not in ('table', 'chart', 'single'):
                errors.append(f"dashboard {d.get('id')}: panel {p.get('title')!r} needs a title, a search, and a table, chart, or single value")
            panels.setdefault(d.get('id'), []).append(p.get('search') or '')

# (2) Lookups and indexes.
searches = [r['search'] for r in reports] + [s for v in panels.values() for s in v] + [d['search'] for d in detections] \
    + [d.get('drilldown', {}).get('search', '') for d in detections]
defined = set()
for app in ('kestrel_detections', 'kestrel_parsing'):
    t = os.path.join(HERE, 'apps', app, 'default', 'transforms.conf')
    if os.path.exists(t):
        defined |= set(re.findall(r'^\[([^\]]+)\]', open(t, encoding='utf-8').read(), re.M))
written = {m for r in reports for m in re.findall(r'outputlookup\s+(?:\S+=\S+\s+)*(\S+\.csv)', r['search'])}
for s in searches:
    for name in re.findall(r'\b(?:input)?lookup\s+(?:append=\S+\s+)?([A-Za-z0-9_.]+)', s):
        if name not in defined and name not in written:
            errors.append(f'the lookup {name} is read but neither defined nor written by a report')
indexes = set(load(os.path.join(HERE, 'sources.yaml'))['indexes'])
for s in [r['search'] for r in reports] + [x for v in panels.values() for x in v]:
    # Splunk's own indexes, such as _internal, are always present. DE-3.1.5.
    for i in re.findall(r'\bindex=([A-Za-z0-9_]+)', s):
        if i not in indexes and not i.startswith('_'):
            errors.append(f'the index {i} is searched but not defined in sources.yaml')

# (3) The stitched session record.
stitch = next((r for r in reports if r.get('name') == 'Stitched network sessions'), None)
if not stitch:
    errors.append('the stitched network session report is missing')
else:
    q = stitch['search']
    for need in ('pan:traffic', 'log_subtype="url"', 'corelight_conn', 'NTANetAnalytics', 'infoblox:dns', 'coalesce(src_translated_ip', 'coalesce(dest_translated_ip'):
        if need not in q:
            errors.append(f'the stitched session report does not join {need}')
    m = re.search(r'collect\s+index=(\S+)', q)
    if not m or m.group(1) not in indexes:
        errors.append('the stitched session report must collect into a defined index')

# (4) The sinkhole.
dns = load(os.path.join(ROOT, 'infra', 'network', 'dns.yaml'))
sink = (dns.get('threat_defense') or {}).get('sinkhole', {}).get('address')
sink_det = [d for d in detections if d['name'] == 'Host connected to the DNS sinkhole']
if not sink_det or f'dest_ip="{sink}"' not in sink_det[0]['search']:
    errors.append(f'the sinkhole detection does not watch the sinkhole dns.yaml names, {sink}')

# (5) What each dashboard shows.
NEEDS = {
    'kestrel_network_posture': {'segmentation coverage': 'kestrel_network_segments', 'rule health': 'kestrel_firewall_rules',
                                'DoS floods': 'log_subtype="flood"', 'WAF blocks': 'AGWFirewallLogs', 'intrusion prevention': 'Intrusion_Detection'},
    'kestrel_network_flows': {'top talkers': 'sort - bytes', 'the volume baseline': 'kestrel_conversation_baseline.csv',
                              'first-seen conversations': 'first_seen', 'unexpected egress': 'isnull(dest_segment)'},
    'kestrel_backup_posture': {'job success by objective': 'BY objective', 'copy age against the recovery point': 'kestrel_backup_objectives',
                               'failed health checks': 'Backup health check failed', 'open gaps': 'kestrel_backup_gaps'},
    'kestrel_security_operations': {'ingestion health per source': 'kestrel_sources', 'volume against the plan': 'license_usage.log',
                                    'the finding queue and its aging': 'BY age', 'response times': 'review_time',
                                    'the improvement items': 'kestrel_improvements'},
    'kestrel_leadership_posture': {'the risk register': 'kestrel_risks', 'the POA&M': 'kestrel_poam',
                                   'compliance status': 'kestrel:compliance:status', 'open findings': '`notable`',
                                   'the AI governance measures': 'kestrel_ai_posture', 'the steering committee log': 'kestrel_governance_items'},
    'kestrel_identity_posture': {'dormant accounts against the thresholds': 'kestrel_account_hygiene',
                                 'the last sign-in record': 'kestrel_last_sign_in.csv', 'orphaned and dormant accounts the job acted on': 'Hygiene *',
                                 'entitlement sprawl': 'EventCode IN (4728, 4732, 4756)', 'access review completion': 'kestrel_access_campaigns',
                                 'duplicate identity reconciliation': 'kestrel_identity_reconciliations',
                                 'the posture score trend': 'kestrel_identity_posture_score.csv'},
    'kestrel_risk_posture': {'the register by rating band': 'OVER rating', 'the register by owner': 'OVER owner',
                             'the POA&M against its next milestone': 'next_due', 'the threshold breaches': 'above_tolerance="yes"',
                             'how each breach is held': 'held_as'},
}
for did, needs in NEEDS.items():
    text = '\n'.join(panels.get(did, []))
    if not text:
        errors.append(f'dashboard {did} is missing')
    for what, token in needs.items():
        if text and token not in text:
            errors.append(f'dashboard {did}: shows no {what}')

# (6) A dashboard limited to readers names roles, never every role. RC-1.6.4. The backup
# view maps what KESTREL cannot recover, so it must be limited.
for d in dashboards:
    readers = d.get('readers')
    if readers is not None and (not readers or '*' in readers):
        errors.append(f"dashboard {d.get('id')}: readers must name roles, not every role")
for limited in ('kestrel_backup_posture', 'kestrel_risk_posture'):
    if not any(d.get('id') == limited and d.get('readers') for d in dashboards):
        errors.append(f'dashboard {limited}: must be limited to named readers')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(reports)} reports and {len(dashboards)} dashboards, every lookup and index they read defined')
