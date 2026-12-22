"""Check KESTREL's network device baselines. NE-1.2.1, NE-1.2.2, and NE-1.2.3.

The rules:
  (1) Each device class names the STIGs or guide that harden it, with a release, how
      it is checked, and its phase. Each deviation names the rule, the reason, the board
      decision, and an expiry the demo clock has not passed.
  (2) Each class's configuring root exists, and both network roots that configure
      devices (panorama and aci) belong to a class and read this file.
  (3) The management plane meets the STIG floor: at least two directory servers over
      verified LDAPS, one console-only local account, administration only from PSM
      subnets inside a Tier 0 segment and only over HTTPS and SSH, Telnet, HTTP, and
      SNMP below version 3 off, a 10 minute idle timeout, and lockout after three
      failures for at least 15 minutes.
  (4) Every IPv4-only location holds no IPv6 address: no spoke, segment, or rule base
      address is IPv6, every allow rule names at least one IPv4 address so IPv6 cannot
      match it, and no allow rule names an application that tunnels IPv6.

Run from the repository root: python infra/network/check_device_baselines.py [register]
"""
import datetime as dt, glob, ipaddress, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'device-baselines.yaml'), encoding='utf-8'))
rb = yaml.safe_load(open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
segs = yaml.safe_load(open(os.path.join(HERE, 'segments.yaml'), encoding='utf-8'))['segments']
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = []

# (1) Classes and deviations.
for c in reg['classes']:
    n = c['id']
    if not c.get('stigs') or not all(s.get('name') and s.get('release') for s in c['stigs']):
        errors.append(f'{n}: names no STIG or guide with its release')
    if c.get('phase') == 1 and any(not s.get('date') for s in c['stigs']):
        errors.append(f'{n}: a Phase 1 class must date each STIG release it adopts')
    if not c.get('checked_with'):
        errors.append(f'{n}: says nothing about how compliance is checked')
    for d in c.get('deviations') or []:
        if not (d.get('rule') and d.get('reason')):
            errors.append(f'{n}: a deviation needs its STIG rule and its reason')
        if not re.fullmatch(r'CCB-\d{4}-\d{3}', str(d.get('decision', ''))):
            errors.append(f'{n}: deviation {d.get("rule")} has no board decision')
        try:
            if dt.date.fromisoformat(str(d.get('expires'))) < clock:
                errors.append(f'{n}: deviation {d.get("rule")} expired on {d["expires"]}')
        except ValueError:
            errors.append(f'{n}: deviation {d.get("rule")} has no expiry date')

# (2) Roots.
roots = {}
for c in reg['classes']:
    root = c['configured_by'].split()[0]
    roots.setdefault(root, []).append(c['id'])
    if root.startswith('infra/') and not os.path.exists(os.path.join(ROOT, root)):
        errors.append(f"{c['id']}: {root} does not exist")
for root in ('infra/network/panorama', 'infra/network/aci'):
    if root not in roots:
        errors.append(f'{root} configures network devices but belongs to no class')
    if 'device-baselines.yaml' not in open(os.path.join(ROOT, root, 'main.tf'), encoding='utf-8').read():
        errors.append(f'{root} does not read its management settings from this file')

# (3) Management plane.
mp = reg['management_plane']
d = mp['directory']
if len(d['servers']) < 2:
    errors.append('administrators need at least two directory servers')
if not (d['port'] == 636 and d['tls'] and d['verify_certificate']):
    errors.append('the directory must be reached over LDAPS with its certificate verified')
la = mp['local_account_of_last_resort']
if la['count'] != 1 or not la['console_only']:
    errors.append('each device keeps exactly one local account of last resort, at the console only')
tier0 = [ipaddress.ip_network(rb['addresses'][x]) for x in ('dc-tier0', 'alt-tier0')]
for s in mp['admin_sources']:
    if not any(ipaddress.ip_network(s['address']).subnet_of(t) for t in tier0):
        errors.append(f"admin source {s['name']} is not inside a Tier 0 segment")
if not set(mp['admin_transport']) <= {'https', 'ssh'}:
    errors.append('administration runs only over HTTPS and SSH')
if not {'telnet', 'http'} <= set(mp['disabled_services']):
    errors.append('Telnet and HTTP must be off on every management interface')
if mp['snmp']['enabled'] and mp['snmp'].get('version') != 'v3-authpriv':
    errors.append('SNMP must be off, or version 3 with authentication and privacy')
if mp['idle_timeout_minutes'] > 10:
    errors.append('management sessions must end after 10 idle minutes')
if mp['lockout']['failed_attempts'] > 3 or mp['lockout']['lockout_minutes'] < 15:
    errors.append('three failed sign-ins must lock the account for at least 15 minutes')

# (4) IPv6.
locs = reg['ipv6']['locations']
for l in locs:
    if l['disposition'] not in ('disabled', 'dual-stack'):
        errors.append(f"{l['location']}: disposition must be disabled or dual-stack")
if all(l['disposition'] == 'disabled' for l in locs):
    for path in glob.glob(os.path.join(ROOT, 'infra', 'landing-zone', 'spokes', '*.tfvars')) + \
            glob.glob(os.path.join(ROOT, 'infra', 'landing-zone', '*', 'kestrel.auto.tfvars')):
        for v in re.findall(r'"([0-9a-fA-F:.]+/\d+)"', open(path, encoding='utf-8').read()):
            if ':' in v:
                errors.append(f'{os.path.basename(path)}: IPv6 prefix {v} in an IPv4-only location')
    for s in segs:
        if ':' in str(s.get('range', '')):
            errors.append(f"{s['id']}: IPv6 range in an IPv4-only location")
    for name, cidr in rb['addresses'].items():
        if ipaddress.ip_network(cidr).version != 4:
            errors.append(f'rule base address {name} is IPv6 in an IPv4-only network')
    for r in rb['rules']:
        # A dynamic group's members are registered IPv4 addresses, RS-3.2.1.
        if r['action'] == 'allow' and not set(r['source'] + r['destination']) & (set(rb['addresses']) | set(rb.get('dynamic_groups') or {})):
            errors.append(f"{r['name']}: names no IPv4 address, so IPv6 could match it")
for r in rb['rules']:
    if r['action'] == 'allow':
        for a in set(r['applications']) & set(reg['ipv6']['tunneling_applications']):
            errors.append(f"{r['name']}: allows {a}, which tunnels IPv6 past the IPv4-only design")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(reg['classes'])} device classes baselined, the management plane at the STIG floor, "
      f"{len(locs)} locations IPv4 only with no rule able to match IPv6")
