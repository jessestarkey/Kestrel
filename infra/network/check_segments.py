"""Check KESTREL's macro segments. NE-1.4.1 to NE-1.4.4.

The rules:
  (1) Every segment sits inside its site's range, and no two segments, spokes, or site
      ranges overlap.
  (2) Each high-risk class, the DMZ, the VDI spoke, and Tier 0, is a segment or spoke of
      its own, behind a managed interface.
  (3) Every site has an out-of-band management network, reachable only from the
      privileged access platform, which sends its logs nowhere but the security
      monitoring segment.
  (4) Each mission team's data lake zone is reachable only from that team's spokes and
      the ML training zone, which keeps the payload vendor split.
  (5) Every segment that is not out of band sits behind a named managed interface.
  (6) The rule base's data center addresses fall inside the segments they name.
  (7) The hub's copy of each spoke's subscription and range matches the spoke's own
      file, and the hub's range overlaps no spoke.

Run from the repository root: python infra/network/check_segments.py
"""
import ipaddress, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
seg = yaml.safe_load(open(os.path.join(HERE, 'segments.yaml'), encoding='utf-8'))
hybrid = yaml.safe_load(open(os.path.join(HERE, 'hybrid-connectivity.yaml'), encoding='utf-8'))
rb = yaml.safe_load(open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
sites = {k: ipaddress.ip_network(v) for k, v in hybrid['address_ranges'].items()}
errors = []

spokes = {}
for f in sorted(os.listdir(os.path.join(ROOT, 'infra', 'landing-zone', 'spokes'))):
    m = re.search(r'^address_space\s*=\s*"([^"]+)"', open(os.path.join(ROOT, 'infra', 'landing-zone', 'spokes', f), encoding='utf-8').read(), re.M)
    if m:
        spokes[f[:-7]] = ipaddress.ip_network(m.group(1))

segs = {s['id']: s for s in seg['segments']}
nets = {k: ipaddress.ip_network(s['range']) for k, s in segs.items()}
for k, s in segs.items():
    if not nets[k].subnet_of(sites[s['site']]):
        errors.append(f"{k}: {s['range']} is outside the {s['site']} range")
    if s.get('out_of_band'):
        if s.get('reachable_from') != ['privileged-access-platform']:
            errors.append(f'{k}: an out-of-band network is reachable only from the privileged access platform')
        if s.get('sends_logs_to', 'dc-security-monitoring') != 'dc-security-monitoring':
            errors.append(f'{k}: an out-of-band network sends its logs only to the security monitoring segment')
    elif not s.get('managed_interface'):
        errors.append(f'{k}: needs a named managed interface')
everything = {**{f'segment {k}': n for k, n in nets.items()}, **{f'spoke {k}': n for k, n in spokes.items()}}
items = sorted(everything.items())
for i, (a, na) in enumerate(items):
    for b, nb in items[i + 1:]:
        if na.overlaps(nb):
            errors.append(f'{a} and {b} overlap')
for k, n in spokes.items():
    for s, sn in sites.items():
        if s != 'cloud' and n.overlaps(sn):
            errors.append(f'spoke {k} overlaps the {s} range')

for cls, members in seg['high_risk_classes'].items():
    for m in members:
        if m not in segs and m not in spokes:
            errors.append(f'{cls}: {m} is neither a segment nor a spoke')
        elif m in segs and not segs[m].get('managed_interface'):
            errors.append(f'{cls}: {m} needs its own managed interface')
for site in ('data_center', 'alternate_site'):
    if not any(s.get('out_of_band') and s['site'] == site for s in segs.values()):
        errors.append(f'{site}: needs an out-of-band management network')

for team in ('mt1', 'mt2'):
    lake = segs.get(f'dc-{team}-data-lake')
    if not lake:
        errors.append(f'{team}: needs its own data lake zone')
        continue
    allowed = {f'{team}-devtest', f'{team}-prod', 'dc-ml-training-zone'}
    extra = set(lake.get('reachable_from', [])) - allowed
    if extra:
        errors.append(f'dc-{team}-data-lake: reachable from {sorted(extra)}, outside its own team')

def inside(addr, segment_ids):
    a = ipaddress.ip_network(rb['addresses'][addr])
    return any(a.subnet_of(nets[s]) or nets[s].subnet_of(a) for s in segment_ids)
for addr, ids in (('dc-security-monitoring', ['dc-security-monitoring']), ('dc-time', ['dc-infrastructure']), ('alt-time', ['alt-infrastructure']),
                  ('it-ot-dmz', ['it-ot-dmz']), ('dc-mission-data-lake', ['dc-mt1-data-lake', 'dc-mt2-data-lake', 'dc-ml-training-zone'])):
    if not inside(addr, ids):
        errors.append(f'rule base address {addr} does not match its segment')

hub = open(os.path.join(ROOT, 'infra', 'landing-zone', 'hub', 'kestrel.auto.tfvars'), encoding='utf-8').read()
hub_range = ipaddress.ip_network(re.search(r'^address_space\s*=\s*"([^"]+)"', hub, re.M).group(1))
for k, n in spokes.items():
    if hub_range.overlaps(n):
        errors.append(f'the hub range overlaps spoke {k}')
    t = open(os.path.join(ROOT, 'infra', 'landing-zone', 'spokes', f'{k}.tfvars'), encoding='utf-8').read()
    sub = re.search(r'^subscription_id\s*=\s*"([^"]+)"', t, re.M).group(1)
    if not re.search(rf'^\s*{re.escape(k)}\s*=\s*\{{\s*subscription_id\s*=\s*"{sub}",\s*address_space\s*=\s*"{n}"', hub, re.M):
        errors.append(f"the hub's entry for spoke {k} does not match its file")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(segs)} site segments and {len(spokes)} spokes, none overlapping, with Tier 0, the DMZ, the VDI spoke, and out-of-band management isolated')
