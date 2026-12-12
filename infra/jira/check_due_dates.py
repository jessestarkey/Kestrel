"""Check the service desk's due dates and the VPMP tiering job against the VPMP. AP-5.12.1, DI-4.8.1, and DI-4.8.2.

The rules:
  (1) An untiered ticket takes the shortest tier's deadline, so no finding waits longest
      before the tiering job places it.
  (2) Dependency-Track's Jira template marks every ticket untiered and carries the labels
      the job reads: exposure, mission criticality, and agent calls. The release pipeline's
      tag script emits the same names, and every move-up label the job applies is one
      the template or the scanner sets.
  (3) The job's tier labels are exactly the tiers in infra/vpmp/tiers.yaml.
  (4) The job runs each hour in Dependency-Track's namespace, under its own service
      account, and its policies reach only the service desk and the two sources the
      tier table names, which the F30 advisory feed allow-list carries.

The tier table itself is checked against the VPMP by tools/vpmp/check.py.
Run from the repository root: python infra/jira/check_due_dates.py [repository-root]
"""
import os, re, sys
from urllib.parse import urlparse
import yaml

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
rule = yaml.safe_load(read('infra', 'jira', 'vpmp-due-dates.yaml'))
tiers = yaml.safe_load(read('infra', 'vpmp', 'tiers.yaml'))
template = read('infra', 'kubernetes', 'dependency-track', 'jira-template.peb')
clock = read('infra', 'pipeline', 'scripts', 'vpmp_clock.py')
job = read('infra', 'vpmp', 'tier.py')
docs = list(yaml.safe_load_all(read('infra', 'kubernetes', 'dependency-track', 'vpmp-tiering.yaml')))
rulebase = yaml.safe_load(read('infra', 'network', 'rulebase.yaml'))
errors = []

# (1) Untiered tickets.
shortest = min(v['days'] for v in tiers['tiers'].values())
if rule.get('untiered_due_days') != shortest or 'vpmp-untiered' not in str(rule.get('condition')):
    errors.append(f'an untiered ticket must take the shortest deadline, {shortest} days')
if f'plusDays({rule.get("untiered_due_days")})' not in str(rule.get('action_example')):
    errors.append('the rule must write the deadline it sets')

# (2) Labels.
if '"vpmp-untiered"' not in template:
    errors.append('the Jira template must mark every ticket untiered')
for label in ('exposure-internal', 'exposure-public', 'mission-critical', 'mission-essential', 'agent-callable'):
    if f'"{label}"' not in template:
        errors.append(f'the Jira template must carry {label} from the project')
    if f"'{label}'" not in clock and not (label.startswith('mission-') and 'tags.append(rating)' in clock):
        errors.append(f'the release pipeline must tag {label} the way the template reads it')
for label in tiers['move_up']:
    if f'"{label}"' not in template and label != 'admin-tier0':
        errors.append(f'{label}: the job moves on a label no ticket can carry')

# (3) The job's tier labels.
m = re.search(r"TIER_LABEL = .*?join\(\[(.*?)\]\)", job)
if not m or [x.strip(" '") for x in m.group(1).split(',')] != list(tiers['tiers']):
    errors.append('the job must recognize exactly the tiers in tiers.yaml')

# (4) The job's deployment.
kinds = {d['kind']: d for d in docs if d}
cron = kinds.get('CronJob', {})
pod = cron.get('spec', {}).get('jobTemplate', {}).get('spec', {}).get('template', {}).get('spec', {})
if not re.fullmatch(r'\d+ \* \* \* \*', str(cron.get('spec', {}).get('schedule'))):
    errors.append('the job must run each hour')
if cron.get('metadata', {}).get('namespace') != 'dependency-track' or pod.get('serviceAccountName') != 'vpmp-tiering':
    errors.append("the job must run in Dependency-Track's namespace under its own service account")
if not any('/opt/vpmp/tier.py' in c.get('command', []) for c in pod.get('containers', [])):
    errors.append('the job must run tier.py')
fqdns = {f['matchName'] for d in docs if d and d['kind'] == 'CiliumNetworkPolicy' for e in d['spec']['egress'] for f in e.get('toFQDNs', [])}
hosts = {urlparse(u).hostname for u in tiers['sources'].values()}
if fqdns != hosts:
    errors.append(f'the job may reach only its sources {sorted(hosts)}, not {sorted(fqdns)}')
feeds = set(rulebase.get('url_categories', {}).get('kestrel-advisory-feeds', {}).get('urls', []))
for h in sorted(hosts - feeds):
    errors.append(f'{h}: the firewall does not allow it on the F30 advisory feeds')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Untiered tickets take {shortest} days, the template and release tags carry the job's inputs, "
      f"and the hourly job reaches only the service desk and {len(hosts)} sources the firewall allows")
