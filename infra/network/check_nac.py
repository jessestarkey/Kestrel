"""Check KESTREL's network admission control. NE-1.7.1 to NE-1.7.4.

The rules:
  (1) Every site with enforcement has a policy service node of its own, built no later
      than its enforcement, so a site cut off from the data center keeps admitting
      devices. The administration pair sits at the data center and the alternate site,
      and the bench node is a registered device in the OT device register.
  (2) EAP-TLS is the only method accepted, every password-based method is refused, and
      every certificate profile exists in the PKI's profiles with client authentication.
  (3) Every data center and alternate site segment is enforced or listed outside 802.1X
      with a reason, and every live zone is enforced at each operating site and on the
      bench. Every enforcement point runs closed mode with one host per port.
  (4) The posture policy has its three requirements, each with a source, no grace
      period, and the CMP states each one.
  (5) Every OT device class that holds no certificate, other than the network devices
      themselves, is admitted by MAB. A MAB class identified by network signals has signals
      that bind the device to its address and its port, and no class with a certificate
      is admitted by MAB.
  (6) Quarantine names its profile, the ground segment quarantine admits only the policy
      service node, each detection exists and searches for the profile, and the source is
      configured in the Splunk source register.
  (7) The license is in the license register.

Run from the repository root: python infra/network/check_nac.py [nac.yaml]
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'nac.yaml'), encoding='utf-8'))
segs = load('infra', 'network', 'segments.yaml')['segments']
zones = load('infra', 'network', 'ot-zones.yaml')
otd = load('infra', 'identity', 'ot-devices.yaml')
profiles = {p['id']: p for p in load('infra', 'crypto', 'pki', 'certificate-profiles.yaml')['profiles']}
sources = {x['id']: x for x in load('infra', 'splunk', 'sources.yaml')['sources']}
lic = load('infra', 'inventory', 'licenses.yaml')['contracts']
cmp_text = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read()
cmp9 = cmp_text.replace('\r\n', '\n').split('## 9. Network Access Control')[-1].split('\n## ')[0]
errors = []
op_sites = {s['id'] for s in zones['sites']}
live_zones = {z for z, v in zones['zones'].items() if not v.get('reserved')}

# (1) Nodes.
nodes = reg.get('nodes') or []
enf = reg.get('enforcement') or []
for e in enf:
    psn = [n for n in nodes if n['site'] == e['site'] and 'policy-service' in n.get('roles', [])]
    if not psn:
        errors.append(f"{e['id']}: no policy service node at {e['site']}, so the site cannot admit devices when cut off")
    elif min(n['phase'] for n in psn) > e['phase']:
        errors.append(f"{e['id']}: enforced in Phase {e['phase']}, before its site's policy service node")
admins = {r: n['site'] for n in nodes for r in n.get('roles', []) if r.endswith('-admin')}
if admins.get('primary-admin') != 'data_center' or admins.get('secondary-admin') != 'alternate_site':
    errors.append('the primary administration node belongs in the data center and the secondary at the alternate site')
registered = {d['id'] for d in otd['devices']}
for n in nodes:
    if n['site'] in op_sites | {'bench'} and n.get('zone') != 'site-services':
        errors.append(f"{n['id']}: a ground segment node sits in the site services zone")
    if n['site'] == 'bench' and n['id'] not in registered:
        errors.append(f"{n['id']}: the bench node is not a registered device in the OT device register")

# (2) Authentication.
a = reg.get('authentication') or {}
if not (a.get('allowed_protocols') or {}).get('eap_tls'):
    errors.append('EAP-TLS must be the accepted method')
required_refused = {'pap', 'chap', 'ms-chap-v1', 'ms-chap-v2', 'eap-md5', 'leap', 'peap', 'eap-fast', 'eap-ttls'}
if required_refused - set(a.get('refused') or []):
    errors.append(f"a password-based or tunneled method is not refused: {sorted(required_refused - set(a.get('refused') or []))}")
for p in a.get('certificate_profiles') or []:
    if p not in profiles:
        errors.append(f'{p}: not a certificate profile in the PKI')
    elif 'client_auth' not in (profiles[p].get('eku') or []):
        errors.append(f'{p}: carries no client authentication, so it cannot authenticate a device')
if not a.get('certificate_profiles') or not a.get('revocation'):
    errors.append('authentication names its certificate profiles and its revocation check')

# (3) Enforcement coverage and mode.
covered = {s for e in enf for s in e.get('segments') or []}
outside = reg.get('outside_8021x') or {}
for s in segs:
    if s['site'] in ('data_center', 'alternate_site') and s['id'] not in covered and not outside.get(s['id']):
        errors.append(f"{s['id']}: no enforcement point covers it, and no reason it sits outside 802.1X")
for site in sorted(op_sites | {'bench'}):
    have = {z for e in enf if e['site'] == site for z in e.get('zones') or []}
    if live_zones - have:
        errors.append(f'{site}: zones without admission enforcement: {sorted(live_zones - have)}')
for e in enf:
    if e.get('mode') != 'closed' or e.get('host_mode') != 'single-host':
        errors.append(f"{e['id']}: every point runs closed mode with one host per port")
    if e['site'] in ('data_center', 'alternate_site', 'bench') and e.get('phase') != 2:
        errors.append(f"{e['id']}: the data center, the alternate site, and the bench are enforced in Phase 2")

# (4) Posture.
p = reg.get('posture') or {}
req = {r['id']: r for r in p.get('requirements') or []}
for rid, words in (('certificate', 'device certificate'), ('endpoint-protection', 'Defender for Endpoint'), ('patch-level', 'patched')):
    if rid not in req or not req[rid].get('source'):
        errors.append(f'posture: requirement {rid} is missing or names no source for its threshold')
    if words not in cmp9:
        errors.append(f'posture: CMP Section 9 does not state the {rid} requirement')
if p.get('grace_minutes') != 0:
    errors.append('posture: a failing device is quarantined at once, with no grace period')

# (5) MAB.
m = reg.get('mab') or {}
net_classes = {c['class']: c for c in otd['classes'] if (c.get('identity') or {}).get('kind') == 'network'}
key_classes = {c['class'] for c in otd['classes'] if (c.get('identity') or {}).get('kind') == 'datalink-key'}
mab = {c['class'] for c in m.get('classes') or []}
for c in sorted((set(net_classes) | key_classes) - mab - set(m.get('network_devices') or [])):
    errors.append(f'{c}: holds no certificate a port can check, but is neither admitted by MAB nor a network device')
for c in sorted(mab):
    if c in key_classes:
        continue
    if c not in net_classes:
        errors.append(f'{c}: admitted by MAB, but the OT device register gives it a certificate it can present instead')
    elif not {'mac-registration', 'switch-port-binding'} <= set(net_classes[c]['identity'].get('signals') or []):
        errors.append(f'{c}: admitted by MAB without its address registered and its port bound')
if m.get('port_binding') != 'required':
    errors.append('mab: every registered device is bound to its port')

# (6) Quarantine and monitoring.
q = reg.get('quarantine') or {}
if not q.get('profile') or not q.get('dacl'):
    errors.append('quarantine names its authorization profile and its downloadable ACL')
gs = (q.get('permits') or {}).get('ground_segment') or []
if len(gs) != 1 or 'policy service node' not in gs[0]:
    errors.append('quarantine: a ground segment port admits only the policy service node')
mon = reg.get('monitoring') or {}
for f in mon.get('detections') or []:
    path = os.path.join(ROOT, f)
    if not os.path.exists(path):
        errors.append(f'{f}: the detection does not exist')
    elif f'SelectedAuthorizationProfiles="{q.get("profile")}"' not in open(path, encoding='utf-8').read():
        errors.append(f'{f}: does not search for the quarantine profile')
if not mon.get('detections'):
    errors.append('monitoring names the quarantine detections')
src = sources.get(mon.get('source'))
if not src or src.get('status') != 'configured' or src.get('outcome') != 'NE-1.7':
    errors.append(f"{mon.get('source')}: not a configured NE-1.7 source in the Splunk source register")

# (7) License.
if reg.get('license') not in lic:
    errors.append(f"license {reg.get('license')} is not in the license register")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(nodes)} ISE nodes, {len(enf)} enforcement points in closed mode, {len(req)} posture requirements, '
      f'{len(mab)} OT classes admitted by registered address, and quarantine raised by {len(mon["detections"])} detections')
