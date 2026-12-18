"""Check that tiering violations are watched. ID-4.2.4, under AMP Section 10.

The rules:
  (1) Every tier with an administrative device names an account prefix, and no two
      tiers share one.
  (2) For each such tier, a detection searches sign-ins by the tier's prefix and excludes
      only the device prefix its admin_devices rule matches.
  (3) The Tier 0 host groups exist in the inventory and hold hosts, and they include the
      privileged access workstations and the domain controllers. The rendered lookup
      lists exactly their hosts.
  (4) A detection raises Tier 0 logons at hosts outside the lookup, and another raises
      lower-tier interactive logons at hosts inside it. Each tiering detection is critical
      or high, and its description says the credential is rotated.
  (5) AMP Section 10 states each prefix and that a crossing is treated as an exposure.

Run from the repository root: python infra/identity/check_tiering_monitor.py [privileged.yaml] [detections.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'infra', 'splunk'))
from render import group_hosts  # noqa: E402

args = sys.argv[1:] + [None, None]
pol = yaml.safe_load(open(args[0] or os.path.join(HERE, 'privileged.yaml'), encoding='utf-8'))
dets = yaml.safe_load(open(args[1] or os.path.join(ROOT, 'infra', 'splunk', 'detections', 'admin-tiering.yaml'),
                           encoding='utf-8'))['detections']
lookup = open(os.path.join(ROOT, 'infra', 'splunk', 'apps', 'kestrel_detections', 'lookups', 'kestrel_tier0_hosts.csv'),
              encoding='utf-8').read().split()[1:]
amp = ' '.join(open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
               .split('## 10. Privileged Access Management')[1].split('\n## ')[0].split())
errors = []
model = pol['tier_model']

# (1) and (2)
prefixes = {}
for name, t in model.items():
    if t['admin_device'] == 'none':
        continue
    p = t.get('account_prefix')
    if not p:
        errors.append(f'{name}: names no account prefix')
        continue
    if p in prefixes:
        errors.append(f'{name}: shares the prefix {p} with {prefixes[p]}')
    prefixes[p] = name
    m = re.search(r'device\.displayName -startsWith "([^"]+)"', pol['admin_devices'][t['admin_device']]['rule'])
    device = m.group(1) if m else None
    if not any('Type=SigninLogs' in d['search'] and f'UserPrincipalName="{p}*"' in d['search']
               and f'NOT DeviceDetail.displayName="{device}*"' in d['search'] for d in dets):
        errors.append(f'{name}: no detection raises a {p} sign-in from a device other than {device}')
    if p not in amp:
        errors.append(f'{name}: AMP Section 10 does not state the {p} prefix')

# (3)
groups = model['tier0'].get('host_groups', [])
hosts = set()
for g in groups:
    found = group_hosts(g)
    if not found:
        errors.append(f'tier0: host group {g} is missing from the inventory or empty')
    hosts |= {h.split('.')[0] for h in found or []}
for g in ('privileged_access_workstations', 'domain_controllers'):
    if g not in groups:
        errors.append(f'tier0: its host groups must include {g}')
if sorted(f'{h}*,tier0' for h in hosts) != sorted(lookup):
    errors.append('kestrel_tier0_hosts.csv does not list the Tier 0 host groups; run python infra/splunk/render.py')

# (4)
t0 = model['tier0'].get('account_prefix', 't0-')
win = [d for d in dets if 'kestrel_tier0_hosts' in d['search']]
if not any(f'TargetUserName="{t0}*"' in d['search'] and 'isnull(tier)' in d['search'] for d in win):
    errors.append('no detection raises a Tier 0 logon at a host outside Tier 0')
if not any(f'NOT TargetUserName="{t0}*"' in d['search'] and 'tier="tier0"' in d['search'] for d in win):
    errors.append('no detection raises a lower-tier logon at a Tier 0 host')
for d in dets:
    if d['severity'] not in ('critical', 'high'):
        errors.append(f"{d['name']}: a tiering violation is critical or high")
    if 'rotate' not in d['description']:
        errors.append(f"{d['name']}: its description must say the credential is rotated")

# (5)
if 'credential exposure' not in amp:
    errors.append('AMP Section 10 does not treat a tier crossing as a credential exposure')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'Tiering monitor: {len(prefixes)} tier prefixes, {len(dets)} detections, {len(hosts)} Tier 0 hosts in the lookup')
