"""Check KESTREL's OT and legacy device identities. ID-3.7.1 to ID-3.7.5.

The rules, from the SADD's ID-3.7 design and AMP Section 3:
  (1) Every class the system description deploys as a Cyber-Physical System (OT/ICS) has
      one entry, and every entry names such a class. A class left out says why.
  (2) Every class lists its vendor-default credentials. Each is replaced, removed, or
      disabled, and says how. No default is left in place, and the vault the replacements
      sit in is a safe privileged.yaml builds.
  (3) A network-identified class matches at least three known signals, zone placement
      among them, and at least one bound to the port or the address. Its zone is one the
      zone model defines, and it says why it cannot hold a certificate.
  (4) A certificate-holding class uses a profile from the certificate profiles, valid for
      at most two years, renewed in a maintenance window with a lead longer than the
      window interval, and AMP Section 3 states the same validity and lead.
  (5) Every registered device belongs to a connected class, has a unique, locally
      administered hardware address and a switch port, and records the remediation of its
      defaults. Every connected class has a device on the spares bench.
  (6) The detection that compares what the sensors see with this file exists and reads
      the lookup, and render.py writes that lookup from this file.
  (7) ID-3.7.3. A class that cannot authenticate itself names a gateway class that holds a
      certificate, and every conduit rule into its zone comes only from the gateway's zone
      over the conduit named, so the device is reachable only through the gateway.
  (8) ID-3.7.5. Rotation is bound to a schedule the zone model defines. The vault
      platform changes passwords only on that schedule's days and inside its hours, at
      most every 90 days, so no password outlives its interval plus one weekly window. A
      constrained certificate lives no longer than its profile's validity and renews by
      its lead. AMP Section 3 names the platform and the interval.

Run from the repository root: python infra/identity/check_ot_devices.py [ot-devices.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'ot-devices.yaml'), encoding='utf-8'))
priv = yaml.safe_load(open(os.path.join(HERE, 'privileged.yaml'), encoding='utf-8'))
ozones = yaml.safe_load(open(os.path.join(INFRA, 'network', 'ot-zones.yaml'), encoding='utf-8'))
zones = ozones['zones']
profiles = {p['id']: p for p in yaml.safe_load(open(os.path.join(INFRA, 'crypto', 'pki', 'certificate-profiles.yaml'), encoding='utf-8'))['profiles']}
renewal = yaml.safe_load(open(os.path.join(INFRA, 'crypto', 'pki', 'renewal.yaml'), encoding='utf-8'))
desc = open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read()
amp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
render = open(os.path.join(INFRA, 'splunk', 'render.py'), encoding='utf-8').read()
DISPOSITIONS = {'replaced', 'removed', 'disabled'}
BOUND = {'mac-registration', 'switch-port-binding'}
errors = []

# (1) Coverage.
ot = set(re.findall(r'^\| ([^|]+?) \| [^|]+ \| [^|]*Cyber-Physical System \(OT/ICS\)[^|]* \|', desc, re.M))
classes = {c['class']: c for c in reg['classes']}
for c in sorted(ot - classes.keys()):
    errors.append(f'{c}: an OT class with no device identity entry')
for c in sorted(classes.keys() - ot):
    errors.append(f'{c}: not an OT class in the system description')
if len(classes) != len(reg['classes']):
    errors.append('a class is listed twice')
live = {n: c for n, c in classes.items() if not c.get('excluded')}
for n, c in classes.items():
    if c.get('excluded') is not None and not str(c['excluded']).strip():
        errors.append(f'{n}: an excluded class must say why')

# (2) Default credentials.
if reg['vault']['safe'] not in {s['name'] for s in priv['cyberark']['safes']}:
    errors.append(f"the vault safe {reg['vault']['safe']} is not one privileged.yaml builds")
for n, c in live.items():
    if not c.get('defaults'):
        errors.append(f'{n}: list the vendor-default credentials the class ships with')
    for d in c.get('defaults', []):
        if d.get('disposition') not in DISPOSITIONS:
            errors.append(f"{n}: {d.get('credential')}: a default must be replaced, removed, or disabled, not {d.get('disposition')!r}")
        if not d.get('how'):
            errors.append(f"{n}: {d.get('credential')}: say how the default was dealt with")
        if d.get('disposition') == 'replaced' and not re.search(r'\bunique\b', d.get('how', ''), re.I):
            errors.append(f"{n}: {d.get('credential')}: a replacement must be unique to each device")

# (3) and (4) Identity.
lead = renewal['methods'].get('maintenance-window', {})
window_days = lead.get('retry_hours', 0) / 24
for n, c in live.items():
    i = c.get('identity', {})
    if c.get('zone') not in zones:
        errors.append(f"{n}: zone {c.get('zone')!r} is not one the zone model defines")
    if i.get('kind') == 'network':
        s = set(i.get('signals', []))
        if s - reg['signal_kinds'].keys():
            errors.append(f'{n}: unknown signals {sorted(s - reg["signal_kinds"].keys())}')
        if len(s) < 3 or 'zone-placement' not in s or not s & BOUND:
            errors.append(f'{n}: needs at least three signals, zone placement and a port or address binding among them')
        if not i.get('why'):
            errors.append(f'{n}: say why the class cannot hold a certificate')
    elif i.get('kind') == 'certificate':
        p = profiles.get(i.get('profile'))
        if not p:
            errors.append(f"{n}: profile {i.get('profile')!r} is not a certificate profile")
            continue
        if p['validity_days'] > 730:
            errors.append(f"{n}: {p['id']} is valid for more than two years")
        if 'maintenance-window' not in renewal['profiles'].get(p['id'], {}).get('methods', []):
            errors.append(f"{n}: {p['id']} must renew in a maintenance window")
        if p['renewal_days'] <= window_days:
            errors.append(f"{n}: {p['id']} renews {p['renewal_days']} days ahead, not longer than the {window_days:.0f}-day window interval")
        sec3 = amp[amp.find('## 3. Credential and Secret Rotation'):amp.find('## 4.')]
        if f"{p['validity_days'] // 365} years" not in sec3.replace('two years', '2 years') or f"{p['renewal_days']} days before expiry" not in sec3:
            errors.append(f"AMP Section 3 must state {p['id']}'s {p['validity_days'] // 365}-year validity and its renewal {p['renewal_days']} days before expiry")
    elif i.get('kind') == 'datalink-key':
        if not i.get('managed_by') or not i.get('why'):
            errors.append(f'{n}: a datalink-key identity names the plan that manages the keys, and why')
    else:
        errors.append(f"{n}: identity kind {i.get('kind')!r} is not certificate, network, or datalink-key")

# (5) Devices.
macs = [d.get('mac') for d in reg['devices']]
if len(macs) != len(set(macs)) or len({d['id'] for d in reg['devices']}) != len(reg['devices']):
    errors.append('every registered device has its own id and hardware address')
for d in reg['devices']:
    c = live.get(d['class'])
    if not c or c.get('connected') is False:
        errors.append(f"{d['id']}: {d['class']} is not a connected OT class")
    if not re.fullmatch(r'[0-9a-f]{2}(:[0-9a-f]{2}){5}', str(d.get('mac', ''))):
        errors.append(f"{d['id']}: needs a hardware address")
    elif int(d['mac'][:2], 16) & 2 == 0:
        errors.append(f"{d['id']}: a placeholder address must be locally administered")
    if not d.get('switch_port'):
        errors.append(f"{d['id']}: needs the switch port it is bound to")
    if not d.get('remediated'):
        errors.append(f"{d['id']}: record the remediation of its default credentials before it is admitted")
benched = {d['class'] for d in reg['devices']}
for n, c in live.items():
    if c.get('connected') is not False and n not in benched:
        errors.append(f'{n}: has no device on the spares bench to prove its controls on')

# (6) Monitoring.
det = os.path.join(ROOT, reg['monitoring']['file'])
if not os.path.exists(det) or reg['monitoring']['lookup'] not in open(det, encoding='utf-8').read():
    errors.append(f"{reg['monitoring']['file']}: the detection must exist and read {reg['monitoring']['lookup']}")
if 'ot-devices.yaml' not in render or f"{reg['monitoring']['lookup']}.csv" not in render:
    errors.append(f"render.py must write {reg['monitoring']['lookup']}.csv from ot-devices.yaml")

# (7) Gateways.
rot = reg.get('rotation') or {}
kinds = {c['kind']: c for c in rot.get('credentials') or []}
for n, c in live.items():
    if c.get('self_authenticates') is not False:
        continue
    g = c.get('gateway') or {}
    gw = live.get(g.get('through'))
    if not gw or (gw.get('identity') or {}).get('kind') != 'certificate':
        errors.append(f"{n}: cannot authenticate itself, so it needs a gateway class that holds a certificate, not {g.get('through')!r}")
        continue
    con = next((x for x in ozones['conduits'] if x['id'] == g.get('conduit')), None)
    into = [r for x in ozones['conduits'] for r in x['rules'] if c['zone'] in (r['to'] if isinstance(r['to'], list) else [r['to']])]
    if not con or not into or any((r['from'] if isinstance(r['from'], list) else [r['from']]) != [gw['zone']] or r not in con['rules'] for r in into):
        errors.append(f"{n}: every conduit rule into zone {c['zone']} must come only from {gw['zone']} over {g.get('conduit')}")
    if g.get('rotation') not in kinds:
        errors.append(f'{n}: its gateway credential names no rotation kind')

# (8) Rotation.
sched = (ozones.get('schedules') or {}).get(rot.get('window'), {}).get('weekly', {})
pf = rot.get('platform') or {}
days = {d[:3].lower() for d in sched}
spans = [tuple(int(h.split(':')[0]) for h in w.split('-')) for ws in sched.values() for w in ws]
if not sched:
    errors.append(f"rotation: window {rot.get('window')!r} is not a schedule the zone model defines")
elif {d.lower() for d in pf.get('execution_days', [])} - days or not pf.get('execution_days') or not any(a <= pf.get('from_hour', -1) and pf.get('to_hour', 99) <= b for a, b in spans):
    errors.append('rotation: the vault platform may change passwords only on the window days and inside its hours')
if pf.get('periodic_change') is not True or not 0 < (pf.get('interval_days') or 0) <= 90 or pf.get('after_checkout') is not True:
    errors.append('rotation: the vault platform changes each password at least every 90 days and after every checkout')
for k in ('replaced-default', 'gateway-credential'):
    x = kinds.get(k) or {}
    if x.get('interval_days') != pf.get('interval_days') or (x.get('max_days') or 0) > pf.get('interval_days', 0) + 7:
        errors.append(f'rotation: {k} follows the platform interval and lives at most one weekly window past it')
cp = profiles.get('aircraft-station', {})
cc = kinds.get('constrained-certificate') or {}
if cc.get('max_days') != cp.get('validity_days') or cc.get('interval_days') != cp.get('validity_days', 0) - cp.get('renewal_days', 0):
    errors.append('rotation: a constrained certificate lives its profile validity and renews by its lead')
sec3 = amp[amp.find('## 3. Credential and Secret Rotation'):amp.find('## 4.')]
if pf.get('name', '#') not in sec3 or f"every {pf.get('interval_days')} days" not in sec3:
    errors.append(f"AMP Section 3 must name the {pf.get('name')} platform and its change every {pf.get('interval_days')} days")

if errors:
    sys.exit('\n'.join(errors))
print(f"{len(live)} OT device classes with their defaults remediated, "
      f"{sum(1 for c in live.values() if c['identity']['kind'] == 'network')} identified by network signals, "
      f"{sum(1 for c in live.values() if c['identity']['kind'] == 'certificate')} by constrained certificates, "
      f"{len(reg['devices'])} devices on the spares bench")
