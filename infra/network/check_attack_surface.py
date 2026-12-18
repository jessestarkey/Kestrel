"""Check KESTREL's external attack surface management. NE-3.7.1 to NE-3.7.4.

The rules:
  (1) Every seed is KESTREL's own: each domain is the public zone, and each address is an
      access point address inside an RFC 5737 documentation range, so nothing real is
      ever handed to the discovery service.
  (2) The job reaches exactly the two services' API hosts, and the rule base allows
      exactly those hosts under F30 from Platform Prod's cluster.
  (3) Every class names an owning team the SIP assigns work to and a VPMP tier. A leaked
      credential takes the forensic triage tier and is revoked within a day.
  (4) The CronJob runs exposure.py on the schedule this file gives, under its own service
      account, and mounts exactly the tokens this file names plus its service desk token,
      each granted to its identity.
  (5) Overdue findings are labeled and escalated, and the monthly review names its owner
      and has a record template.
  (6) The tenant sends new subscriptions to the quarantine group the management root
      builds, which denies every resource, and refuses subscriptions moved in. The group's
      name leaves out "kestrel", so the unsanctioned subscription query still reports it.

Run from the repository root: python infra/network/check_attack_surface.py [path-to-file]
"""
import ipaddress, json, os, re, sys
from urllib.parse import urlparse
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'attack-surface.yaml')
s = yaml.safe_load(open(path, encoding='utf-8'))
dns = yaml.safe_load(read('infra', 'network', 'dns.yaml'))
rb = yaml.safe_load(read('infra', 'network', 'rulebase.yaml'))
tiers = yaml.safe_load(read('infra', 'vpmp', 'tiers.yaml'))
workloads = yaml.safe_load(read('infra', 'identity', 'workloads.yaml'))
deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
teams = {re.split(r',| \(', o['team'])[0] for o in deps['outcomes']}
errors = []
DOC = [ipaddress.ip_network(n) for n in ('192.0.2.0/24', '198.51.100.0/24', '203.0.113.0/24')]

# (1) Seeds.
asm, leaks = s['services']['asm'], s['services']['leaks']
zone = dns['public_zone']['name']
ap = {ipaddress.ip_address(a) for a in dns['public_zone']['access_point_addresses']}
for d in asm['seeds'].get('domains') or []:
    if d != zone:
        errors.append(f'seed {d}: only the public zone {zone} may be a seed')
for a in asm['seeds'].get('addresses') or []:
    net = ipaddress.ip_network(a)
    if not any(net.subnet_of(n) for n in DOC):
        errors.append(f'seed {a}: outside the documentation ranges, so it could be someone else\'s address')
    elif not all(ip in ap for ip in net):
        errors.append(f'seed {a}: not an access point address in the public zone')
for d in leaks['perimeter'].get('email_domains') or []:
    if d != zone:
        errors.append(f'perimeter {d}: only the public zone may be a leak perimeter domain')

# (2) Reach.
hosts = {urlparse(x['api']).hostname for x in (asm, leaks)}
cat = rb['url_categories'].get('kestrel-exposure-services', {})
if set(cat.get('urls', [])) != hosts or cat.get('flows') != ['F30']:
    errors.append(f'the rule base must allow exactly {sorted(hosts)} under F30')
rule = next((r for r in rb['rules'] if r.get('url_category') == 'kestrel-exposure-services'), None)
if not rule or rule['source'] != ['plat-prod-cluster'] or rule['action'] != 'allow':
    errors.append("one rule must allow the services from Platform Prod's cluster subnet")
docs = [d for d in yaml.safe_load_all(read(*s['schedule']['intake']['deployment'].split('/'))) if d]
kinds = {d['kind']: d for d in docs}
fqdns = {f['matchName'] for d in docs if d['kind'] == 'CiliumNetworkPolicy' for e in d['spec']['egress'] for f in e.get('toFQDNs', [])}
if fqdns != hosts:
    errors.append(f'the job may reach by name exactly {sorted(hosts)}, not {sorted(fqdns)}')

# (3) Classes.
for name, c in s['classes'].items():
    if c.get('owner') not in teams:
        errors.append(f'{name}: {c.get("owner")} is not a team the SIP assigns work to')
    if c.get('tier') not in tiers['tiers']:
        errors.append(f'{name}: {c.get("tier")} is not a VPMP tier')
lc = s['classes'].get('leaked-credential', {})
if not tiers['tiers'].get(lc.get('tier'), {}).get('forensic_triage') or lc.get('revoke_within_hours', 99) > 24:
    errors.append('leaked-credential: takes the forensic triage tier and is revoked within 24 hours')

# (4) The job.
cron = kinds.get('CronJob', {})
pod = cron.get('spec', {}).get('jobTemplate', {}).get('spec', {}).get('template', {}).get('spec', {})
if cron.get('spec', {}).get('schedule') != s['schedule']['intake']['cron']:
    errors.append('the CronJob must run on the schedule this file gives')
if pod.get('serviceAccountName') != 'exposure-intake' or not any('/opt/exposure/exposure.py' in c.get('command', []) for c in pod.get('containers', [])):
    errors.append('the job must run exposure.py under its own service account')
spc = kinds.get('SecretProviderClass', {})
objects = set(re.findall(r'objectName: (\S+)', spc.get('spec', {}).get('parameters', {}).get('objects', '')))
want = {asm['token_secret'], leaks['token_secret'], 'exposure-intake-jira-token'}
if objects != want:
    errors.append(f'the job must mount exactly {sorted(want)}, not {sorted(objects)}')
ident = next((w for w in workloads['identities'] if w['name'] == 'exposure-intake'), {})
granted = {g['name'] for g in ident.get('vault_grants', [])}
if granted != want or ident.get('service_account') != 'exposure-intake':
    errors.append('the exposure-intake identity must hold exactly the tokens the job mounts')

# (5) Tracking and review.
t = s.get('tracking') or {}
if not (t.get('project') and t.get('overdue_label') and t.get('escalate_to')):
    errors.append('tracking: needs its project, overdue label, and escalation')
rv = s['schedule'].get('review') or {}
if rv.get('cadence') != 'monthly' or rv.get('owner') not in teams:
    errors.append('the review must be monthly, with an owning team')
elif not os.path.exists(os.path.join(os.path.dirname(path), rv.get('records', ''), 'TEMPLATE.yaml')):
    errors.append(f"the review's records need a template in {rv.get('records')}")

# (6) The tenant.
settings = {x['setting']: str(x['value']) for x in s.get('tenant_settings') or []}
q = re.search(r'resource "azurerm_management_group" "quarantine" \{\s*name\s*=\s*"([^"]+)"', read('infra', 'landing-zone', 'management', 'quarantine.tf'))
if not q or settings.get('Default management group for new subscriptions') != q.group(1):
    errors.append('new subscriptions must default to the quarantine group the management root builds')
elif 'kestrel' in q.group(1).lower():
    errors.append('the quarantine group\'s name may not contain kestrel, or the unsanctioned query would miss it')
if settings.get('Subscriptions entering the directory') != 'Allow no users':
    errors.append('subscriptions may not be moved into the tenant')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Attack surface: {len(asm['seeds'].get('domains') or []) + len(asm['seeds'].get('addresses') or [])} notional seeds, "
      f"{len(hosts)} services reached under F30, {len(s['classes'])} finding classes on VPMP tiers, and new subscriptions quarantined")
