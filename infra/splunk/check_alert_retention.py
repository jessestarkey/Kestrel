"""Check how long alert and detection records are kept. DE-3.2.4, under CMP Section 13.

The rules:
  (1) Alert records stay searchable at least three years, longer than the logs, and the
      annual review is a ConMon value the board knows.
  (2) Every alert index and the archive index has a stanza in the rendered indexes.conf
      that freezes at that period and whose limits hold it, and the indexers' volumes
      hold the alert limits beside the logs' limits and the free space floor.
  (3) The archive report runs daily, writes to the archive index, and sets every field a
      record must carry. Every detection's finding carries its rule version.
  (4) The object-locked copy takes every index, the alert indexes included.
  (5) CMP Section 13 states the period in years and each thing a record carries, and
      says the IRP's incident record terms govern when longer. The IRP keeps incident
      records at least as long.

Run from the repository root: python infra/splunk/check_alert_retention.py [platform.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from render import alert_sizes, archive_search, index_sizes  # noqa: E402

p = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'platform.yaml'), encoding='utf-8'))
s = yaml.safe_load(open(os.path.join(HERE, 'sources.yaml'), encoding='utf-8'))
apps = os.path.join(HERE, 'apps')
conf = open(os.path.join(apps, 'kestrel_indexes', 'default', 'indexes.conf'), encoding='utf-8').read()
saved = open(os.path.join(apps, 'kestrel_detections', 'default', 'savedsearches.conf'), encoding='utf-8').read()
wiki = lambda name: ' '.join(open(os.path.join(ROOT, 'tools', 'github', 'wiki', name), encoding='utf-8').read().split())
cmp13 = wiki('Configuration-Management-Plan.md').split('## 13. Detection and Alert Data Retention')[1].split(' ## 14.')[0]
irp = wiki('Incident-Response-Plan.md')
a = p.get('alert_retention') or {}
errors = []
CONMON = {'Periodic (Annual)', 'Periodic (Semi-Annual)', 'Periodic (Quarterly)', 'Periodic (Monthly)'}

# (1)
days = a.get('searchable_days', 0)
if days < 3 * 365 or days <= p['retention']['searchable_days']:
    errors.append('alert records must stay searchable at least three years, longer than the logs')
if a.get('review') not in CONMON:
    errors.append(f"the alert retention review cadence {a.get('review')!r} is not one the board knows")

# (2)
try:
    sizes = alert_sizes(p)
except KeyError as e:
    sizes = {}
    errors.append(f'an alert index has no planned volume: {e}')
for i, z in sizes.items():
    body = re.search(rf'^\[{re.escape(i)}\]\n(.*?)(?:\n\n|\Z)', conf, re.S | re.M)
    body = body.group(1) if body else ''
    val = lambda k: int((re.search(rf'^{re.escape(k)} = (\d+)$', body, re.M) or [0, 0])[1])
    if val('frozenTimePeriodInSecs') != days * 86400:
        errors.append(f'{i}: does not freeze at {days} days; run python infra/splunk/render.py')
    if val('maxTotalDataSizeMB') < z['hot_mb'] + z['cold_mb']:
        errors.append(f'{i}: its limits would freeze alert records before {days} days')
logs = index_sizes(p, s)
tb, floor = p['retention']['volume_tb'], p['disk']['min_free_mb']
for v, key in (('hot', 'hot_mb'), ('cold', 'cold_mb')):
    if sum(z[key] for z in list(logs.values()) + list(sizes.values())) + floor > tb[v] * 1024 * 1024:
        errors.append(f'the {v} volume cannot hold the alert limits beside the logs')

# (3)
if not re.fullmatch(r'\d+ \d+ \* \* \*', str(a.get('archive_schedule', ''))):
    errors.append('the archive report must run daily')
q = archive_search(a) if a.get('records_index') else ''
if f"collect index={a.get('records_index')}" not in q:
    errors.append('the archive report must write to the archive index')
for f in a.get('record_fields', []):
    if f not in ('rule_name', 'kestrel_rule_version') and not re.search(rf'\b{f}=', q):
        errors.append(f'the archive report does not set {f}')
for f in ('rule_name', 'kestrel_rule_version', 'disposition', 'incident_record', 'asset_owner', 'window_start'):
    if f not in a.get('record_fields', []):
        errors.append(f'an archived record must carry {f}')
if 'KESTREL Report - Alert record archive' not in saved or q not in saved:
    errors.append('the rendered archive report is out of date; run python infra/splunk/render.py')
for stz in re.findall(r'^\[KESTREL - [^\]]+\]\n(.*?)(?:\n\n|\Z)', saved, re.S | re.M):
    if 'kestrel_rule_version=' not in stz:
        errors.append('a detection does not stamp its rule version; run python infra/splunk/render.py')
        break

# (4)
if p['immutable_copy'].get('indexes') != 'all':
    errors.append('the object-locked copy must take every index, the alert indexes included')

# (5)
years = days // 365
if f'{years} years' not in cmp13:
    errors.append(f'CMP Section 13 does not state the {years}-year alert period')
for phrase in ('rule and its version', "owner, team, and criticality", 'time window', 'disposition and its reason', 'incident record it led to'):
    if phrase not in cmp13:
        errors.append(f'CMP Section 13 does not say a record carries the {phrase}')
if 'longer period governs' not in cmp13:
    errors.append('CMP Section 13 must say the longer period governs')
if not re.search(r'The incident record and chain of custody log \| For the life of the system', irp):
    errors.append('the IRP no longer keeps incident records for the life of the system, so the alert period must be revisited')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Alert retention: {len(sizes)} indexes searchable {days} days, archived daily to {a['records_index']} with {len(a['record_fields'])} fields")
