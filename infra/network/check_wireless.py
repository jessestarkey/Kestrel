"""Check KESTREL's wireless policy, radio sensors, and datalink settings. NE-1.8.1,
NE-1.8.3, and NE-1.8.4.

The rules:
  (1) Every kind of wireless is listed, permitted or not. A permitted kind names its
      configuration, its connection requirements, and its authorization, and the
      datalinks it permits are exactly the links in the datalink register. A prohibited
      kind says what a future request must meet, and a wireless LAN must use
      WPA3-Enterprise with EAP-TLS.
  (2) Every OT device class and every on-premises component class says which radios it
      carries and how each is disabled. Only a class with a permitted kind's component
      may keep a radio, and only that kind's radio.
  (3) The data center and the alternate site each have a sensor in Phase 2, and each
      operating site has one in its site services zone by Phase 3, within the license.
  (4) The sensors' source is configured in the Splunk source register, and the detection
      exists and searches it.
  (5) Every permitted radio component has its antenna, power, and setter recorded from a
      delivery that exists, and the survey names its method, its triggers, and the
      bench as its first site.
  (6) CMP Section 9 states the rules.

Run from the repository root: python infra/network/check_wireless.py [wireless.yaml]
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'wireless.yaml'), encoding='utf-8'))
links = {x['id'] for x in load('infra', 'network', 'datalinks.yaml')['links']}
otd = load('infra', 'identity', 'ot-devices.yaml')
zones = load('infra', 'network', 'ot-zones.yaml')
lic = load('infra', 'inventory', 'licenses.yaml')['contracts']
sources = {x['id']: x for x in load('infra', 'splunk', 'sources.yaml')['sources']}
cmp_text = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read()
cmp9 = cmp_text.replace('\r\n', '\n').split('## 9. Network Access Control')[-1].split('\n## ')[0]
errors = []
ON_PREM = {'Data center and alternate site servers', 'Privileged access workstations', 'Network and security appliances'}
KINDS = {'datalinks', 'wireless-lan', 'bluetooth-and-embedded-radios', 'cellular', 'point-to-point-links'}

# (1) Types.
types = {t['id']: t for t in reg.get('types') or []}
if KINDS - set(types):
    errors.append(f'kinds of wireless not addressed: {sorted(KINDS - set(types))}')
permitted_components = {}
for t in types.values():
    if t.get('permitted'):
        for f in ('configuration', 'connection', 'authorized_by', 'components'):
            if not t.get(f):
                errors.append(f"{t['id']}: a permitted kind names its {f}")
        for c in t.get('components') or []:
            permitted_components[c] = t['id']
    elif not t.get('future'):
        errors.append(f"{t['id']}: a prohibited kind says what a future request must meet")
dl = types.get('datalinks') or {}
if set(dl.get('links') or []) != links:
    errors.append(f"datalinks: permits {sorted(dl.get('links') or [])}, but the datalink register has {sorted(links)}")
wlan = types.get('wireless-lan') or {}
if wlan.get('permitted') or 'WPA3-Enterprise' not in str(wlan.get('future')) or 'EAP-TLS' not in str(wlan.get('future')):
    errors.append('wireless-lan: stays prohibited, and any future one must use WPA3-Enterprise with EAP-TLS')

# (2) Embedded radios.
er = {e['class']: e for e in reg.get('embedded_radios') or []}
for c in sorted(({x['class'] for x in otd['classes'] if not x.get('excluded')} | ON_PREM) - set(er)):
    errors.append(f'{c}: no record of the radios it carries')
for c, e in er.items():
    radios = e.get('radios')
    if not e.get('how'):
        errors.append(f'{c}: says how its radios are disabled or why it has none')
    if radios == 'none':
        continue
    for r in radios or []:
        if r == 'datalink' and permitted_components.get(c) == 'datalinks':
            continue
        if r != 'datalink' and 'isabled' in e.get('how', ''):
            continue
        errors.append(f'{c}: keeps a {r} radio that no permitted kind allows it')

# (3) Sensors.
sensors = reg.get('sensors') or []
for site in ('data_center', 'alternate_site'):
    if not any(s['site'] == site and s.get('phase') == 2 for s in sensors):
        errors.append(f'{site}: no wireless sensor in Phase 2')
for site in (s['id'] for s in zones['sites']):
    here = [s for s in sensors if s['site'] == site]
    if not here or any(s.get('zone') != 'site-services' or s.get('phase', 9) > 3 for s in here):
        errors.append(f'{site}: needs a wireless sensor in its site services zone by Phase 3')
if 'wireless sensor' not in zones['zones']['site-services']['holds']:
    errors.append('the zone model does not place the wireless sensor in site services')
c = lic.get(reg.get('license'))
if not c:
    errors.append(f"license {reg.get('license')} is not in the license register")
elif len(sensors) > int(str(c['quantity']).split()[0]):
    errors.append(f"{len(sensors)} sensors exceed the license's {c['quantity']}")

# (4) Monitoring.
mon = reg.get('monitoring') or {}
src = sources.get(mon.get('source'))
if not src or src.get('status') != 'configured' or src.get('outcome') != 'NE-1.8':
    errors.append(f"{mon.get('source')}: not a configured NE-1.8 source in the Splunk source register")
det = os.path.join(ROOT, mon.get('detection') or 'missing')
if not os.path.exists(det) or 'sourcetype="bastille:*"' not in open(det, encoding='utf-8').read():
    errors.append(f"{mon.get('detection')}: the detection does not exist or does not search the sensors")

# (5) Calibration.
cal = reg.get('calibration') or {}
if not cal.get('source') or not os.path.exists(os.path.join(ROOT, cal['source'])):
    errors.append('calibration: the settings come from a delivery that exists')
have = {r['component']: r for r in cal.get('radios') or []}
for comp in sorted(set(permitted_components) - set(have)):
    errors.append(f'{comp}: a permitted radio with no antenna and power recorded')
for comp, r in have.items():
    if not all(r.get(f) for f in ('antenna', 'transmit_power', 'set_by')):
        errors.append(f'{comp}: records its antenna, its transmit power, and who sets them')
sv = cal.get('survey') or {}
if not sv.get('method') or len(sv.get('triggers') or []) < 3 or 'bench' not in str(sv.get('first')):
    errors.append('calibration: the survey names its method, at least its antenna, power, and facility triggers, and the bench first')

# (6) The plan.
for words in ('only authorized wireless', 'WPA3-Enterprise', 'Embedded radios are disabled', 'transmit power', 'Bastille'):
    if words not in cmp9:
        errors.append(f'CMP Section 9 does not state: {words}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(types)} kinds of wireless, {sum(1 for t in types.values() if t.get('permitted'))} permitted, {len(er)} component classes' radios recorded, "
      f"{len(sensors)} sensors, and {len(have)} radios calibrated")
