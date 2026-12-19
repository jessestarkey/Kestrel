"""Check KESTREL's time hierarchy and its drift monitoring. DE-3.4.1 to DE-3.4.3 and DE-3.4.5.

The rules:
  (1) There are at least two time servers, at different sites, so the secondary shares
      no power feed or network path with the primary. Each sits inside its segment and
      its rule base address object, and each is disciplined by GNSS.
  (2) A server compares itself against the DoD authoritative time service, through the
      rule that carries only that server's address to exactly those DoD servers. Every
      other server compares itself against a KESTREL server.
  (3) The site-to-site rule carries NTP between both sites to every server's address.
  (4) RHEL hosts run chrony alone, pointed at every server, with maxpoll no higher than
      16 and with port and cmdport 0, and every group they are set on exists.
  (5) The PDC emulator is a domain controller and takes time from every server in client
      mode. Every other Windows host follows the domain hierarchy, no hypervisor time
      provider is used, and every group the role is set on exists.
  (6) Every client class is configured, set by its provider, or open with a reason, an
      owner, and when it is due.
  (7) Drift is measured and alerted. DE-3.4.5. The tolerance is at most 500 ms, so no two
      hosts differ by more than a second. chrony logs its tracking where Splunk reads it,
      the Windows probe's file is read too, and the drift detections compare against the
      register's tolerances and silence interval. The silence interval outlasts chrony's
      longest polling interval.

Run from the repository root: python infra/network/check_time.py [path-to-register]
"""
import ipaddress, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'time.yaml'), encoding='utf-8'))
rb = yaml.safe_load(open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
seg = {s['id']: s for s in yaml.safe_load(open(os.path.join(HERE, 'segments.yaml'), encoding='utf-8'))['segments']}
inv = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'ansible', 'inventories', 'datacenter', 'hosts.yml'), encoding='utf-8'))
errors = []


def groups(tree, found=None):
    """Every group name in the inventory, with its hosts and its children's."""
    found = {} if found is None else found
    for name, node in (tree or {}).items():
        node = node or {}
        hosts = set((node.get('hosts') or {}).keys())
        for child, sub in (node.get('children') or {}).items():
            hosts |= groups({child: sub}, found)[child]
        found[name] = hosts
    return found


inv_groups = groups(inv)
rules = {r['name']: r for r in rb['rules']}
servers = reg.get('servers') or []
names = [s['name'] for s in servers]

# (1) Two servers at different sites, each inside its segment and address object.
if len(servers) < 2 or len({s['site'] for s in servers}) < 2:
    errors.append('the hierarchy needs a primary and a secondary at different sites')
for s in servers:
    addr = ipaddress.ip_address(s['address'])
    if s['segment'] not in seg or addr not in ipaddress.ip_network(seg[s['segment']]['range']):
        errors.append(f"{s['name']}: its address is not inside segment {s['segment']}")
    obj = rb['addresses'].get(s.get('address_object'))
    if not obj or addr not in ipaddress.ip_network(obj):
        errors.append(f"{s['name']}: its address is not inside rule base address {s.get('address_object')}")
    if s.get('reference') != 'GNSS':
        errors.append(f"{s['name']}: must be disciplined by GNSS")

# (2) The comparison against DoD's service, and only through its rule.
src = reg.get('authoritative_source') or {}
dod = set(src.get('servers', []))
rule = rules.get(src.get('rule'), {})
outside = [s for s in servers if set(s.get('compares_against', [])) & dod]
if not outside:
    errors.append('no server compares itself against the DoD authoritative time service')
if not dod or not dod <= set(rb.get('fqdn_addresses', {})) or set(rule.get('destination', [])) != dod or rule.get('applications') != ['ntp']:
    errors.append("the authoritative source's rule must carry only NTP, to exactly its servers")
if sorted(rule.get('source', [])) != sorted({s['address_object'] for s in outside}):
    errors.append("only the servers that compare against DoD's service may use its rule")
for s in servers:
    if s not in outside and not set(s.get('compares_against', [])) <= set(names) - {s['name']}:
        errors.append(f"{s['name']}: must compare itself against DoD's service or another KESTREL server")

# (3) NTP between the sites.
between = rules.get(reg.get('between_sites_rule'), {})
if (between.get('applications') != ['ntp'] or {'datacenter', 'alternate-site'} - set(between.get('from', []))
        or set(between.get('destination', [])) != {s['address_object'] for s in servers}):
    errors.append('the site-to-site rule must carry NTP from both sites to every time server')

clients = reg.get('clients') or {}

# (4) RHEL.
lx = clients.get('linux') or {}
if lx.get('client') != 'chrony' or lx.get('maxpoll', 99) > 16 or lx.get('port') != 0 or lx.get('cmdport') != 0:
    errors.append('RHEL hosts must run chrony with maxpoll 16 or lower, and port and cmdport 0')
