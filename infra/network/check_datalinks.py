"""Check the aircraft datalinks' protection and monitoring. NE-2.8.1 to NE-2.8.3.

The rules:
  (1) The links run on a FIPS 140-3 Level 3 module in the module inventory, and every
      algorithm is in the CNSA suite. Each link is a zone model conduit rule carrying its
      application and flow, and is encrypted, origin-authenticated, and integrity-protected.
  (2) The command uplink refuses every replayed frame (window 0), and every link resets its
      counter only with a new key epoch.
  (3) Each key class appears in KMP Section 3's rotation table, and the security world
      has the card set that guards the keys' generation.
  (4) The bench cases cover every protection property on every link, plus link anomaly
      detection, on devices the OT device register holds, each with an expected result.
  (5) Every link health indicator has a threshold, the first detection tests each at its
      threshold, a tag or replay rejection alarms at the first one, the source exists, and
      the detections sit in the human-only list.
  (6) The module manufacturer's delivery is filed.

Run from the repository root: python infra/network/check_datalinks.py [datalinks.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'datalinks.yaml'), encoding='utf-8'))
zones = load('infra', 'network', 'ot-zones.yaml')
modules = {m['id']: m for m in load('infra', 'crypto', 'fips-modules.yaml')['modules']}
world = load('infra', 'crypto', 'hsm', 'security-world.yaml')
devices = {d['id'] for d in load('infra', 'identity', 'ot-devices.yaml')['devices']}
sources = {s['id'] for s in load('infra', 'splunk', 'sources.yaml')['sources']}
auto = load('infra', 'splunk', 'automation.yaml')
kmp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Key-Management-Plan.md'), encoding='utf-8').read()
kmp3 = kmp.split('## 3. Key Lifecycle Management', 1)[-1].split('\n## ', 1)[0]
CNSA = {'AES-256-GCM', 'AES-256 key wrap', 'AES-256-GCM tag, 128 bits', 'SHA-384', 'ECDH P-384', 'ECDSA P-384', 'ML-KEM-1024', 'ML-DSA-87'}
PROPS = {'confidentiality', 'origin_authentication', 'integrity', 'replay'}
errors = []

# (1) Module, algorithms, and links.
m = modules.get(reg['module'])
if not m or m.get('required_level') != 3:
    errors.append(f"{reg['module']}: not a Level 3 module in the FIPS module inventory")
for k, v in reg['algorithms'].items():
    if v not in CNSA:
        errors.append(f'{k}: {v} is not a CNSA algorithm')
rules = {r['name']: r for c in zones['conduits'] for r in c['rules']}
links = {l['id']: l for l in reg['links']}
for l in reg['links']:
    r = rules.get(l.get('conduit_rule'))
    if not r or l.get('application') not in r['applications'] or l.get('flow') not in r.get('flows', []):
        errors.append(f"{l['id']}: is not a zone model rule carrying {l.get('application')} for {l.get('flow')}")
    for p in ('confidentiality', 'origin_authentication', 'integrity'):
        if l.get(p) is not True:
            errors.append(f"{l['id']}: is not protected for {p}")
    # (2) Replay.
    rp = l.get('replay') or {}
    if not rp.get('counter') or not rp.get('epoch') or not isinstance(rp.get('window'), int):
        errors.append(f"{l['id']}: needs a frame counter, a window, and a key epoch that resets it")
if 'command-uplink' not in links or (links['command-uplink'].get('replay') or {}).get('window') != 0:
    errors.append('the command uplink must refuse every replayed frame, with a window of 0')

# (3) Keys.
for c in reg['keys']['classes']:
    if f"| {c['name']} |" not in kmp3:
        errors.append(f"{c['name']}: KMP Section 3's rotation table does not list it")
if reg['keys']['card_set'] not in {s['name'] for s in world['operator_card_sets']}:
    errors.append(f"{reg['keys']['card_set']}: the security world has no such card set")

# (4) Bench cases.
bench = reg['bench']
for d in bench['devices']:
    if d not in devices:
        errors.append(f'{d}: not a device in the OT device register')
seen = set()
for c in bench['cases']:
    if not c.get('expect') or not c.get('does') or 'result' not in c:
        errors.append(f"{c.get('id')}: needs what it does, the result expected, and a result field")
    for l in (links if c.get('link') == 'both' else [c.get('link')]):
        seen.add((l, c.get('property')))
for l in links:
    for p in PROPS:
        if (l, p) not in seen:
            errors.append(f'{l}: no bench case proves {p}')
if not any(c.get('property') == 'link_anomaly' for c in bench['cases']):
    errors.append('no bench case proves the stations alarm on a link anomaly')

# (5) Monitoring.
mon = reg['monitoring']
dets = yaml.safe_load(open(os.path.join(ROOT, mon['detection']), encoding='utf-8'))['detections']
search = ' '.join(d['search'] for d in dets)
for i in mon['indicators']:
    t = i.get('threshold')
    if not isinstance(t, (int, float)) or t <= 0:
        errors.append(f"{i['field']}: needs a positive threshold")
        continue
    found = [float(v) for v in re.findall(rf"\b{i['field']}>=([0-9.eE+-]+)", search)]
    if float(t) not in found:
        errors.append(f"{i['field']}: no detection tests it at its threshold of {t}")
for f in ('auth_failures', 'replay_rejects'):
    if not any(i['field'] == f and i.get('threshold') == 1 for i in mon['indicators']):
        errors.append(f'{f}: must alarm at the first rejection')
if mon['source'] not in sources:
    errors.append(f"{mon['source']}: not a source in sources.yaml")
if os.path.basename(mon['detection']) not in auto['human_only']['files']:
    errors.append(f"{mon['detection']}: is not in the human-only list")

# (6) The manufacturer's delivery.
if not os.path.exists(os.path.join(ROOT, 'evidence', 'NE', 'NE-2', 'NE-2.8', 'NE-2.8.1', 'delivery-datalink-crypto.md')):
    errors.append("the module manufacturer's delivery is not filed under evidence/NE/NE-2/NE-2.8/NE-2.8.1")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(links)} datalinks encrypted and authenticated on {reg['module']}, {len(bench['cases'])} bench cases, "
      f"and {len(mon['indicators'])} link health indicators watched")
