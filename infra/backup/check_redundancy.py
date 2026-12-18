"""Check that every backup has a copy in another failure domain, fresh enough for its
recovery point. RC-2.3.2.

The rules:
  (1) Every failure domain names its site, platform, and credentials, and every
      repository and store in jobs.yaml sits in one.
  (2) Every Veeam backup job is copied by a copy job that runs as each restore point
      completes. Its targets reach the alternate site, on-premises and outside the cloud
      tenant, and a cloud region away from both on-premises sites.
  (3) Each copy is at most one job interval behind, and that is no longer than the
      recovery point of the system's objective.
  (4) Every system in place, other than one rebuilt from code, is copied by Veeam, is
      placed below with copies outside its primary's domain and windows within its
      recovery point, or is named in an open gap with an owner, a disposition, and a due
      date not yet passed.
  (5) The backup store and the recovery network are in US Gov Arizona.
  (6) The Contingency Plan's Section 4 lists each placement and each gap.

Run from the repository root: python infra/backup/check_redundancy.py [redundancy.yaml]
"""
import datetime, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INFRA = os.path.join(ROOT, 'infra')
load = lambda p: yaml.safe_load(open(p, encoding='utf-8'))
red = load(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'redundancy.yaml'))
# The test points these at edited copies.
jobs = load(os.environ.get('BACKUP_JOBS') or os.path.join(HERE, 'jobs.yaml'))
cp = open(os.environ.get('BACKUP_CP') or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read()
coverage = load(os.path.join(HERE, 'coverage.yaml'))
bia = load(os.path.join(INFRA, 'inventory', 'business-impact.yaml'))
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
TEAMS = {'Platform Team', 'Platform Team (Tier 0 administrators)', 'Security Team', 'Security Team (ISSM)', 'Program Office', 'Data Team'}
rpo = {str(k): v['rpo'] for k, v in bia['objectives'].items()}
systems = {s['name']: s for s in coverage['systems']}
errors = []

# (1) Failure domains.
domains = red.get('failure_domains') or {}
for name, d in domains.items():
    if not all(str((d or {}).get(f) or '').strip() for f in ('site', 'platform', 'credentials')):
        errors.append(f'failure domain {name}: names no site, platform, or credentials')
    if (d or {}).get('platform') not in ('on-premises', 'cloud'):
        errors.append(f'failure domain {name}: platform is on-premises or cloud')
repo_domain = red.get('repositories') or {}
stores = set((jobs.get('veeam') or {}).get('repositories') or {}) | {j['id'] for j in jobs.get('jobs') or [] if j.get('store')}
for r in sorted(stores):
    if repo_domain.get(r) not in domains:
        errors.append(f'{r}: sits in no failure domain')

# (2) and (3) Veeam copies.
vjobs = {j['id']: j for j in jobs.get('jobs') or [] if j['platform'] == 'veeam'}
copies = [j for j in vjobs.values() if j.get('kind') == 'backup-copy']
copied = {}
for c in copies:
    if c.get('schedule_minutes') != 0:
        errors.append(f"copy job {c['id']}: must run as each restore point completes, not every {c.get('schedule_minutes')} minutes")
    targets = {repo_domain.get(t) for t in c.get('targets') or []}
    primaries = {repo_domain.get(vjobs[s].get('repository')) for s in c.get('sources') or [] if s in vjobs}
    on_prem = {t for t in targets if domains.get(t, {}).get('platform') == 'on-premises'} - primaries
    cloud = {t for t in targets if domains.get(t, {}).get('platform') == 'cloud'}
    if not on_prem:
        errors.append(f"copy job {c['id']}: keeps no copy at another on-premises site, outside the cloud tenant")
    if not cloud:
        errors.append(f"copy job {c['id']}: keeps no copy in a cloud region, away from both on-premises sites")
    for s in c.get('sources') or []:
        copied[s] = c
for j in vjobs.values():
    if j.get('kind') == 'backup-copy':
        continue
    if j['id'] not in copied:
        errors.append(f"job {j['id']}: no copy job takes its restore points off site")
        continue
    sys_ = systems.get(j['system'], {})
    limit = rpo.get(str(sys_.get('recovery_objective')))
    if limit is not None and j.get('schedule_minutes', 10**6) > limit:
        errors.append(f"job {j['id']}: its off-site copy can be {j.get('schedule_minutes')} minutes behind, more than its objective's {limit}-minute recovery point")

# (4) Every system in place.
veeam_systems = {j['system'] for j in vjobs.values()}
placed = {}
for p in red.get('placements') or []:
    name = p.get('system')
    s = systems.get(name)
    if not s:
        errors.append(f'placement {name!r}: is not a system in the coverage baseline')
        continue
    placed[name] = p
    limit = rpo.get(str(s.get('recovery_objective')))
    if p.get('primary') not in domains:
        errors.append(f"{name}: its primary {p.get('primary')!r} is not a failure domain")
    if not p.get('copies'):
        errors.append(f'{name}: names no copies')
    for c in p.get('copies') or []:
        if c.get('domain') not in domains or c.get('domain') == p.get('primary'):
            errors.append(f"{name}: a copy in {c.get('domain')!r} is not in a failure domain apart from its primary")
        if not str(c.get('how') or '').strip():
            errors.append(f"{name}: a copy in {c.get('domain')} does not say how it gets there")
        if limit is not None and int(c.get('lag_minutes', 10**6)) > limit:
            errors.append(f"{name}: its copy in {c.get('domain')} can be {c.get('lag_minutes')} minutes behind, more than its {limit}-minute recovery point")
gapped = set()
for g in red.get('gaps') or []:
    gid = g.get('id', '?')
    for f in ('finding', 'plan'):
        if not str(g.get(f) or '').strip():
            errors.append(f'{gid}: names no {f}')
    if g.get('owner') not in TEAMS or g.get('disposition') not in ('protect', 'accept', 'retire'):
        errors.append(f'{gid}: needs an owner the board lists and a disposition of protect, accept, or retire')
    try:
        if datetime.date.fromisoformat(str(g.get('due'))) < clock:
            errors.append(f"{gid}: was due {g.get('due')} and is still open")
    except ValueError:
        errors.append(f"{gid}: due {g.get('due')!r} is not a date")
    for n in g.get('systems') or []:
        if n not in systems:
            errors.append(f'{gid}: names {n!r}, which is not a system in the baseline')
        if n in placed or n in veeam_systems:
            errors.append(f'{gid}: {n} already has an off-site copy, so it is not a gap')
        gapped.add(n)
for name, s in systems.items():
    if s.get('status') != 'in-place' or s.get('workstream') == 'rebuilt':
        continue
    if name not in veeam_systems | set(placed) | gapped:
        errors.append(f'{name}: in place, but nothing places a copy outside its primary failure domain and no gap names it')
if red.get('air_gapped') not in ('none', None) and 'rotation' not in str(red.get('air_gapped')):
    errors.append('an air-gapped enclave replaces replication with offline media, and names its rotation')

# (5) The second region.
store = open(os.path.join(INFRA, 'landing-zone', 'backup', 'main.tf'), encoding='utf-8').read()
net = open(os.path.join(INFRA, 'landing-zone', 'recovery-keys', 'main.tf'), encoding='utf-8').read()
if not re.search(r'resource "azurerm_resource_group" "backup" \{[^}]*location\s*=\s*"usgovarizona"', store):
    errors.append('the immutable backup store must sit in US Gov Arizona')
if 'location                   = "usgovarizona"' not in net:
    errors.append('the recovery network must sit in US Gov Arizona')

# (6) The plan.
sec4 = re.search(r'^## 4\. .*?(?=^## )', cp, re.M | re.S)
text = sec4.group(0) if sec4 else ''
for p in red.get('placements') or []:
    if f"| {p.get('system')} |" not in text:
        errors.append(f"the Contingency Plan's Section 4 does not list the placement of {p.get('system')}")
for g in red.get('gaps') or []:
    if f"`{g.get('id')}`" not in text:
        errors.append(f"the Contingency Plan's Section 4 does not list gap {g.get('id')}")
if '| Veeam backup sets |' not in text:
    errors.append("the Contingency Plan's Section 4 does not list the Veeam backup sets' placement")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(vjobs) - len(copies)} Veeam jobs copied off site, {len(domains)} failure domains, "
      f"{len(placed)} other systems placed, {len(red.get('gaps') or [])} gap open, every window within its recovery point")
