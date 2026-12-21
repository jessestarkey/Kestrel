"""Check KESTREL's denial-of-service protection. NE-2.5.1 to NE-2.5.4, under ddos.yaml.

The rules:
  (1) No OpenTofu root builds a public IP address, and the IL5 secure configuration
      denies one, so no Azure DDoS Network Protection plan is needed. A root that builds
      one must build or reference a plan, and the register must say so.
  (2) The upstream layer names a provider that the inherited provider register holds as
      current, with the BCAP connection approval among its agreements.
  (3) Every application the WAF register holds has a ceiling counted across every client,
      at least the register's multiple of its per-client limit, and the edge root builds
      it with no grouping. The gateway's autoscale reaches the register's headroom.
  (4) Every zone the rule base names takes exactly one class's thresholds, each flood
      type's thresholds rise from alarm to activate to maximal, and every profile discards
      spoofed sources. The panorama root builds one profile per zone from this file.
  (5) Storm control covers broadcast, multicast, and unknown unicast at a small share of
      each port, shuts a flooding port down, and the aci root builds it from this file.
  (6) The detections file holds a detection for floods from outside, floods from inside,
      spoofed sources, the edge's ceilings, and storm control.
  (7) CMP Section 10 names this register.

A root argument points the check at a copy of the repository, for the tests.
Run from the repository root: python infra/network/check_ddos.py [root]
"""
import glob, os, re, sys

import yaml

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()  # noqa: E731
load = lambda *p: yaml.safe_load(read(*p))  # noqa: E731
reg = load('infra', 'network', 'ddos.yaml')
errors = []

# (1) Public addresses and the plan.
tf = {f: open(f, encoding='utf-8').read() for f in glob.glob(os.path.join(ROOT, 'infra', '**', '*.tf'), recursive=True)}
public = sorted(os.path.relpath(f, ROOT) for f, t in tf.items() if re.search(r'resource\s+"azurerm_public_ip(_prefix)?"', t))
plans = [f for f, t in tf.items() if 'azurerm_network_ddos_protection_plan' in t]
cloud = reg.get('cloud') or {}
if public and not plans:
    errors.append(f'{", ".join(public)}: builds a public IP address with no DDoS Network Protection plan')
if public and cloud.get('public_ips') == 'none':
    errors.append('the register says KESTREL holds no public IP address, but a root builds one')
if not public and cloud.get('public_ips') != 'none':
    errors.append('no root builds a public IP address, so the register records none')
initiative = read('infra', 'policy', 'azure', 'initiatives', 'kestrel-il5-secure-configuration.json')
if f'"policyDefinitionName": "{cloud.get("deny_policy")}"' not in initiative:
    errors.append(f'the IL5 secure configuration does not deny public IP addresses through {cloud.get("deny_policy")}')

# (2) The inherited layer.
providers = load('tools', 'inherited', 'providers.yaml')
up = (reg.get('upstream') or {}).get('provider')
prov = (providers.get('providers') or {}).get(up) or {}
if prov.get('status') != 'current':
    errors.append(f'the upstream provider {up} is not current in the inherited provider register')
if not any(a.get('provider') == up and 'BCAP' in str(a.get('instrument')) for a in providers.get('reciprocity') or []):
    errors.append(f'the inherited provider register holds no BCAP connection approval with {up}')

# (3) The edge.
waf = load('infra', 'network', 'waf.yaml')
edge = reg.get('edge') or {}
tfvars = read('infra', 'landing-zone', 'edge', 'kestrel.auto.tfvars')
limits = {a: int(n) for a, n in re.findall(r'^\s*([a-z0-9-]+)\s*=\s*\{\s*host\s*=.*?requests_per_minute\s*=\s*(\d+)', tfvars, re.M)}
for a, p in (waf.get('applications') or {}).items():
    c = p.get('ceiling_per_minute')
    if not isinstance(c, int):
        errors.append(f'{a}: has no ceiling counted across every client')
    elif a in limits and c < edge.get('ceiling_multiple', 5) * limits[a]:
        errors.append(f'{a}: its ceiling of {c} is under {edge.get("ceiling_multiple")} times its per-client limit of {limits[a]}')