if not {'ntp', 'ntpsec', 'systemd-timesyncd'} <= set(lx.get('removed', [])):
    errors.append('RHEL hosts must remove every competing time daemon')

# (5) Windows.
win = clients.get('windows') or {}
if win.get('pdc_emulator') not in inv_groups.get('domain_controllers', set()):
    errors.append('the PDC emulator must be a domain controller in the inventory')
if win.get('pdc_type') != 'NTP' or win.get('pdc_peer_flags') != '0x8' or win.get('member_type') != 'NT5DS':
    errors.append('the PDC emulator must take time in NTP client mode, and every other Windows host from the domain hierarchy')
if win.get('hypervisor_provider') != 'disabled':
    errors.append('no Windows host may take time from a hypervisor')
for cls in ('linux', 'windows'):
    for g in (clients.get(cls) or {}).get('groups', []):
        if not inv_groups.get(g):
            errors.append(f'{cls}: group {g} is missing from the inventory or holds no hosts')

# (6) Every class is set, or open with its owner and due date.
for name, c in clients.items():
    st = (c or {}).get('status')
    if st not in ('configured', 'provider', 'open'):
        errors.append(f'{name}: status must be configured, provider, or open')
    if st == 'open' and not all(c.get(k) for k in ('reason', 'owner', 'due')):
        errors.append(f'{name}: an open class needs a reason, an owner, and when it is due')
    if st == 'provider' and not c.get('by'):
        errors.append(f'{name}: a provider class names the service that sets it')

# (7) Drift monitoring.
dm = reg.get('drift_monitoring') or {}
tol, cloud, silent = dm.get('tolerance_ms', 0), (dm.get('cloud') or {}), dm.get('silent_hours', 0)
if not 0 < tol <= 500:
    errors.append(f'the drift tolerance is {tol} ms, and must be at most 500 ms so no two hosts differ by more than a second')
if silent * 3600 < 2 ** lx.get('maxpoll', 16):
    errors.append(f"a host is called silent after {silent} hours, sooner than chrony's longest polling interval")
chrony = open(os.path.join(ROOT, 'infra', 'ansible', 'roles', 'time_sync', 'templates', 'chrony.conf.j2'), encoding='utf-8').read()
lpath = (dm.get('linux') or {}).get('path', '')
if 'log tracking' not in chrony.splitlines() or f'logdir {os.path.dirname(lpath)}' not in chrony.splitlines():
    errors.append(f'chrony must log its tracking into the folder that holds {lpath}')
src = {x['id']: x for x in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'sources.yaml'), encoding='utf-8'))['sources']}
for side, sid in (('linux', 'linux-hosts'), ('windows', 'windows-hosts')):
    want = dm.get(side) or {}
    got = ((src.get(sid) or {}).get('forward') or {}).get('inputs', {}).get(f"monitor://{want.get('path')}")
    if not got or got.get('sourcetype') != want.get('sourcetype'):
        errors.append(f"{sid}: does not read {want.get('path')} as {want.get('sourcetype')}")
det = {d['name']: d['search'] for d in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'detections', 'time.yaml'), encoding='utf-8'))['detections']}
for name, needs in (('Linux host clock outside the drift tolerance', [f'offset_ms > {tol}', (dm.get('linux') or {}).get('sourcetype', '?')]),
                    ('Windows host clock outside the drift tolerance', [f'offset_ms > {tol}', (dm.get('windows') or {}).get('sourcetype', '?')]),
                    ('Host stopped measuring its clock offset', [f'"-{silent}h"']),
                    ('Cloud records stamped ahead of their arrival', [f"skew_ms > {cloud.get('tolerance_ms')}", f"index IN ({', '.join(cloud.get('indexes') or [])})"])):
    for n in needs:
        if n not in det.get(name, ''):
            errors.append(f'the detection {name!r} does not use {n}, from the register')
tasks = open(os.path.join(ROOT, 'infra', 'ansible', 'roles', 'time_sync', 'tasks', 'windows.yml'), encoding='utf-8').read()
if 'time-offset.ps1.j2' not in tasks or 'Register-ScheduledTask' not in tasks:
    errors.append('the time_sync role must install the Windows offset probe and schedule it')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
configured = [n for n, c in clients.items() if c['status'] == 'configured']
print(f"{len(servers)} time servers at {len({s['site'] for s in servers})} sites, {len(outside)} checked against DoD's service, "
      f"{len(configured)} client classes set by code ({', '.join(configured)}), "
      f"{sum(1 for c in clients.values() if c['status'] == 'open')} open.")
