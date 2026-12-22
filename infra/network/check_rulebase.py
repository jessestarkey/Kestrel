"""Check KESTREL's shared firewall rule base. NE-1.1.2, NE-2.4.6, and NE-2.4.7.

The rules:
  (1) Every allow rule cites at least one data flow, and every cited flow exists in the
      system description's flow table.
  (2) No allow rule has both an open source and an open destination, and every allow
      names its applications.
  (3) Dev/test zones reach a production zone only for F25's shared services in
      Platform Prod.
  (4) Nothing crosses between the two mission teams' zones, which keeps the payload
      vendor split.
  (5) Traffic to the outside goes only to named URL categories, named time servers, or
      the owners' dynamic lists, and only for the outbound flows.
  (6) The last rule denies everything else.
  (7) Every zone a rule names exists, and every address a rule names is defined.
  (8) Each spoke's address matches its range in landing-zone/spokes, and the site
      ranges match hybrid-connectivity.yaml.
  (9) A management network is never a rule's destination, and as a source it sends
      only logs, for F43, to the security monitoring segment.
  (10) Every service a rule names is defined, and the log rules for F10 and F43 cover
      every syslog listener port in infra/splunk, and F10 also Splunk's receiving port.

Run from the repository root: python infra/network/check_rulebase.py
"""
import ipaddress, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
rb = yaml.safe_load(open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
hybrid = yaml.safe_load(open(os.path.join(HERE, 'hybrid-connectivity.yaml'), encoding='utf-8'))
flows = set(re.findall(r'^\| (F\d+) \|', open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read(), re.M))
errors = []

zones = set(rb['zones']['spokes'] + rb['zones']['sites'] + rb['zones']['external'] + rb['zones'].get('management', []))
MGMT = {'hub-management', 'dc-oob-management', 'alt-oob-management'}
devtest = {z for z in rb['zones']['spokes'] if z.endswith('-devtest')}
prod = {z for z in rb['zones']['spokes'] if not z.endswith('-devtest')}
mt1 = {z for z in zones if z.startswith('mt1-')}
mt2 = {z for z in zones if z.startswith('mt2-')}
names = set(rb['addresses']) | set(rb['fqdn_addresses']) | set(rb['dynamic_lists']) | set(rb.get('dynamic_groups') or {}) | {'any'}
OUTBOUND = {'F11', 'F12', 'F13', 'F29', 'F30', 'F31'}

for r in rb['rules']:
    n, allow = r['name'], r['action'] == 'allow'
    for z in r['from'] + r['to']:
        if z != 'any' and z not in zones:
            errors.append(f'{n}: zone {z} is not defined')
    for a in r['source'] + r['destination']:
        if a not in names:
            errors.append(f'{n}: address {a} is not defined')
    if not allow:
        continue
    if MGMT & set(r['destination']):
        errors.append(f'{n}: nothing may open a connection into a management network')
    if MGMT & set(r['source']) and not (r['flows'] == ['F43'] and r['destination'] == ['dc-security-monitoring'] and set(r['applications']) == {'ssl'}):
        errors.append(f'{n}: a management network sends only logs, for F43, to security monitoring')
    if not r['flows']:
        errors.append(f'{n}: an allow rule must cite the data flows it carries')
    for f in r['flows']:
        if f not in flows:
            errors.append(f'{n}: flow {f} is not in the system description')
    if r['source'] == ['any'] and r['destination'] == ['any']:
        errors.append(f'{n}: an allow rule may not be open at both ends')
    if not r['applications'] or 'any' in r['applications']:
        errors.append(f'{n}: an allow rule must name its applications')
    src, dst = set(r['from']), set(r['to'])
    if src & devtest and dst & prod and not (dst == {'plat-prod'} and 'F25' in r['flows']):
        errors.append(f'{n}: dev/test reaches production only for F25 shared services')
    if (src & mt1 and dst & mt2) or (src & mt2 and dst & mt1):
        errors.append(f'{n}: nothing may cross between the mission teams')
    if 'outside' in dst:
        if not set(r['flows']) <= OUTBOUND:
            errors.append(f'{n}: only the outbound flows may reach the outside')
        named = r.get('url_category') or (r['destination'] != ['any'] and set(r['destination']) <= set(rb['fqdn_addresses']) | set(rb['dynamic_lists']))
        if not named:
            errors.append(f'{n}: outside traffic must go to a named URL category, time server, or dynamic list')
        if r.get('url_category') and r['url_category'] not in rb['url_categories']:
            errors.append(f"{n}: URL category {r['url_category']} is not defined")

last = rb['rules'][-1]
if not (last['action'] == 'deny' and last['from'] == ['any'] and last['to'] == ['any'] and last['source'] == ['any'] and last['destination'] == ['any']):
    errors.append('the last rule must deny everything else')

for spoke in rb['zones']['spokes']:
    # A spoke's values file, or for the recovery key network its own root's values.
    path = os.path.join(ROOT, 'infra', 'landing-zone', 'spokes', f'{spoke}.tfvars')
    if not os.path.exists(path):
        path = os.path.join(ROOT, 'infra', 'landing-zone', spoke, 'kestrel.auto.tfvars')
    t = open(path, encoding='utf-8').read()
    m = re.search(r'^address_space\s*=\s*"([^"]+)"', t, re.M)
    if not m or rb['addresses'].get(spoke) != m.group(1):
        errors.append(f'{spoke}: address {rb["addresses"].get(spoke)} does not match its spoke file')
for site, key in (('datacenter', 'data_center'), ('alternate-site', 'alternate_site')):
    if rb['addresses'][site] != hybrid['address_ranges'][key]:
        errors.append(f'{site}: does not match hybrid-connectivity.yaml')
for name, cidr in rb['addresses'].items():
    net = ipaddress.ip_network(cidr)
    parents = [p for p, c in rb['addresses'].items() if p != name and net != ipaddress.ip_network(c) and net.subnet_of(ipaddress.ip_network(c))]
    if name not in zones and not parents:
        errors.append(f'{name}: sits inside no zone\'s range')

# (10) Services, and the ports Splunk listens on.
def ports(svc):
    lo, _, hi = str(rb['services'][svc]['port']).partition('-')
    return set(range(int(lo), int(hi or lo) + 1))
for r in rb['rules']:
    for svc in r.get('services', []):
        if svc not in rb.get('services', {}):
            errors.append(f"{r['name']}: service {svc} is not defined")
sources = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'sources.yaml'), encoding='utf-8'))['sources']
platform = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'platform.yaml'), encoding='utf-8'))
listeners = {s['listen']['port'] for s in sources if 'listen' in s}
for flow, need in (('F10', listeners | {platform['cluster']['receiving_port']}), ('F43', listeners)):
    rule = next((r for r in rb['rules'] if flow in r['flows'] and 'dc-security-monitoring' in r['destination']), None)
    if rule is None:
        continue
    if not rule.get('services'):
        errors.append(f"{rule['name']}: carries TLS logs on Splunk's ports but uses application-default, where ssl means 443")
    have = set().union(*[ports(s) for s in rule.get('services', []) if s in rb.get('services', {})])
    for port in sorted(need - have):
        errors.append(f"{flow}: Splunk listens on {port}, which the rule's services do not allow")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
allows = sum(r['action'] == 'allow' for r in rb['rules'])
print(f"{len(rb['rules'])} rules ({allows} allow, each traced to its flows), {len(zones)} zones, {len(rb['addresses'])} addresses")
