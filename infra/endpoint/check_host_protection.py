"""Check KESTREL's host protection register. DI-5.2.2 to DI-5.2.4, DI-5.3.1, DI-5.3.3, and
DI-5.3.4.

The rules:
  (1) Each protection names its activity and says what it does on Windows and on RHEL.
      A mode other than block gives the reason and what covers the rest.
  (2) On Windows, the defender_endpoint role blocks with controlled folder access and
      network protection, allows network protection on servers, turns on every exploit
      mitigation the register lists, and runs virtualization-based security, memory
      integrity, and Credential Guard with Secure Boot as the platform requirement.
  (3) On RHEL, the role's verification reads the STIG's kernel exploit settings, SELinux
      enforcing, and kernel lockdown, and no STIG deviation deselects a rule the register
      relies on.
  (4) Every host in an agentable coverage class takes host firewall ports from at least
      one group of its own operating system, and the firewall playbook reaches it.
  (5) Every firewall group exists in the inventory, names an asset type the service
      restriction policy defines, and opens only ports that asset type offers.
  (6) Both systems deny inbound by default, and the daily verification reads both.
  (7) A browser allowlist in place names its file, and a planned one says what remains.
      The web content filtering policy blocks at least one category.
  (8) CMP Section 7 points to this register.

Run from the repository root: python infra/endpoint/check_host_protection.py [register]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ANS = os.path.join(ROOT, 'infra', 'ansible')
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'host-protection.yaml'), encoding='utf-8'))
# The test points HOST_PROTECTION_DEFENDER at an edited copy of the role's defaults.
de = yaml.safe_load(open(os.environ.get('HOST_PROTECTION_DEFENDER') or os.path.join(ROOT, reg['settings']), encoding='utf-8'))
coverage = yaml.safe_load(open(os.path.join(HERE, 'coverage.yaml'), encoding='utf-8'))
policy = yaml.safe_load(open(os.path.join(ROOT, reg['firewall']['policy']), encoding='utf-8'))
inv = yaml.safe_load(open(os.path.join(ANS, 'inventories', 'datacenter', 'hosts.yml'), encoding='utf-8'))
stig = yaml.safe_load(open(os.path.join(ANS, 'roles', 'stig_rhel9', 'defaults', 'main.yml'), encoding='utf-8'))
errors = []


def read(rel):
    return open(os.path.join(ROOT, rel), encoding='utf-8').read()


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

# (1) Each protection on each system.
for name, p in (reg.get('protections') or {}).items():
    if not re.fullmatch(r'DI-5\.[23]\.\d+', str(p.get('activity'))):
        errors.append(f'{name}: names no activity')
    for osname in ('windows', 'rhel'):
        e = p.get(osname) or {}
        if e.get('mode') not in ('block', 'detect', 'none'):
            errors.append(f'{name}: its {osname} mode must be block, detect, or none')
        elif e['mode'] != 'block' and not (e.get('reason') and e.get('covered_by')):
            errors.append(f'{name}: a {osname} mode of {e["mode"]} gives its reason and what covers the rest')
for need in ('controlled_folders', 'network_protection', 'web_protection', 'exploit_protection', 'isolation'):
    if need not in (reg.get('protections') or {}):
        errors.append(f'{need}: the register must say what it does on each system')

# (2) Windows.
wp = de.get('defender_endpoint_windows_protection') or {}
if wp.get('controlled_folder_access') != 1:
    errors.append('controlled folder access must block (1) on Windows')
if wp.get('network_protection') != 1 or wp.get('network_protection_on_server') != 1:
    errors.append('network protection must block (1) on Windows, servers included')
ep = wp.get('exploit_protection') or {}
for k in ('dep', 'bottom_up_aslr', 'high_entropy_aslr', 'cfg', 'sehop'):
    if ep.get(k) is not True:
        errors.append(f'exploit protection must turn on {k} system-wide')
iso = wp.get('isolation') or {}
if iso.get('vbs') != 1 or iso.get('memory_integrity') != 1 or iso.get('credential_guard') not in (1, 2):
    errors.append('Windows must run virtualization-based security, memory integrity, and Credential Guard')
if iso.get('platform_security') != 1:
    errors.append('virtualization-based security must require Secure Boot only, since Azure virtual machines do not run it with DMA protection')
if set(iso.get('credential_guard_except') or []) - {'domain_controllers'}:
    errors.append('Credential Guard may be left off only on the domain controllers')
for gname, f in (wp.get('protected_folders') or {}).items():
    if gname not in groups or not f.get('folders'):
        errors.append(f'{gname}: protected folders must name an inventory group and its folders')

# (3) RHEL.
lp = de.get('defender_endpoint_linux_protection') or {}
if (lp.get('sysctl') or {}).get('kernel.randomize_va_space') != '2':
    errors.append('RHEL must run full address space layout randomization')
if lp.get('selinux') != 'Enforcing' or lp.get('lockdown') != 'integrity':
    errors.append('RHEL must run SELinux enforcing and kernel lockdown in integrity mode')
deviated = {d['rule'] for d in (stig.get('stig_rhel9_common_deviations') or []) + (stig.get('stig_rhel9_deviations') or [])}
for name, p in (reg.get('protections') or {}).items():
    for rule in (p.get('rhel') or {}).get('stig_rules') or []:
        if rule in deviated:
            errors.append(f'{name}: relies on {rule}, which a STIG deviation deselects')
vpl = read('infra/ansible/roles/defender_endpoint/tasks/verify_protection_linux.yml')
if not all(t in vpl for t in ('sysctl -n', 'getenforce', '/sys/kernel/security/lockdown')):
    errors.append('the RHEL verification must read the kernel exploit settings, SELinux, and kernel lockdown')
if 'verify_protection_linux.yml' not in read('infra/ansible/roles/defender_endpoint/tasks/verify.yml'):
    errors.append('the daily verification must include the RHEL protection checks')

# (4) and (5) The host firewall.
fw = reg.get('firewall') or {}
fwg = fw.get('groups') or {}
types = {t['id']: t for t in policy['asset_types']}


def expand(ports):
    out = set()
    for p in ports:
        proto, rng = p.split('/')
        out.add((proto, rng))
    return out


for gname, e in fwg.items():
    if gname not in groups:
        errors.append(f'{gname}: a firewall group the inventory does not have')
    t = types.get(e.get('asset_type'))
    if not t:
        errors.append(f'{gname}: names no asset type the service restriction policy defines')
        continue
    offered = expand(p for s in t.get('services') or [] for p in s['ports'])
    for p in sorted(expand(e.get('ports') or []) - offered):
        errors.append(f'{gname}: opens {p[0]}/{p[1]}, which the {t["id"]} asset type does not offer')
    if e.get('os') not in ('windows', 'rhel'):
        errors.append(f'{gname}: its os must be windows or rhel')
plays = yaml.safe_load(read(fw.get('playbook', 'infra/ansible/set-host-firewall.yml')))
reached = set().union(*(groups.get(g, set()) for g in plays[0]['hosts']))
for c in coverage.get('classes') or []:
    osname = {'windows': 'windows', 'rhel': 'rhel'}.get(c.get('os'))
    if not osname or not c.get('groups'):
        continue
    for h in sorted(set().union(*(groups.get(g, set()) for g in c['groups']))):
        mine = [g for g, e in fwg.items() if h in groups.get(g, set()) and e.get('os') == osname]
        if not mine:
            errors.append(f'{h}: in {c["name"]} but in no firewall group of its system')
        if h not in reached:
            errors.append(f'{h}: the firewall playbook does not reach it')

# (6) Default deny on both systems, read back daily.
if fw.get('windows_default_inbound') != 'Block' or fw.get('rhel_default_zone') != 'drop':
    errors.append('both systems must deny inbound by default')
if 'DefaultInboundAction' not in read('infra/ansible/roles/defender_endpoint/files/verify-protection.ps1') or '--get-default-zone' not in vpl:
    errors.append('the daily verification must read each system\'s default inbound action')

# (7) Web protection.
for b in reg.get('browser_allowlists') or []:
    if b.get('status') == 'in-place' and not (b.get('file') and os.path.exists(os.path.join(ROOT, b['file']))):
        errors.append(f"{b.get('class')}: an allowlist in place names the file that holds it")
    if b.get('status') == 'planned' and not (b.get('note') and b.get('allowed')):
        errors.append(f"{b.get('class')}: a planned allowlist lists its sites and says what remains")
    if b.get('status') not in ('in-place', 'planned'):
        errors.append(f"{b.get('class')}: an allowlist is in-place or planned")
if not (reg.get('web_content_filtering') or {}).get('blocked_categories'):
    errors.append('the web content filtering policy must block at least one category')

# (8) The CMP.
cmp_text = read('tools/github/wiki/Configuration-Management-Plan.md')
if 'infra/endpoint/host-protection.yaml' not in cmp_text:
    errors.append('CMP Section 7 must point to infra/endpoint/host-protection.yaml')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(reg['protections'])} host protections on Windows and RHEL, and {len(fwg)} firewall groups "
      f"opening only the ports their asset types offer, with default deny on both systems")
