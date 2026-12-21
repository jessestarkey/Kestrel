"""Check KESTREL's on-premises intrusion detection sensors. NE-3.2.2 and DE-1.7.1.

The rules:
  (1) Every data center and alternate site segment is watched by a sensor at its own
      site, or is listed as not watched with a reason. A sensor watches only segments
      at its site, and no segment is both watched and listed.
  (2) Each sensor is a tap, a SPAN session, or inline. A tap or SPAN sensor says why it
      is not inline, and a SPAN sensor names its feed. An inline sensor fails open.
  (3) The sensors fit the license, whose contract is in the license register.
  (4) Every sensor's records reach the platform: the source is configured in the
      Splunk source register, and each site with a sensor lists that source in the
      network telemetry register.
  (5) The sensors run detection-only, with no inline sensor. Suricata names its rule sets
      and how they update, Zeek names its notices, and the detections and the triage
      record they name exist, the detections searching the Suricata alerts and Zeek
      notices.

Run from the repository root: python infra/network/check_sensors.py [register]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'sensors.yaml'), encoding='utf-8'))
segs = {s['id']: s for s in yaml.safe_load(open(os.path.join(HERE, 'segments.yaml'), encoding='utf-8'))['segments']}
lic = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'licenses.yaml'), encoding='utf-8'))['contracts']
sources = {x['id']: x for x in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'sources.yaml'), encoding='utf-8'))['sources']}
net = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'network.yaml'), encoding='utf-8'))
errors = []
SITES = ('data_center', 'alternate_site')

# (1) Coverage.
sensors = reg.get('sensors') or []
watched = {}
for s in sensors:
    for w in s.get('watches') or []:
        if w not in segs:
            errors.append(f"{s['id']}: watches {w}, which is not a segment")
        elif segs[w]['site'] != s.get('site'):
            errors.append(f"{s['id']}: watches {w}, which is not at its site")
        watched.setdefault(w, []).append(s['id'])
skip = reg.get('not_watched') or {}
for sid, seg in segs.items():
    if seg['site'] not in SITES:
        continue
    if sid not in watched and not skip.get(sid):
        errors.append(f'{sid}: no sensor watches it, and no reason is recorded')
    if sid in watched and sid in skip:
        errors.append(f'{sid}: both watched and listed as not watched')
for sid in skip:
    if sid not in segs:
        errors.append(f'{sid}: listed as not watched, but is not a segment')

# (2) Placement.
for s in sensors:
    p = s.get('placement')
    if p not in ('tap', 'span', 'inline'):
        errors.append(f"{s['id']}: placement must be tap, span, or inline")
    if p in ('tap', 'span') and not s.get('why_not_inline'):
        errors.append(f"{s['id']}: says why it is not inline")
    if p == 'span' and not s.get('feed'):
        errors.append(f"{s['id']}: a SPAN sensor names the session that feeds it")
    if p == 'inline' and s.get('fails_open') is not True:
        errors.append(f"{s['id']}: an inline sensor must fail open, so its failure cannot cut mission traffic")
    if s.get('site') not in SITES:
        errors.append(f"{s['id']}: sits at {s.get('site')}, which is not an on-premises site")

# (3) License.
c = lic.get(reg.get('license'))
if not c:
    errors.append(f"license {reg.get('license')} is not in the license register")
else:
    n = int(re.match(r'\d+', str(c.get('quantity', '0'))).group(0))
    if len(sensors) > n:
        errors.append(f'{len(sensors)} sensors exceed the {n} the license allows')

# (4) Telemetry.
src = sources.get(reg.get('source'))
if not src or src.get('status') != 'configured':
    errors.append(f"the sensors' source {reg.get('source')} is not configured in the Splunk source register")
for site in {s.get('site') for s in sensors}:
    if reg.get('source') not in (net['kinds'].get(site) or {}).get('sources', []):
        errors.append(f"{site}: has a sensor, but the network telemetry register does not list {reg.get('source')} there")

# (5) Detection. DE-1.7.1.
d = reg.get('detection') or {}
if d.get('mode') != 'detection-only' or any(x.get('placement') == 'inline' for x in sensors):
    errors.append('the sensors run detection-only, and none sits inline')
eng = {e.get('engine'): e for e in d.get('engines') or []}
if not (eng.get('Suricata') or {}).get('rulesets') or not (eng.get('Suricata') or {}).get('updates'):
    errors.append('Suricata names its rule sets and how they update')
if not (eng.get('Zeek') or {}).get('content'):
    errors.append('Zeek names the notices it raises')
for k in ('detections', 'triage'):
    if not d.get(k) or not os.path.exists(os.path.join(ROOT, d[k])):
        errors.append(f"detection: its {k} file {d.get(k)} does not exist")
if d.get('detections') and os.path.exists(os.path.join(ROOT, d['detections'])):
    body = open(os.path.join(ROOT, d['detections']), encoding='utf-8').read()
    for st in ('corelight_suricata_corelight', 'corelight_notice'):
        if st not in body:
            errors.append(f'detection: no detection searches {st}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(sensors)} sensors watch {len(watched)} segments, {sum(s['placement'] != 'inline' for s in sensors)} of them out of band, "
      f"and {len(skip)} segments are unwatched with a reason")
