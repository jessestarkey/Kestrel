"""Check KESTREL's execution and device control baseline. DI-5.1.1 to DI-5.1.5.

The rules:
  (1) Every vector the baseline blocks is an attack surface reduction rule the
      defender_endpoint role applies in block mode, and no rule left off is applied.
      Each rule left off gives its reason.
  (2) Allow-listing names a mode the execution_control role uses. Every coverage class is
      listed once, with its method or a reason it has none. A planned class says what
      remains. Each Windows scan path and RHEL trust path belongs to an inventory group of
      that system, and the playbook reaches exactly the hosts the sensor reaches.
  (3) Removable storage is denied on Windows hosts and in the VDI image, and RHEL blocks
      USB storage and Bluetooth. Every exception names its reason and its approval.
  (4) Cameras and microphones are off on Windows hosts and in the VDI image, and remote
      sessions redirect neither.
  (5) Edge blocks every extension, and allows exactly the approved ones, on hosts and in
      the VDI image. Each approval names its publisher, permissions, and Assets record. VS
      Code in the VDI image allows exactly what the IDE settings approve.
  (6) CMP Section 7 links this baseline.

Run from the repository root: python infra/endpoint/check_execution_control.py [baseline]
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ANS = os.path.join(ROOT, 'infra', 'ansible')
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'execution-control.yaml'), encoding='utf-8'))
# The test points EXEC_ROLE and EXEC_VDI at edited copies.
role = yaml.safe_load(open(os.environ.get('EXEC_ROLE') or os.path.join(ANS, 'roles', 'execution_control', 'defaults', 'main.yml'), encoding='utf-8'))
vdi = open(os.environ.get('EXEC_VDI') or os.path.join(ROOT, 'infra', 'images', 'vdi', 'harden-vdi.ps1'), encoding='utf-8').read()
de = yaml.safe_load(open(os.path.join(ANS, 'roles', 'defender_endpoint', 'defaults', 'main.yml'), encoding='utf-8'))
cov = yaml.safe_load(open(os.path.join(HERE, 'coverage.yaml'), encoding='utf-8'))
ide = json.load(open(os.path.join(HERE, 'ide', 'vscode-settings.json'), encoding='utf-8'))
remote = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'remote-access.yaml'), encoding='utf-8'))
CMP = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read()
errors = []


def plays(path):
    data = yaml.safe_load(open(os.path.join(ANS, path), encoding='utf-8'))
    return {h for p in data for h in (p['hosts'] if isinstance(p['hosts'], list) else p['hosts'].split(':'))}


# (1) Attack surface reduction.
asr = (de.get('defender_endpoint_windows_protection') or {}).get('asr_rules') or {}
for vector, guid in (reg.get('asr') or {}).get('blocked', {}).items():
    if (asr.get(guid) or {}).get('action') != 1:
        errors.append(f'{vector}: rule {guid} is not applied in block mode by the defender_endpoint role')
for r in (reg.get('asr') or {}).get('left_off') or []:
    if r.get('guid') in asr:
        errors.append(f"{r.get('rule')}: is left off here but the role applies it")
    if not r.get('reason'):
        errors.append(f"{r.get('rule')}: is left off without the reason")

# (2) Allow-listing.
ac = reg.get('app_control') or {}
if ac.get('mode') not in ('audit', 'enforce') or ac.get('mode') != role.get('execution_control_mode'):
    errors.append(f"allow-listing mode {ac.get('mode')!r} must be audit or enforce, as the execution_control role sets it")
listed = [c.get('class') for c in ac.get('classes') or []]
for c in cov.get('classes') or []:
    if listed.count(c['name']) != 1:
        errors.append(f"{c['name']}: a coverage class must be listed once under allow-listing")
for c in ac.get('classes') or []:
    if c.get('method') == 'none' and not c.get('reason'):
        errors.append(f"{c.get('class')}: has no allow-listing, without the reason")
    elif c.get('method') not in ('windows', 'rhel', 'none'):
        errors.append(f"{c.get('class')}: method must be windows, rhel, or none")
    if c.get('status') == 'planned' and not c.get('note'):
        errors.append(f"{c.get('class')}: is planned without saying what remains")
by_os = {'windows': set(), 'rhel': set()}
for c in cov.get('classes') or []:
    by_os['windows' if c.get('os') == 'windows' else 'rhel'] |= set(c.get('groups') or [])
if 'rhel9' in by_os['rhel']:
    by_os['rhel'] |= {'datacenter', 'alternate_site', 'kvm_hosts', 'app_hosts', 'veeam_hardened_repositories', 'image_builders'}
for k in (role.get('execution_control_wdac_scan_paths') or {}):
    if k not in by_os['windows']:
        errors.append(f'{k}: has App Control scan paths but is not a Windows group in the coverage baseline')
for k in (role.get('execution_control_fapolicyd_trust') or {}):
    if k not in by_os['rhel']:
        errors.append(f'{k}: has fapolicyd trust paths but is not a RHEL group in the coverage baseline')
if plays('set-execution-control.yml') != plays('onboard-defender.yml'):
    errors.append('set-execution-control.yml must reach exactly the hosts onboard-defender.yml reaches')

# (3) Device control.
policy = {(p['name'], p['data']) for p in role.get('execution_control_windows_policy') or []}
if ('Deny_All', 1) not in policy or not re.search(r"Name = 'Deny_All'; Value = 1", vdi):
    errors.append('removable storage must be denied on Windows hosts and in the VDI image')
dc = reg.get('device_control') or {}
mods = set(role.get('execution_control_rhel_blocked_modules') or [])
if not {'usb-storage', 'bluetooth'} <= mods or set(dc.get('rhel_modules') or []) != mods:
    errors.append('RHEL must block USB storage and Bluetooth, and the baseline must list the role\'s modules')
for e in dc.get('allowed_hosts') or []:
    if not e.get('reason') or not e.get('approval') or not e.get('allows'):
        errors.append(f"{e.get('host')}: a device control exception names what it allows, its reason, and its approval")

# (4) Cameras and microphones.
WANT = {'AllowCamera': 0, 'LetAppsAccessCamera': 2, 'LetAppsAccessMicrophone': 2, 'VideoCaptureAllowed': 0, 'AudioCaptureAllowed': 0}
for name in (reg.get('collaboration') or {}).get('windows') or []:
    if (name, WANT.get(name)) not in policy:
        errors.append(f'{name}: the execution_control role does not set it to {WANT.get(name)}')
    if not re.search(rf"Name = '{name}'; Value = {WANT.get(name)}\b", vdi):
        errors.append(f'{name}: the VDI image does not set it to {WANT.get(name)}')
if set(WANT) - set((reg.get('collaboration') or {}).get('windows') or []):
    errors.append(f'the baseline must turn off every camera and microphone setting, {sorted(WANT)}')
rdp = json.dumps(remote)
if '"camerastoredirect": "s:"' not in rdp:
    errors.append('remote sessions must redirect no camera')

# (5) Extensions.
ext = reg.get('extension_control') or {}
approved = [a.get('id') for a in (ext.get('edge') or {}).get('approved') or []]
if (ext.get('edge') or {}).get('blocklist') != '*' or "ExtensionInstallBlocklist' -Name '1' -Value '*'" not in vdi:
    errors.append('Edge must block every extension by default, on hosts and in the VDI image')
if sorted(role.get('execution_control_edge_extensions') or []) != sorted(approved):
    errors.append('the execution_control role must allow exactly the approved Edge extensions')
for a in (ext.get('edge') or {}).get('approved') or []:
    if not all(a.get(k) for k in ('id', 'publisher', 'permissions', 'assets_record')):
        errors.append(f"{a.get('id')}: an approved extension names its publisher, permissions, and Assets record")
m = re.search(r"-Name 'AllowedExtensions' -Value '([^']*)'", vdi)
if not m or json.loads(m.group(1)) != ide.get('extensions.allowed'):
    errors.append('the VDI image must allow exactly the VS Code extensions the IDE settings approve')

# (6) The CMP.
if 'infra/endpoint/execution-control.yaml' not in CMP.split('## 7. Endpoint Security Controls', 1)[-1].split('\n## ', 1)[0]:
    errors.append('CMP Section 7 must link the execution and device control baseline')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len((reg.get('asr') or {}).get('blocked', {}))} execution vectors blocked, allow-listing in {ac['mode']} mode across "
      f"{len(listed)} classes, removable media, cameras, and microphones off, and {len(approved)} Edge extensions approved")
