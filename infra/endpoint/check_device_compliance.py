"""Check KESTREL's device compliance register. DI-4.1.2 to DI-4.1.5, under CMP Section 5.

The rules:
  (1) Every workstation check in CMP Section 5 is exactly one check in the register, and
      every check is one of CMP Section 5's. Each check's discovery script reports
      Compliant, and the patch check's age matches its script.
  (2) Every Intune setting a check names is required by the workstations' policy, and the
      workstations' policy requires Configuration Manager's baseline result.
  (3) Each device class names a privileged filter that requires a compliant device, and
      its device group covers every device the filter allows, by display name prefix and
      join type.
      Enrollment is in-place or planned, and planned says what remains.
  (4) The quarantine OU is in Tier 0, exists in the directory structure, and sits outside
      the silo, while the workstation OU sits inside it. The silo is the Tier 0 silo.
  (5) The site server is in the inventory and in a Tier 0 endpoint class. The Entra root,
      the baseline role, and the enforcement job each read this register.
  (6) Both detections exist and match the enforcement job's event source and event IDs.
  (7) CMP Section 5 links the register and prohibits devices KESTREL does not own, with
      no exception, naming their paths. The performer's and parent organization's
      agreements hold their devices to the posture check and to keeping them compliant.

Run from the repository root: python infra/endpoint/check_device_compliance.py [register]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
def read(*p): return open(os.path.join(ROOT, *p), encoding='utf-8').read()
def load(*p): return yaml.safe_load(read(*p))

reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'device-compliance.yaml'), encoding='utf-8'))
errors = []

cmp5 = read('tools', 'github', 'wiki', 'Configuration-Management-Plan.md').split('## 5. Device Compliance', 1)[1].split('\n## ', 1)[0]
paw_part = cmp5.split('**Privileged access workstations.**', 1)[1].split('\n\n', 2)
cmp_checks = [l[2:].strip() for l in paw_part[1].splitlines() if l.startswith('- ')]
checks = reg['checks']

# (1)
names = [c['cmp'] for c in checks]
for c in cmp_checks:
    if names.count(c) != 1:
        errors.append(f'CMP Section 5 check {c!r} must be exactly one register check, is {names.count(c)}')
for c in checks:
    if c['cmp'] not in cmp_checks:
        errors.append(f"{c['id']}: {c['cmp']!r} is not a CMP Section 5 check")
    if "'Compliant'" not in c.get('discovery', ''):
        errors.append(f"{c['id']}: its discovery script must report 'Compliant'")
patch = next((c for c in checks if c['id'] == 'patch-level'), None)
if not patch or f"AddDays(-{patch.get('max_age_days')})" not in patch.get('discovery', ''):
    errors.append('patch-level: max_age_days must match its discovery script')

# (2)
classes = reg['device_classes']
paw = classes.get('paw', {}).get('intune', {})
for c in checks:
    for s in c.get('intune', []):
        if s not in paw or paw[s] in (False, None, ''):
            errors.append(f"{c['id']}: the workstations' Intune policy must require {s}")
if paw.get('configurationManagerComplianceRequired') is not True:
    errors.append("the workstations' Intune policy must require Configuration Manager's baseline result")

# (3)
admin = load('infra', 'identity', 'privileged.yaml')['admin_devices']
for k, d in classes.items():
    f = admin.get(d.get('filter'))
    if not f:
        errors.append(f"{k}: names filter {d.get('filter')}, which privileged.yaml does not have")
        continue
    if 'device.isCompliant -eq True' not in f['rule']:
        errors.append(f"{k}: filter {d['filter']} does not require a compliant device")
    prefix = re.search(r'displayName -startsWith "([^"]+)"', f['rule']).group(1)
    trust = re.search(r'trustType -eq "([^"]+)"', f['rule']).group(1)
    m = re.search(r'-startsWith "([^"]+)"', d['membership_rule'])
    if not m or not prefix.startswith(m.group(1)) or f'-eq "{trust}"' not in d['membership_rule']:
        errors.append(f"{k}: its device group must cover the {prefix} devices of type {trust} that filter {d['filter']} allows")
    e = d.get('enrollment', {})
    if e.get('status') not in ('in-place', 'planned'):
        errors.append(f"{k}: enrollment status {e.get('status')!r} is not in-place or planned")
    elif e['status'] == 'planned' and not e.get('note'):
        errors.append(f'{k}: planned enrollment must say what remains')

# (4)
enf = reg['enforcement']
silo = load('infra', 'identity', 'privileged.yaml')['silos'][0]
if enf['silo'] != silo['name'] or silo['name'] != 'KESTREL-Tier0':
    errors.append('the enforcement job must act on the Tier 0 silo')
if not enf['quarantine_ou'].endswith('OU=Tier 0') or enf['quarantine_ou'] in silo['computers_ous']:
    errors.append('the quarantine OU must be in Tier 0 and outside the silo')
if enf['workstation_ou'] not in silo['computers_ous']:
    errors.append("the workstation OU must be one of the silo's computer OUs")
ous = load('infra', 'ansible', 'roles', 'ad_structure', 'defaults', 'main.yml')['ad_structure_other']
q = enf['quarantine_ou'].split(',')[0][3:]
if not any(o['name'] == q and o.get('parent') == 'Tier 0' for o in ous):
    errors.append(f'the directory structure must build the {q} OU under Tier 0')

# (5)
inv = load('infra', 'ansible', 'inventories', 'datacenter', 'hosts.yml')
if reg['co_management']['site_server'] not in (inv.get('configmgr_site_servers', {}).get('hosts') or {}):
    errors.append('the site server must be in the inventory group configmgr_site_servers')
cov = load('infra', 'endpoint', 'coverage.yaml')
if not any('configmgr_site_servers' in c['groups'] and c.get('tier') == 'tier0' for c in cov['classes']):
    errors.append('the site server must be in a Tier 0 endpoint class')
for p in (('infra', 'identity', 'entra', 'device-compliance.tf'), ('infra', 'ansible', 'roles', 'configmgr_compliance', 'defaults', 'main.yml'),
          ('infra', 'ansible', 'enforce-device-compliance.yml')):
    if 'endpoint/device-compliance.yaml' not in read(*p):
        errors.append(f"{'/'.join(p)} must read the device compliance register")

# (6)
det = {d['name']: d['search'] for d in load('infra', 'splunk', 'detections', 'device-compliance.yaml')['detections']}
for name, codes in (('Privileged access workstation lost Tier 0 sign-in', [enf['events']['removed']]),
                    ('Privileged access workstation non-compliant for a day', [enf['events']['removed'], enf['events']['restored']])):
    s = det.get(name)
    if not s:
        errors.append(f'the detection {name!r} must exist')
    elif f'SourceName="{enf["event_source"]}"' not in s or any(f'EventCode={c}' not in s for c in codes):
        errors.append(f"{name!r} must search the enforcement job's events")
if f'"-{enf["reimage_after_hours"]}h"' not in det.get('Privileged access workstation non-compliant for a day', ''):
    errors.append('the day-long detection must match the reimage threshold')

# (7)
if 'infra/endpoint/device-compliance.yaml' not in cmp5:
    errors.append('CMP Section 5 must link the device compliance register')
if 'no AO exception allows one' not in cmp5 or '(F38)' not in cmp5 or '(F37)' not in cmp5:
    errors.append('CMP Section 5 must prohibit devices KESTREL does not own, with no exception, and name their paths F37 and F38')
isa = load('tools', 'interconnections', 'agreements.yaml')
for k in ('performer', 'parent-org'):
    a = next((v for v in isa.values() if isinstance(v, dict) and k in v), {}).get(k, {})
    if 'device posture' not in a.get('kestrel_controls', '') or 'compli' not in a.get('party_controls', '') + a.get('responsibilities', ''):
        errors.append(f'the {k} agreement must hold its devices to a posture check and to keeping them compliant')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'Device compliance: {len(checks)} CMP checks in one Configuration Manager baseline, {len(classes)} Intune policies '
      f'tied to the privileged filters, and failing workstations held outside {enf["silo"]}')
