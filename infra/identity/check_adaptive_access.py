"""Check KESTREL's adaptive, risk-based access register. ID-2.5.1 and ID-2.5.2.

The rules, from the ID-2.5 design and AMP Section 7:
  (1) Every decision is a row of AMP Section 7's decision table, with the same result and
      enforcement, and the table holds no row the register lacks.
  (2) Every decision enforced by a Conditional Access policy names one the Entra root
      builds, and every other decision names the phase or outcome that will enforce it.
  (3) Each outside party has its sign-in group in the Entra root, a delivery record that
      exists, a signed interconnection agreement, and public egress ranges that overlap
      neither each other nor KESTREL's own address plan.
  (4) What each party reaches matches the remote access register's paths: the proxy for
      both, and the desktops only for the performer.
  (5) The desktop application IDs are the Azure Virtual Desktop IDs the vendor path uses.

Run from the repository root: python infra/identity/check_adaptive_access.py [adaptive-access.yaml]
"""
import glob, ipaddress, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'adaptive-access.yaml'), encoding='utf-8'))
errors = []

# (1) AMP Section 7's table.
amp = read('tools', 'github', 'wiki', 'Account-Management-Plan.md')
sec = amp.split('## 7. Session and Risk-Based Access', 1)[1].split('\n## ', 1)[0]
sec = sec.split('**Access decisions.**', 1)[-1].split('**Device posture', 1)[0]
rows = [tuple(c.strip() for c in m.group(1).split('|')) for m in re.finditer(r'^\|(.+)\|\s*$', sec, re.M)]
rows = [r for r in rows if len(r) == 3 and r[0] not in ('Condition', '---')]
want = [(d['condition'], d['result'], d['enforced_by']) for d in reg['decisions']]
for w in want:
    if w not in rows:
        errors.append(f'AMP Section 7: no row reads {w[0]!r} | {w[1]!r} | {w[2]!r}')
for r in rows:
    if r not in want:
        errors.append(f'AMP Section 7: row {r[0]!r} is not in the register')

# (2) Enforcement.
entra = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(os.path.join(ROOT, 'infra', 'identity', 'entra', '*.tf')))
names = set(re.findall(r'display_name\s*=\s*"(KESTREL [^"$]+)"', entra))
names |= {'KESTREL ' + t for t in re.findall(r'^\s*"?[\w-]+"?\s*=\s*"((?:performer|program office)[^"]+)"', entra, re.M)}
detections = {x['name'] for f in glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'detections', '*.yaml'))
              for x in yaml.safe_load(open(f, encoding='utf-8'))['detections']}
for d in reg['decisions']:
    e = d['enforced_by']
    if e.startswith('KESTREL ') and e not in names:
        errors.append(f"{d['condition']}: no Conditional Access policy named {e!r} in the Entra root")
    elif e.startswith('Splunk detection '):
        # A decision a console checks locally is enforced by an alert. ID-1.10.3.
        if e.removeprefix('Splunk detection ') not in detections:
            errors.append(f"{d['condition']}: no Splunk detection named {e.removeprefix('Splunk detection ')!r}")
    elif not e.startswith('KESTREL ') and not e.startswith('Phase '):
        errors.append(f"{d['condition']}: enforced by neither a policy nor a named later phase")

# (3) Parties.
tfvars = read('infra', 'identity', 'entra', 'kestrel.auto.tfvars')
groups = re.search(r'^sign_in_groups = \{(.*?)^\}', tfvars, re.M | re.S).group(1)
agreements = yaml.safe_load(read('tools', 'interconnections', 'agreements.yaml'))
signed = {a['number'] for a in agreements['agreements'].values() if a.get('status') == 'signed'}
plan = [ipaddress.ip_network(c) for c in ('10.0.0.0/8',)]
seen = []
for name, p in reg['parties'].items():
    if not re.search(rf"^\s*{p['group']}\s*=", groups, re.M):
        errors.append(f"{name}: sign-in group {p['group']} is not in the Entra root")
    if not os.path.exists(os.path.join(ROOT, *p['delivery'].split('/'))):
        errors.append(f"{name}: delivery record {p['delivery']} does not exist")
    if p['agreement'] not in signed:
        errors.append(f"{name}: agreement {p['agreement']} is not a signed interconnection agreement")
    for c in p['egress_ranges']:
        net = ipaddress.ip_network(c)
        if any(net.overlaps(x) for x in plan):
            errors.append(f'{name}: egress {c} overlaps KESTREL\'s own address plan')
        for other, o in seen:
            if net.overlaps(o):
                errors.append(f'{name}: egress {c} overlaps {other}')
        seen.append((name, net))
    if p['quarantine_within_minutes'] > 15:
        errors.append(f"{name}: a failing device must leave the managed egress within 15 minutes")

# (4) Reach.
ra = yaml.safe_load(read('infra', 'network', 'remote-access.yaml'))
expected = {'performer': set(), 'parent-org': set()}
for p in ra['paths']:
    who = 'parent-org' if p['population'].startswith('Program office') else 'performer' if p['population'].startswith('Performer') else None
    if who:
        expected[who].add('proxy' if p['via'] == 'proxy' else 'vdi')
for name, apps in reg['reach'].items():
    if set(apps) != expected.get(name, set()):
        errors.append(f'{name}: reaches {sorted(apps)}, but the remote access register gives {sorted(expected.get(name, set()))}')

# (5) Desktop application IDs.
vendor = yaml.safe_load(read('infra', 'identity', 'vendor-support.yaml'))
known = {a['app_id'] for a in vendor['path']['vendor_apps_allowed']}
for a in reg['vdi_app_ids']:
    if a['app_id'] not in known:
        errors.append(f"{a['name']}: {a['app_id']} is not an Azure Virtual Desktop application ID the vendor path uses")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(reg['decisions'])} access decisions match AMP Section 7, {len(reg['parties'])} parties held to their managed egress")
