"""Check KESTREL's trusted DNS service. NE-3.3.1 to NE-3.3.4 and NE-3.4.3.

The rules:
  (1) Every location has a recursive member, the cloud has two in separate availability
      zones, and exactly one member, the Grid Master, holds the hidden primary and
      answers no client.
  (2) Recursion is allowed only from KESTREL's own ranges.
  (3) Every recursive member validates DNSSEC, and no zone is exempt from validation.
  (4) The resolvers forward outside names only over the f29-dns-forwarding rule. Every
      outside destination the rule base names by host name sits under a forwarded zone,
      every forwarded zone serves a rule that names a destination under it, and every
      address list the rule base uses is accounted for.
  (5) The public zone is signed with ECDSA P-384 for both keys, with NSEC3, automatic key
      signing key rollover, and rollover periods of at most a year and 90 days. Its
      records point only at the access point's published addresses, never at a private
      address, and they name only hosts the edge fronts.
  (6) Each operating site has a pair of resolvers, which are not Grid members elsewhere,
      answer only that site's clients outside KESTREL's IT ranges, and hold only the
      site's own zone and the IT/OT DMZ's, both private names under kestrel.mil and
      never the public zone or a forwarded one. The dns_security role turns their
      recursion off, gives them no forwarders, and points their root hints only at the
      pair, and no site member is a forwarder.

Run from the repository root: python infra/network/check_dns.py [register]
"""
import ipaddress, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'dns.yaml'), encoding='utf-8'))
rb = yaml.safe_load(open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
tfvars = open(os.path.join(ROOT, 'infra', 'landing-zone', 'edge', 'kestrel.auto.tfvars'), encoding='utf-8').read()
errors = []
KESTREL = [ipaddress.ip_network(n) for n in ('10.10.0.0/16', '10.20.0.0/16', '10.30.0.0/16')]
RFC1918 = [ipaddress.ip_network(n) for n in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')]

# (1) Members.
members = reg['grid']['members']
recursive = [m for m in members if m['role'] == 'recursive']
primaries = [m for m in members if m['role'] == 'hidden-primary']
for loc in ('data center', 'alternate site', 'cloud'):
    if not any(m['location'] == loc for m in recursive):
        errors.append(f'{loc}: has no recursive member')
cloud = [m for m in recursive if m['location'] == 'cloud']
if len({m.get('availability_zone') for m in cloud}) < 2:
    errors.append('the cloud needs two recursive members in separate availability zones')
if len(primaries) != 1 or primaries[0]['name'] != reg['grid']['master']:
    errors.append('exactly one member, the Grid Master, holds the hidden primary')
for m in members:
    if m['role'] not in ('recursive', 'hidden-primary'):
        errors.append(f"{m['name']}: role must be recursive or hidden-primary")

# (2) Recursion.
for n in reg['recursion']['allow_from']:
    net = ipaddress.ip_network(n)
    if not any(net.subnet_of(k) for k in KESTREL):
        errors.append(f'recursion allowed from {n}, outside KESTREL')

# (3) Validation.
v = reg['validation']
if v.get('enabled') is not True:
    errors.append('every resolver must validate DNSSEC')
if v.get('negative_trust_anchors'):
    errors.append('no zone may be exempt from validation')

# (4) Outside names.
out = reg['outside_names']
fwd = [r for r in rb['rules'] if r['action'] == 'allow' and 'dns' in r['applications'] and 'outside' in r['to']]
if [r['name'] for r in fwd] != ['f29-dns-forwarding'] or fwd[0]['destination'] != [out['forward_to']]:
    errors.append(f"outside DNS must leave only by f29-dns-forwarding, to {out['forward_to']}")
for a in out['forward_addresses']:
    if any(ipaddress.ip_address(a) in k for k in RFC1918):
        errors.append(f'forward address {a} is private, so it is not a DoD resolver')
rules = {r['name']: r for r in rb['rules']}
names = {}
for r in rb['rules']:
    if r['action'] != 'allow':
        continue
    hosts = list(rb['url_categories'].get(r.get('url_category'), {}).get('urls', []))
    hosts += [rb['fqdn_addresses'][d] for d in r['destination'] if d in rb.get('fqdn_addresses', {})]
    for h in hosts:
        names.setdefault(h, set()).add(r['name'])
under = lambda h, z: h == z or h.endswith('.' + z)
zones = out['zones']
for h, rs in sorted(names.items()):
    if not any(under(h, z['zone']) for z in zones):
        errors.append(f'{h}: named by {sorted(rs)} but under no forwarded zone, so it cannot resolve')
for z in zones:
    served = [h for h, rs in names.items() if under(h, z['zone']) and rs & set(z['rules'])]
    if not served:
        errors.append(f"{z['zone']}: forwarded, but none of its rules names a destination under it")
    for n in z['rules']:
        if n not in rules:
            errors.append(f"{z['zone']}: rule {n} is not in the rule base")
used_lists = {d for r in rb['rules'] if r['action'] == 'allow' for d in r['destination'] if d in rb['dynamic_lists']}
for d in sorted(used_lists - set(out['address_list_services']) - {out['forward_to']}):
    errors.append(f'{d}: an address list the rule base uses, not accounted for in outside_names')

# (5) The public zone.
pz = reg['public_zone']
s = pz['signing']
for k in ('ksk', 'zsk'):
    if s[k]['algorithm'] != 'ECDSAP384SHA384':
        errors.append(f'the {k} must use ECDSA P-384 with SHA-384, the CNSA curve')
if s['next_secure'] != 'NSEC3':
    errors.append('the public zone must use NSEC3, so its names cannot be walked')
if not s['ksk'].get('auto_rollover') or s['ksk']['rollover_days'] > 365 or s['zsk']['rollover_days'] > 90:
    errors.append('the key signing key rolls over automatically within a year, and the zone signing key within 90 days')
edge_hosts = set(re.findall(r'host\s*=\s*"([^"]+)"', tfvars))
ap = set(pz['access_point_addresses'])
for rec in pz['records']:
    addr = ipaddress.ip_address(rec['address'])
    if any(addr in k for k in RFC1918):
        errors.append(f"{rec['name']}: a private address in the public zone")
    elif rec['address'] not in ap:
        errors.append(f"{rec['name']}: points at {rec['address']}, which the access point does not publish")
    if rec['name'] not in edge_hosts:
        errors.append(f"{rec['name']}: not a host the edge fronts, so it has no place in the public zone")
    if not under(rec['name'], pz['name']):
        errors.append(f"{rec['name']}: outside the public zone")

# (6) Restricted resolution at the operating sites.
rr = reg.get('restricted_resolution') or {}
role = open(os.path.join(ROOT, 'infra', 'ansible', 'roles', 'dns_security', 'defaults', 'main.yml'), encoding='utf-8').read()
grid_names = {m['name'] for m in members}
forwarded = {z['zone'] for z in zones}
dmz = rr.get('dmz_zone', '')
site_zones = []
for site in rr.get('sites') or []:
    sid = site.get('id')
    ms = site.get('members') or []
    if len(ms) != 2 or len({m['address'] for m in ms}) != 2:
        errors.append(f'{sid}: an operating site needs a pair of resolvers')
    for m in ms:
        if m['name'] in grid_names:
            errors.append(f"{sid}: {m['name']} is already a resolver for KESTREL's IT ranges")
    for c in site.get('clients') or []:
        net = ipaddress.ip_network(c)
        if any(net.overlaps(k) for k in KESTREL) or not any(net.subnet_of(k) for k in RFC1918):
            errors.append(f'{sid}: client range {c} must be a private range outside the IT ranges')
    if not site.get('clients'):
        errors.append(f'{sid}: names no clients')
    site_zones.append(site.get('zone', ''))
    if site.get('phase') not in (2, 3):
        errors.append(f'{sid}: the bench is built in Phase 2 and the sites in Phase 3')
for z in site_zones + [dmz]:
    if not under(z, 'kestrel.mil') or z == pz['name'] or z in forwarded or any(under(z, f) for f in forwarded):
        errors.append(f'{z}: a site resolver holds only private names under kestrel.mil, never the public or a forwarded zone')
if len(set(site_zones)) != len(site_zones):
    errors.append('two sites hold the same zone')
if rr.get('sites'):
    for need in ('allow_recursive_query: false', 'use_recursive_query_setting: true', 'forwarders: []',
                 'root_name_server_type: CUSTOM', 'custom_root_name_servers:', 'use_allow_query: true'):
        if need not in role:
            errors.append(f'the dns_security role must set {need} on every site resolver')
    if "selectattr('role', 'equalto', 'recursive')" not in role:
        errors.append('only the IT resolvers may forward, never a site resolver')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(recursive)} validating resolvers, recursion only for KESTREL, {len(zones)} outside zones forwarded for "
      f"{len(names)} named destinations, {len(pz['records'])} signed public records at the access point, "
      f"and {len(rr.get('sites') or [])} operating site resolver pair(s) answering only their own names")
