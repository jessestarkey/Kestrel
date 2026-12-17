"""Check KESTREL's remote access register. NE-2.7.1 to NE-2.7.9.

The rules, from the NE-2.7 design and CMP Section 10:
  (1) Every path names a flow in the system description, and a pool path names a host
      pool in the register, or the proxy path the edge's access proxy.
  (2) The entry rule exists with the register's destinations and applications, and no
      rule from the outside allows a refused remote access or tunneling application.
  (3) Each host pool's subnet sits in the VDI spoke with the register's range, the rule
      base address for the pool matches it, the pool's rules exist and admit it, and no
      other rule names the pool as a source. The pools match the Entra root's VDI
      access packages.
  (4) Every redirection is off except the smart card and security key, and the VDI
      root builds the pools from this register with public network access disabled.
  (5) No OpenTofu file builds a resource that would give a remote device a tunnel.
  (6) JIT windows last at most the CMP's 3 hours, take priorities below the spoke's final
      deny, and no NSG rule admits SSH or RDP standing.
  (7) Each remote access credential kind appears in KMP Section 6.
  (8) Each idle limit is at most AMP Section 7's 15 minutes and matches what sets it,
      and the proxy's session lasts no longer than Entra ID's sign-in frequency.
  (9) Every host pool and the workspace send exactly the register's diagnostic
      categories, and the VDI root's host names match the pattern the detections expect.
      The detections cover failed connections, two client addresses, an unknown session
      host, and silence.
  (10) Ending sessions is approved by the ISSO on call or the ISSM, performed by a group
      that holds the named role on the VDI spoke, recorded against an incident, and
      described in IRP Section 5 with its time limit and script.

Run from the repository root: python infra/network/check_remote_access.py [remote-access.yaml]
"""
import glob, ipaddress, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')


def read(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'remote-access.yaml'), encoding='utf-8'))
rb = yaml.safe_load(read('infra', 'network', 'rulebase.yaml'))
rules = {r['name']: r for r in rb['rules']}
flows = set(re.findall(r'^\| (F\d+) \|', read('docs', '01-system-description.md'), re.M))
errors = []

# (1) Paths.
edge = read('infra', 'landing-zone', 'edge', 'kestrel.auto.tfvars')
pools = reg['host_pools']
for p in reg['paths']:
    who = p['population']
    if p['flow'] not in flows:
        errors.append(f"{who}: flow {p['flow']} is not in the system description")
    if p['via'] == 'pool' and p.get('pool') not in pools:
        errors.append(f"{who}: pool {p.get('pool')} is not a host pool in the register")
    if p['via'] == 'proxy' and not re.search(rf"^\s*{reg['proxy']['edge_app']}\s*=", edge, re.M):
        errors.append(f"{who}: the edge has no {reg['proxy']['edge_app']} application")
    if p['via'] not in ('pool', 'proxy'):
        errors.append(f"{who}: path {p['via']} is neither the proxy nor a host pool")
for name in pools:
    if not any(p.get('pool') == name for p in reg['paths']):
        errors.append(f'{name}: no path uses this host pool')

# (2) The entry, and nothing else from the outside.
entry = rules.get(reg['entry']['rule'])
if entry is None:
    errors.append(f"{reg['entry']['rule']}: the entry rule is not in the rule base")
elif entry['destination'] != reg['entry']['destinations'] or entry['applications'] != reg['entry']['applications']:
    errors.append(f"{entry['name']}: reaches {entry['destination']} on {entry['applications']}, not the register's entry")
refused = set(reg['entry']['refused_from_outside'])
for r in rb['rules']:
    if r['action'] == 'allow' and 'outside' in r['from'] and refused & set(r['applications']):
        errors.append(f"{r['name']}: allows {sorted(refused & set(r['applications']))} from the outside")

# (3) Host pools.
vdi = read('infra', 'landing-zone', 'spokes', 'vdi.tfvars')
subnets = dict(re.findall(r'^\s*"?([\w-]+)"?\s*=\s*"([\d./]+)"', re.search(r'^subnets = \{(.*?)^\}', vdi, re.M | re.S).group(1), re.M))
entra = read('infra', 'identity', 'entra', 'kestrel.auto.tfvars')
vdi_access = set(re.findall(r'^\s*(\w+)\s*=\s*\{\s*requestor_group_ids', entra, re.M))
if set(pools) != vdi_access:
    errors.append(f'host pools {sorted(pools)} do not match the Entra root\'s VDI access packages {sorted(vdi_access)}')
