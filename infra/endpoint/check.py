"""Check KESTREL's endpoint coverage baseline. DI-5.2.1, DI-5.2.5, DI-5.3.2, DI-5.4.1,
DI-5.4.2, and DI-5.4.6 to DI-5.4.10.

The rules:
  (1) Every host in the inventory belongs to a class or an exclusion, and every group
      the baseline names exists. No Tier 0 host also sits in a lower tier's class.
  (2) The onboarding playbook reaches every host a class onboards at provisioning, and
      the RHEL image installs the sensor without onboarding it.
  (3) Every host sensor blocks, except payload vendor hosts, which run passive, and the
      container sensor, which detects and names the code that deploys it. The role keeps
      payload vendor hosts passive, and Windows refuses passive mode. EDR in block mode
      is on in the tenant, and Windows blocks with the attack surface reduction rules.
      DI-5.4.6.
  (4) File integrity monitoring watches exactly the Tier 0 classes' hosts, and its role
      watches the nShield software, the directory database, and CyberArk.
  (5) A Tier 0 class is scanned only by the Tier 0 scanner, and every other class by the
      general scanner or not at all, with a reason. Each scanner's safe exists at its
      tier. The rule base denies the general scanner Tier 0 at both sites before any
      rule lets it scan, and lets the Tier 0 scanner reach Tier 0 only.
  (6) Every class states how its boot is verified, with a status of in-place, planned,
      or pilot. In-place and pilot name the setting, and the file holds it. Planned and
      pilot say what remains. Both server image sources boot with Secure Boot and a vTPM,
      and the daily verification fails any host on either system that booted without
      Secure Boot or a TPM 2.0. DI-5.4.10.
  (7) Every exclusion gives its reason and what covers it instead. A sensor that is
      not yet in place says why.
  (8) Every class runs the behavioral engine in real time, or says why it has none or
      why it is not yet running. DI-5.2.1. The RHEL settings turn on behavior
      monitoring, cloud protection, automatic signature updates, scheduled scans, and
      blocking of unwanted applications, and never send every sample. Every Windows
      image and the PAWs apply the Defender Antivirus STIG.
  (9) Tamper protection blocks on every Windows class and audits on every Linux class,
      the only mode Microsoft offers there, and verification checks it on both. The Tier
      0 administrators' group owns the tenant setting through a Tier 0 role, the
      Security Team approves a change, and any other group whose role can change it is
      listed with its reason. DI-5.3.2.
  (10) The daily verification reaches every host the onboarding playbook reaches.
  (11) Device discovery runs in standard mode. Every data center and alternate site
      segment and every operating site zone is monitored or excluded with a reason, none
      twice, and the reconciliation playbook exists. DI-5.4.9.

Run from the repository root: python infra/endpoint/check.py [baseline]
"""
import os, re, sys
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
# The test points ENDPOINT_ROLES at an edited copy of the identity baseline.
roles = yaml.safe_load(open(os.environ.get('ENDPOINT_ROLES') or os.path.join(INFRA, 'identity', 'roles.yaml'), encoding='utf-8'))
# The test points ENDPOINT_DEFENDER at an edited copy of the sensor role's defaults.
DEFENDER = os.environ.get('ENDPOINT_DEFENDER') or os.path.join(ANS, 'roles', 'defender_endpoint', 'defaults', 'main.yml')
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
de = yaml.safe_load(open(DEFENDER, encoding='utf-8'))
for c in classes:
    s = c.get('sensor', {})
    mode = s.get('mode')
    if mode not in ('block', 'passive', 'detect'):
        errors.append(f"{c['name']}: its sensor mode must be block, passive, or detect, not {mode!r}")
    if mode == 'passive' and 'kestrel_payload_vendor' not in c.get('note', ''):
        errors.append(f"{c['name']}: only payload vendor hosts run passive")
    if mode == 'detect':
        f = s.get('file')
        if 'container' not in s.get('method', '').lower() or not f or not os.path.exists(os.path.join(ROOT, f)) or s.get('text', '\0') not in read(f):
            errors.append(f"{c['name']}: only the container sensor runs in detect mode, and it names the code that deploys it")
