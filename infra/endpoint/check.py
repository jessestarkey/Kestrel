"""Check KESTREL's endpoint coverage baseline. DI-5.4.1, DI-5.4.2, DI-5.4.7, DI-5.4.8,
and DI-5.4.10.

The rules:
  (1) Every host in the inventory belongs to a class or an exclusion, and every group
      the baseline names exists. No Tier 0 host also sits in a lower tier's class.
  (2) The onboarding playbook reaches every host a class onboards at provisioning, and
      the RHEL image installs the sensor without onboarding it.
  (3) Every sensor runs in audit or passive mode. Passive is for payload vendor hosts
      only, the role keeps them passive, and Windows refuses passive mode. EDR in block
      mode stays off in the tenant until DI-5.4.6 is done.
  (4) File integrity monitoring watches exactly the Tier 0 classes' hosts, and its role
      watches the nShield software, the directory database, and CyberArk.
  (5) A Tier 0 class is scanned only by the Tier 0 scanner, and every other class by the
      general scanner or not at all, with a reason. Each scanner's safe exists at its
      tier. The rule base denies the general scanner Tier 0 at both sites before any
      rule lets it scan, and lets the Tier 0 scanner reach Tier 0 only.
  (6) Every class states how its boot is verified, with a status of in-place, planned,
      or pilot. In-place and pilot name the setting, and the file holds it. Planned and
      pilot say what remains. Both server image sources boot with Secure Boot and a vTPM.
  (7) Every exclusion gives its reason and what covers it instead. A sensor that is
      not yet in place says why.

Run from the repository root: python infra/endpoint/check.py [baseline]
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INFRA = os.path.join(ROOT, 'infra')
ANS = os.path.join(INFRA, 'ansible')
base = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'coverage.yaml'), encoding='utf-8'))
# The test points ENDPOINT_RULEBASE at an edited copy of the rule base.
rb = yaml.safe_load(open(os.environ.get('ENDPOINT_RULEBASE') or os.path.join(INFRA, 'network', 'rulebase.yaml'), encoding='utf-8'))
inv = yaml.safe_load(open(os.path.join(ANS, 'inventories', 'datacenter', 'hosts.yml'), encoding='utf-8'))
priv = yaml.safe_load(open(os.path.join(INFRA, 'identity', 'privileged.yaml'), encoding='utf-8'))
status = json.load(open(os.path.join(ROOT, 'tools', 'ssp', 'status.json'), encoding='utf-8'))['status']
errors = []
classes = base.get('classes') or []
excluded = base.get('excluded') or []


def read(rel):
    return open(os.path.join(ROOT, rel), encoding='utf-8').read()


# The inventory's groups and the hosts each holds, children included.
groups = {}


def walk(name, body):
    body = body or {}
    hosts = set((body.get('hosts') or {}).keys())
    for child, cbody in (body.get('children') or {}).items():
        hosts |= walk(child, cbody)
    groups[name] = groups.get(name, set()) | hosts
    return hosts


for g, body in inv.items():
    walk(g, body)
all_hosts = set().union(*groups.values())


def hosts_of(names):
    return set().union(set(), *(groups.get(n, set()) for n in names))


def pattern_hosts(playbook):
    plays = yaml.safe_load(read(playbook))
    h = plays[0]['hosts']
    return hosts_of(h if isinstance(h, list) else h.split(':')), plays


# (1) Inventory.
named = [g for c in classes for g in c.get('groups', [])] + [g for x in excluded for g in x.get('groups', [])]
for g in named:
    if g not in groups:
        errors.append(f'{g}: the baseline names a group the inventory does not have')
for h in sorted(all_hosts - hosts_of(named)):
    errors.append(f'{h}: in the inventory but in no class or exclusion')
tier0 = hosts_of([g for c in classes if c.get('tier') == 'tier0' for g in c.get('groups', [])])
lower = hosts_of([g for c in classes if c.get('tier') != 'tier0' for g in c.get('groups', [])])
for h in sorted(tier0 & lower):
    errors.append(f'{h}: a Tier 0 host also sits in a lower tier class')

# (2) Onboarding.
sensor_hosts, _ = pattern_hosts(base['playbooks']['sensor'])
for c in classes:
    method = c.get('sensor', {}).get('method', '')
    if 'at provisioning' in method:
        for h in sorted(hosts_of(c.get('groups', [])) - sensor_hosts):
            errors.append(f"{h}: {c['name']} onboards at provisioning, but the onboarding playbook does not reach it")
image = yaml.safe_load(read('infra/ansible/image-rhel9.yml'))[0]
in_image = [r for r in image.get('roles', []) if isinstance(r, dict) and r.get('role') == 'defender_endpoint']
if any(c.get('sensor', {}).get('method', '').startswith('image') for c in classes):
    if not in_image or in_image[0].get('vars', {}).get('defender_endpoint_onboard') is not False:
        errors.append('the RHEL image must install the sensor with defender_endpoint_onboard false, so no server shares its identity')

# (3) Modes.
de = yaml.safe_load(read('infra/ansible/roles/defender_endpoint/defaults/main.yml'))
for c in classes:
    mode = c.get('sensor', {}).get('mode')
    if mode not in ('audit', 'passive'):
        errors.append(f"{c['name']}: its sensor mode must be audit or passive in Phase 1, not {mode!r}")
    if mode == 'passive' and 'kestrel_payload_vendor' not in c.get('note', ''):
        errors.append(f"{c['name']}: only payload vendor hosts run passive")
if de.get('defender_endpoint_enforcement') != 'real_time' or de.get('defender_endpoint_payload_vendor_enforcement') != 'passive':
    errors.append('the sensor role must run the engine in real time, and passive only for payload vendor hosts')
if 'kestrel_payload_vendor' not in read('infra/ansible/roles/defender_endpoint/templates/mdatp_managed.json.j2'):
    errors.append('the managed settings must read kestrel_payload_vendor')
if 'not (kestrel_payload_vendor' not in read('infra/ansible/roles/defender_endpoint/tasks/windows.yml'):
    errors.append('Windows must refuse passive mode without a STIG deviation')
if status.get('DI-5.4.6') != 'Done' and base.get('tenant', {}).get('edr_in_block_mode') is not False:
    errors.append('EDR in block mode stays off until DI-5.4.6 is done')

# (4) File integrity.
fim_hosts, _ = pattern_hosts(base['playbooks']['integrity'])
watched = hosts_of([g for c in classes if c.get('integrity') for g in c.get('groups', [])])
for c in classes:
    if c.get('tier') == 'tier0' and not c.get('integrity'):
        errors.append(f"{c['name']}: a Tier 0 class needs file integrity monitoring")
if fim_hosts != watched:
    errors.append(f'the integrity playbook reaches {sorted(fim_hosts ^ watched)} differently from the baseline')
fi = yaml.safe_load(read('infra/ansible/roles/file_integrity/defaults/main.yml'))
paths = ' '.join(fi.get('file_integrity_windows_paths', []))
for need in ('NTDS', 'CyberArk'):
    if need not in paths:
        errors.append(f'file integrity monitoring must watch {need} on Windows')
if '/opt/nfast' not in [p['path'] for p in fi.get('file_integrity_aide_paths', [])]:
    errors.append('AIDE must watch the nShield software, /opt/nfast')

# (5) Scanning.
safes = {s['name']: s for s in priv['cyberark']['safes']}
scanners = base.get('scanners', {})
for key, want in (('general', 'tier1'), ('tier0', 'tier0')):
    sc = scanners.get(key) or {}
    if safes.get(sc.get('safe'), {}).get('tier') != want:
        errors.append(f'the {key} scanner must use a {want} CyberArk safe')
    if sc.get('address') not in rb['addresses']:
        errors.append(f'the {key} scanner has no address in the rule base')
for c in classes:
    want = 'tier0' if c.get('tier') == 'tier0' else 'general'
    got = c.get('scanner')
    if got == 'none':
        if c.get('tier') == 'tier0' or not c.get('scanner_reason'):
            errors.append(f"{c['name']}: an unscanned class must be outside Tier 0 and give its reason")
    elif got != want:
        errors.append(f"{c['name']}: must be scanned by the {want} scanner, not {got!r}")
gen = scanners.get('general', {}).get('address')
t0 = scanners.get('tier0', {}).get('address')
rules = rb['rules']
deny = next((i for i, r in enumerate(rules) if r['action'] == 'deny' and gen in r['source'] and {'dc-tier0', 'alt-tier0'} <= set(r['destination'])), None)
allow = [i for i, r in enumerate(rules) if r['action'] == 'allow' and gen in r['source']]
if deny is None or any(i < deny for i in allow):
    errors.append('the rule base must deny the general scanner Tier 0 at both sites before any rule lets it scan')
for r in rules:
    if r['action'] == 'allow' and t0 in r['source'] and not set(r['destination']) <= {'dc-tier0', 'alt-tier0'}:
        errors.append(f"{r['name']}: the Tier 0 scanner may reach Tier 0 only")
if not any(r['action'] == 'allow' and t0 in r['source'] for r in rules):
    errors.append('no rule lets the Tier 0 scanner reach Tier 0')

# (6) Boot integrity.
for c in classes:
    b = c.get('boot') or {}
    if not b.get('method'):
        errors.append(f"{c['name']}: states no boot integrity method")
    if b.get('status') not in ('in-place', 'planned', 'pilot'):
        errors.append(f"{c['name']}: boot status must be in-place, planned, or pilot")
    if b.get('status') in ('in-place', 'pilot'):
        v = b.get('verify') or {}
        if not v.get('file') or not os.path.exists(os.path.join(ROOT, v['file'])) or v.get('text', '\0') not in read(v['file']):
            errors.append(f"{c['name']}: its boot setting is not in {v.get('file')}")
    if b.get('status') in ('planned', 'pilot') and not b.get('note'):
        errors.append(f"{c['name']}: a {b.get('status')} boot setting says what remains")
pkr = read('infra/images/servers.pkr.hcl')
if len(re.findall(r'^\s*vtpm\s*=\s*true', pkr, re.M)) < 2 or len(re.findall(r'efi_firmware_code\s*=\s*var\.ovmf_code', pkr)) < 2 or 'secboot' not in pkr:
    errors.append('both server image sources must boot with Secure Boot firmware and a vTPM')

# (7) Exclusions and sensors not yet in place.
for x in excluded:
    if not x.get('reason') or not x.get('covered_by'):
        errors.append(f"{x.get('name')}: an exclusion gives its reason and what covers it")
for c in classes:
    s = c.get('sensor') or {}
    if s.get('status') and not s.get('note'):
        errors.append(f"{c['name']}: a sensor not yet in place says why")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
pilots = sum(1 for c in classes if c.get('boot', {}).get('status') == 'pilot')
print(f'{len(classes)} endpoint classes and {len(excluded)} exclusions cover all {len(all_hosts)} inventory hosts, '
      f'{len(watched)} Tier 0 hosts under file integrity monitoring and the Tier 0 scanner, '
      f'sensors in audit or passive mode, and {pilots} boot setting awaiting its pilot')