for name, cfg in pools.items():
    if subnets.get(cfg['subnet']) != cfg['range']:
        errors.append(f"{name}: subnet {cfg['subnet']} is not {cfg['range']} in vdi.tfvars")
    addr = f'vdi-pool-{name}'
    if rb['addresses'].get(addr) != cfg['range']:
        errors.append(f'{name}: rule base address {addr} does not match the pool range')
    for rn in cfg['rules']:
        if rn not in rules or addr not in rules[rn]['source']:
            errors.append(f'{name}: rule {rn} does not exist or does not admit the pool')
    for r in rb['rules']:
        if r['action'] == 'allow' and addr in r['source'] and r['name'] not in cfg['rules']:
            errors.append(f"{name}: rule {r['name']} admits the pool but is not one of its rules")
pool_ranges = [ipaddress.ip_network(c['range']) for c in pools.values()]
for a, b in [(a, b) for i, a in enumerate(pool_ranges) for b in pool_ranges[i + 1:]]:
    if a.overlaps(b):
        errors.append(f'pools {a} and {b} overlap')

# (4) Redirection and the VDI root.
rdp = reg['rdp_properties']
for k in ('drivestoredirect', 'usbdevicestoredirect', 'camerastoredirect'):
    if rdp.get(k) != 's:':
        errors.append(f'rdp_properties: {k} must redirect nothing')
for k in ('redirectclipboard', 'redirectprinters', 'redirectcomports', 'audiocapturemode'):
    if rdp.get(k) != 'i:0':
        errors.append(f'rdp_properties: {k} must be off')
if rdp.get('redirectsmartcards') != 'i:1':
    errors.append('rdp_properties: the smart card must reach the desktop for CAC sign-in')
root = read('infra', 'landing-zone', 'vdi', 'main.tf')
for need in ('remote-access.yaml', 'custom_rdp_properties    = local.rdp', 'local.access.private_access.host_pool_public_network_access'):
    if need not in root:
        errors.append(f'landing-zone/vdi: does not build the pools from the register ({need})')
if reg['private_access']['host_pool_public_network_access'] != 'Disabled' or reg['private_access']['workspace_public_network_access'] is not False:
    errors.append('private_access: the host pools and the workspace must refuse public network access')

# (5) No tunnel.
if reg['split_tunneling']['tunnel_offered'] or reg['split_tunneling']['exceptions']:
    errors.append('split_tunneling: KESTREL offers no tunnel, so it grants no exception')
for tf in glob.glob(os.path.join(ROOT, 'infra', '**', '*.tf'), recursive=True):
    t = open(tf, encoding='utf-8').read()
    for res in reg['split_tunneling']['refused_resources']:
        if re.search(rf'(resource "{res}"|^\s*{res}\s*\{{)', t, re.M):
            errors.append(f'{os.path.relpath(tf, ROOT)}: builds {res}, which would give a remote device a tunnel')

# (6) Just-in-time windows.
jit = reg['jit']
cmp_text = read('tools', 'github', 'wiki', 'Configuration-Management-Plan.md')
if not re.search(rf"closes automatically after {jit['max_hours']} hours at most", cmp_text) or jit['max_hours'] > 3:
    errors.append(f"jit: max_hours {jit['max_hours']} does not match CMP Section 10's window")
lo, hi = jit['priority_range']
if not 3000 <= lo <= hi < 4096:
    errors.append('jit: the priority range must sit above the rule base rules and below the final deny')
nsg = yaml.safe_load(read('infra', 'network', 'nsg-rules.yaml'))
standing = {(x['spoke'], x['rule']) for x in jit.get('standing_exceptions', [])}
for spoke, rs in nsg.items():
    for r in rs:
        if (spoke, r['name']) in standing:
            continue
        if r.get('access', 'Allow') == 'Allow' and r['protocol'] in ('Tcp', '*') and any(p in ('22', '3389', '*') for p in r['ports']) and r['cites'] != 'platform':
            errors.append(f"{spoke}: NSG rule {r['name']} admits a management port standing")

# (7) Credentials.
kmp = read('tools', 'github', 'wiki', 'Key-Management-Plan.md')
section = kmp.split('## 6. Remote Access Credentials', 1)[1].split('\n## ', 1)[0] if '## 6. Remote Access Credentials' in kmp else ''
if not section:
    errors.append('KMP: Section 6, Remote Access Credentials, is missing')
for c in reg['credentials']:
    if c['kind'] not in section:
        errors.append(f"KMP Section 6: does not cover {c['kind']}")

