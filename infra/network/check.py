"""Check KESTREL's circuits and routing. NE-2.1.4 and NE-2.1.5.

The rules:
  (1) The data center has two circuits from different carriers, on different paths,
      landing at different meet-me points, and the alternate site has its own.
  (2) Every circuit rides DISN through the Boundary Cloud Access Point and carries an
      encrypted tunnel, since the carrier path is not trusted.
  (3) The tunnels use CNSA algorithms: IKEv2, AES-256-GCM, SHA-384, and the P-384 group
      for key exchange and perfect forward secrecy, on firewalls in FIPS-CC mode.
  (4) Every BGP session is authenticated with a secret held in Key Vault, accepts and
      advertises only KESTREL's own ranges, never a default route, and has a
      maximum-prefix limit.
  (5) Route origin authorizations are published, or the design says why they do not apply.

Run from the repository root: python infra/network/check.py
"""
import ipaddress, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
doc = yaml.safe_load(open(os.path.join(HERE, 'hybrid-connectivity.yaml'), encoding='utf-8'))
ranges = {k: ipaddress.ip_network(v) for k, v in doc['address_ranges'].items()}
errors = []

for a in ranges:
    for b in ranges:
        if a < b and ranges[a].overlaps(ranges[b]):
            errors.append(f'address ranges {a} and {b} overlap')

circuits = {c['id']: c for c in doc['circuits']}
dc = [c for c in circuits.values() if c['site'] == 'data_center']
if len(dc) < 2:
    errors.append('the data center needs two circuits')
for key in ('carrier', 'path', 'meet_me'):
    if len({c[key] for c in dc}) < len(dc):
        errors.append(f'the data center circuits must differ by {key.replace("_", "-")}')
if not any(c['site'] == 'alternate_site' for c in circuits.values()):
    errors.append('the alternate site needs its own circuit')
for c in circuits.values():
    if c.get('via') != ['DISN', 'Boundary Cloud Access Point']:
        errors.append(f"{c['id']}: must ride DISN through the Boundary Cloud Access Point")
    if c.get('encrypted_tunnel') is not True:
        errors.append(f"{c['id']}: must carry an encrypted tunnel, since the carrier path is not trusted")

want = {'ike_version': 2, 'encryption': 'aes-256-gcm', 'integrity': 'sha384', 'dh_group': 20, 'pfs_group': 20, 'firewall_mode': 'FIPS-CC'}
for k, v in want.items():
    if doc['tunnel_profile'].get(k) != v:
        errors.append(f"tunnel profile: {k} must be {v} under CNSA, not {doc['tunnel_profile'].get(k)}")

seen = set()
for s in doc['bgp']['sessions']:
    sid = s['id']
    seen.add(s['circuit'])
    if s['circuit'] not in circuits:
        errors.append(f'{sid}: runs over an unknown circuit')
    auth = s.get('auth') or {}
    if auth.get('method') not in ('md5', 'tcp-ao') or not auth.get('secret'):
        errors.append(f'{sid}: must be authenticated with a secret held in Key Vault')
    for direction in ('accept', 'advertise'):
        for r in s.get(direction, []):
            if r not in ranges:
                errors.append(f'{sid}: {direction}s {r}, which is not one of KESTREL\'s ranges')
            elif ranges[r].prefixlen == 0:
                errors.append(f'{sid}: must never {direction} a default route')
        if not s.get(direction):
            errors.append(f'{sid}: needs an explicit {direction} list')
    if not isinstance(s.get('max_prefix'), int) or s['max_prefix'] < 1:
        errors.append(f'{sid}: needs a maximum-prefix limit')
missing = set(circuits) - seen
if missing:
    errors.append(f'circuits without a BGP session: {sorted(missing)}')

roa = doc['bgp'].get('route_origin_authorization', {})
if roa.get('applies') is not True and not roa.get('reason'):
    errors.append('route origin authorizations must be published, or the design must say why they do not apply')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(circuits)} circuits, {len(doc['bgp']['sessions'])} authenticated BGP sessions, ranges {', '.join(str(r) for r in ranges.values())}")