if de.get('defender_endpoint_enforcement') != 'real_time' or de.get('defender_endpoint_payload_vendor_enforcement') != 'passive':
    errors.append('the sensor role must run the engine in real time, and passive only for payload vendor hosts')
if 'kestrel_payload_vendor' not in read('infra/ansible/roles/defender_endpoint/templates/mdatp_managed.json.j2'):
    errors.append('the managed settings must read kestrel_payload_vendor')
if 'not (kestrel_payload_vendor' not in read('infra/ansible/roles/defender_endpoint/tasks/windows.yml'):
    errors.append('Windows must refuse passive mode without a STIG deviation')
if base.get('tenant', {}).get('edr_in_block_mode') is not True:
    errors.append('EDR in block mode must be on in the tenant from Phase 2, DI-5.4.6')
asr = (de.get('defender_endpoint_windows_protection') or {}).get('asr_rules') or {}
if not asr or any(r.get('action') != 1 for r in asr.values()):
    errors.append('Windows must block with its attack surface reduction rules, DI-5.4.6')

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
vl = read('infra/ansible/roles/defender_endpoint/tasks/verify_linux.yml')
vw = read('infra/ansible/roles/defender_endpoint/tasks/verify_windows.yml')
if not ('mokutil --sb-state' in vl and 'tpm_version_major' in vl and 'Confirm-SecureBootUEFI' in vw and 'Win32_Tpm' in vw):
    errors.append('the daily verification must check Secure Boot and the TPM on RHEL and on Windows')
if de.get('defender_endpoint_require_boot_integrity') is not True or de.get('defender_endpoint_tpm_major_version') != 2:
    errors.append('the sensor role must require Secure Boot and a TPM 2.0 on every host it verifies')

# (7) Exclusions and sensors not yet in place.
for x in excluded:
    if not x.get('reason') or not x.get('covered_by'):
        errors.append(f"{x.get('name')}: an exclusion gives its reason and what covers it")
for c in classes:
    s = c.get('sensor') or {}
    if s.get('status') and not s.get('note'):
        errors.append(f"{c['name']}: a sensor not yet in place says why")

# (8) The behavioral engine. DI-5.2.1.
for c in classes:
    am = c.get('antimalware') or {}
    if am.get('engine') not in ('real_time', 'none'):
        errors.append(f"{c['name']}: its engine must run in real time, or be none with a reason")
    if (am.get('engine') == 'none' or am.get('status')) and not am.get('note'):
        errors.append(f"{c['name']}: an engine that is not running says why")
    if c.get('sensor', {}).get('mode') == 'passive' and 'kestrel_payload_vendor' not in am.get('note', ''):
        errors.append(f"{c['name']}: a passive sensor's engine notes the payload vendor hosts it applies to")
ls = de.get('defender_endpoint_linux_settings') or {}
av, cloud = ls.get('antivirusEngine') or {}, ls.get('cloudService') or {}
threats = {x['key']: x['value'] for x in av.get('threatTypeSettings') or []}
if av.get('behaviorMonitoring') != 'enabled' or av.get('scheduledScan') != 'enabled':
    errors.append('the RHEL engine must turn on behavior monitoring and scheduled scans')
if threats.get('potentially_unwanted_application') != 'block':
    errors.append('the RHEL engine must block potentially unwanted applications')
if not (cloud.get('enabled') and cloud.get('automaticDefinitionUpdateEnabled')):
    errors.append('the RHEL engine must use cloud protection and update its signatures automatically')
if cloud.get('automaticSampleSubmissionConsent') not in ('none', 'safe'):
    errors.append('the RHEL engine may send only safe samples, never documents that could carry CUI')
for f in ('infra/ansible/image-windows-server.yml', 'infra/ansible/harden-paw.yml'):
    if 'Defender Antivirus STIG' not in read(f):
        errors.append(f'{f}: must apply the Defender Antivirus STIG GPOs')