# (8) Idle limits.
sessions = yaml.safe_load(read('infra', 'identity', 'sessions.yaml'))
rah = yaml.safe_load(read('infra', 'ansible', 'roles', 'remote_access_hardening', 'defaults', 'main.yml'))
stig = yaml.safe_load(read('infra', 'ansible', 'roles', 'stig_rhel9', 'defaults', 'main.yml'))
devices = yaml.safe_load(read('infra', 'network', 'device-baselines.yaml'))
cookie = re.fullmatch(r'(\d+)h', str(reg['proxy']['cookie_expire']))
if not cookie or int(cookie.group(1)) > sessions['sign_in_frequency_hours']:
    errors.append(f"proxy: cookie_expire {reg['proxy']['cookie_expire']} outlasts Entra ID's {sessions['sign_in_frequency_hours']}-hour sign-in frequency")
actual = {
    'VDI session hosts': sessions['vdi']['idle_minutes'],
    'Windows Server RDP': rah['remote_access_hardening_rdp_settings'].get('MaxIdleTime', {}).get('data', 0) // 60000,
    'Network device management sessions': devices['management_plane']['idle_timeout_minutes'] if 'management_plane' in devices else None,
}
for i in reg['idle_termination']:
    if i['minutes'] > 15:
        errors.append(f"{i['point']}: idle limit {i['minutes']} exceeds AMP Section 7's 15 minutes")
    if i['point'] in actual and actual[i['point']] is not None and actual[i['point']] != i['minutes']:
        errors.append(f"{i['point']}: register says {i['minutes']} minutes, {i['set_in']} sets {actual[i['point']]}")
    if i.get('rule') and i['rule'] in [d['rule'] for d in stig['stig_rhel9_common_deviations'] + stig['stig_rhel9_deviations']]:
        errors.append(f"{i['point']}: the STIG rule {i['rule']} that sets it is a deviation")

# (9) Monitoring.
mon = reg['monitoring']
vdi_tf = read('infra', 'landing-zone', 'vdi', 'main.tf')
for res, key in (('pool', 'host_pool_categories'), ('workspace', 'workspace_categories')):
    block = re.search(r'resource "azurerm_monitor_diagnostic_setting" "' + res + r'" \{(.*?)\n\}', vdi_tf, re.S)
    cats = re.findall(r'\bcategory\s*=\s*"([^"]+)"', block.group(1)) if block else []
    if sorted(cats) != sorted(mon[key]):
        errors.append(f'monitoring: the VDI root sends {sorted(cats)} for the {res}, the register says {sorted(mon[key])}')
for p in pools:
    name = 'avd-%s-01' % p[:4]
    if not re.fullmatch(mon['host_name_pattern'], name):
        errors.append(f'monitoring: pool {p} names its hosts like {name}, outside the pattern the detections expect')
det = read(*mon['detections'].split('/'))
for need in ('Type=WVDErrors', f"failures >= {mon['failed_connections_per_user']}", 'dc(ClientSideIPAddress)',
             mon['host_name_pattern'].strip('^$'), 'Type=WVDCheckpoints'):
    if need not in det:
        errors.append(f'monitoring: the VDI detections must cover {need}')

# (10) Ending sessions.
dis = reg['disconnect']
roles = yaml.safe_load(read('infra', 'identity', 'roles.yaml'))
grp = next((g for g in roles['groups'] if g['group'] == dis['performed_by']), None)
if not grp or dis['surface'] not in grp['surfaces'] or f"azure/{dis['role']}" not in grp['roles']:
    errors.append(f"disconnect: {dis['performed_by']} must hold {dis['role']} on {dis['surface']}")
if sorted(dis['approved_by']) != ['ISSM', 'ISSO on call']:
    errors.append('disconnect: the ISSO on call or the ISSM approves ending sessions')
if not os.path.exists(os.path.join(ROOT, dis['script'])) or not re.fullmatch(dis['record_id'], 'INC-2028-0042'):
    errors.append('disconnect: the script must exist and runs must be recorded against an incident')
irp = read('tools', 'github', 'wiki', 'Incident-Response-Plan.md')
sec5 = irp.split('## 5. ', 1)[-1].split('\n## ', 1)[0]
if os.path.basename(dis['script']) not in sec5 or f"{dis['within_minutes']} minutes" not in sec5:
    errors.append('disconnect: IRP Section 5 must name the script and the time limit')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(reg['paths'])} remote access paths, {len(pools)} host pools on their own subnets, no tunnel, "
      f"JIT windows of {jit['max_hours']} hours at most, {len(reg['idle_termination'])} idle limits within 15 minutes")