main = read('infra', 'landing-zone', 'edge', 'main.tf')
rule = re.search(r'name\s*=\s*"floodceiling".*?\n  \}', main, re.S)
if not rule or 'group_rate_limit_by  = "None"' not in rule.group(0) or 'ceiling_per_minute' not in rule.group(0):
    errors.append('the edge root must build each application\'s ceiling from the WAF register, grouped by nothing')
cap = re.search(r'max_capacity\s*=\s*(\d+)', main)
if not cap or int(cap.group(1)) < edge.get('max_capacity', 0):
    errors.append('the gateway does not scale to the headroom the register records')

# (4) Zone protection.
zp = reg.get('zone_protection') or {}
rb_zones = [z for v in (load('infra', 'network', 'rulebase.yaml').get('zones') or {}).values() for z in v]
seen = [z for c in (zp.get('classes') or {}).values() for z in c.get('zones') or []]
for z in sorted(set(rb_zones) - set(seen)):
    errors.append(f'zone {z}: has no zone protection thresholds')
for z in sorted({z for z in seen if seen.count(z) > 1} | (set(seen) - set(rb_zones))):
    errors.append(f'zone {z}: is in more than one class, or is not a zone the rule base names')
for name, c in (zp.get('classes') or {}).items():
    for kind in ('tcp_syn', 'udp', 'icmp', 'other_ip'):
        t = (c.get('flood') or {}).get(kind)
        if not (isinstance(t, list) and len(t) == 3 and all(isinstance(x, int) for x in t) and t[0] < t[1] < t[2]):
            errors.append(f'{name}: {kind} thresholds rise from alarm to activate to maximal')
if zp.get('discard_ip_spoof') is not True:
    errors.append('every zone protection profile discards spoofed source addresses')
pano = read('infra', 'network', 'panorama', 'main.tf')
if 'resource "panos_zone_protection_profile" "zone"' not in pano or '../ddos.yaml' not in pano or 'local.ddos.discard_ip_spoof' not in pano:
    errors.append('the panorama root must build one zone protection profile per zone from ddos.yaml')

# (5) Storm control.
sc = reg.get('storm_control') or {}
for k, cap_pct in (('broadcast_percent', 5), ('multicast_percent', 5), ('unknown_unicast_percent', 10)):
    if not isinstance(sc.get(k), (int, float)) or not 0 < sc[k] <= cap_pct:
        errors.append(f'storm control {k} is above 0 and at most {cap_pct}')
if sc.get('action') != 'shutdown':
    errors.append('storm control shuts a flooding port down')
aci = read('infra', 'network', 'aci', 'main.tf')
if '"stormctrlIfPol"' not in aci or '../ddos.yaml' not in aci:
    errors.append('the aci root must build storm control from ddos.yaml')

# (6) Detections.
det = load(*reg.get('detections', '').split('/'))['detections'] if reg.get('detections') else []
searches = [d.get('search', '') for d in det]
for need, why in (('src_zone="outside"', 'floods from outside'), ('src_zone!="outside"', 'floods from inside'),
                  ('Spoof', 'spoofed sources'), ('RuleId="floodceiling"', "the edge's ceilings"), ('cisco:apic:syslog', 'storm control')):
    if not any(need in s for s in searches):
        errors.append(f'no detection raises {why}')

# (7) The plan.
cmp_text = read('tools', 'github', 'wiki', 'Configuration-Management-Plan.md').split('## 10. ', 1)[-1].split('\n## 11. ', 1)[0]
if 'infra/network/ddos.yaml' not in cmp_text:
    errors.append('CMP Section 10 must name infra/network/ddos.yaml')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'DoS protection: no public IP address, {len(waf["applications"])} application ceilings, {len(seen)} zone profiles, '
      f'storm control at {sc["broadcast_percent"]}/{sc["multicast_percent"]}/{sc["unknown_unicast_percent"]} percent, {len(det)} detections')