# (9) Tamper protection. DI-5.3.2.
tp = base.get('tenant', {}).get('tamper_protection') or {}
for c in classes:
    want = {'windows': 'block', 'rhel': 'audit', 'linux': 'audit'}.get(c.get('os'))
    if want is None:
        errors.append(f"{c['name']}: names no operating system the baseline knows")
    elif c.get('antimalware', {}).get('engine') == 'real_time' and c['antimalware'].get('tamper') != want:
        errors.append(f"{c['name']}: tamper protection on {c['os']} must be {want}")
if tp.get('windows') is not True or tp.get('linux') != 'audit':
    errors.append('tamper protection must be on in the tenant for Windows, and audit on Linux')
health = de.get('defender_endpoint_linux_health') or {}
if health.get('tamper_protection') != '"audit"' or 'real_time_protection_enabled' not in health or 'behavior_monitoring' not in health:
    errors.append('verification must check tamper protection, real-time protection, and behavior monitoring on RHEL')
if not {'IsTamperProtected', 'RealTimeProtectionEnabled', 'BehaviorMonitorEnabled'} <= set(de.get('defender_endpoint_windows_health') or []):
    errors.append('verification must check tamper protection, real-time protection, and behavior monitoring on Windows')
CAN_CHANGE = {'entra/Global Administrator', 'entra/Security Administrator', 'entra/Security Operator'}
groups_by = {g['group']: g for g in roles['groups']}
owner = groups_by.get(tp.get('owner'), {})
if owner.get('tier') != 'tier0' or 'entra/Security Administrator' not in owner.get('roles', []):
    errors.append('the tamper protection owner must be a Tier 0 group holding Security Administrator')
if tp.get('change_approval') != 'Security Team':
    errors.append('a tamper protection change needs the Security Team\'s approval')
interim = {h['group']: h for h in tp.get('interim_holders') or []}
for g in roles['groups']:
    if CAN_CHANGE & set(g['roles']) and g['group'] != tp.get('owner'):
        h = interim.get(g['group'])
        if not h or not str(h.get('reason') or '').strip():
            errors.append(f"{g['group']}: its role can change tamper protection, so it must be the owner or an interim holder with a reason")

# (10) Verification.
verify_hosts, _ = pattern_hosts(base.get('verification') or base['playbooks']['sensor'])
if verify_hosts != sensor_hosts:
    errors.append(f'the verification playbook reaches {sorted(verify_hosts ^ sensor_hosts)} differently from onboarding')

# (11) Device discovery. DI-5.4.9.
dd = base.get('tenant', {}).get('device_discovery') or {}
seg = yaml.safe_load(open(os.path.join(INFRA, 'network', 'segments.yaml'), encoding='utf-8'))['segments']
known = {x['id'] for x in seg}
if dd.get('mode') != 'standard':
    errors.append('device discovery must run in standard mode')
placed = list(dd.get('monitored') or [])
for x in dd.get('excluded') or []:
    if not str(x.get('reason') or '').strip():
        errors.append(f"{x.get('segments')}: an excluded network gives its reason")
    placed += x.get('segments') or []
for sid in sorted(set(placed) - known):
    errors.append(f'{sid}: device discovery names a segment the segment plan does not have')
for sid in sorted(known - set(placed)):
    errors.append(f'{sid}: device discovery neither monitors nor excludes it')
for sid in sorted({x for x in placed if placed.count(x) > 1}):
    errors.append(f'{sid}: device discovery places it twice')
if not dd.get('playbook') or not os.path.exists(os.path.join(ROOT, dd['playbook'])):
    errors.append('device discovery names a reconciliation playbook that exists')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
pilots = sum(1 for c in classes if c.get('boot', {}).get('status') == 'pilot')
print(f'{len(classes)} endpoint classes and {len(excluded)} exclusions cover all {len(all_hosts)} inventory hosts, '
      f'{len(watched)} Tier 0 hosts under file integrity monitoring and the Tier 0 scanner, '
      f'sensors blocking with the engine in real time and tamper protection on, '
      f'boot integrity checked daily, and {pilots} boot setting awaiting a pilot')
