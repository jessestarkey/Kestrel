"""Check the physical access integration. ID-1.10.1, under AMP Section 4.

The rules:
  (1) Every KESTREL site has a physical access control system with an operator outside
      KESTREL and a delivery record from that operator, and no site is listed twice.
  (2) Every area sits at a listed site and is granted by bundles from entitlements.yaml
      or privileged tiers from roles.yaml, never by nothing. A Tier 0 area is granted
      only by Tier 0.
  (3) Every site has at least one area, so its roster is never empty by design.
  (4) The roster carries the anchor, carries no field beyond the allowed set, and a
      person absent from it loses their areas.
  (5) AMP Section 4 names the roster, its request type, and its daily run.
  (6) A departure opens the removal request from the personnel sync, on the loop over its
      disable decisions, and the removal lands no later than the accounts' own disable.
      Every operator's delivery exists, and AMP Section 4 names the request and its
      hours. ID-1.10.2.
  (7) Badge events arrive through a Splunk source with the named sourcetype, carrying the
      DoD ID number, site, area, direction, and result. A report writes the identity
      lookup. Each console's detection exists, reads the badge events and the lookup, and
      names only KESTREL areas. Every site with areas is correlated or says why not, and
      AMP Section 7 names each detection. ID-1.10.3.
  (8) Reconciliation runs quarterly with the script, whose finding kinds are the
      register's. Every record names its date and listed sites, and every finding is a
      known kind with its removal request, closed within the limit. AMP Section 4 names
      the quarterly reconciliation. ID-1.10.4.

Run from the repository root: python infra/identity/check_pacs.py [pacs.yaml]
"""
import datetime, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'pacs.yaml'), encoding='utf-8'))
load = lambda name: yaml.safe_load(open(os.path.join(HERE, name), encoding='utf-8'))
bundles = {b['id'] for b in load('entitlements.yaml')['bundles']}
tiers = {g['tier'] for g in load('roles.yaml')['groups']}
amp = ' '.join(open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
               .split('## 4. Account Lifecycle')[1].split('\n## ')[0].split())
amp7 = ' '.join(open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
                .split('## 7. Session and Risk-Based Access')[1].split('\n## ')[0].split())
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
SPLUNK = os.path.join(ROOT, 'infra', 'splunk')
SITES = {'datacenter', 'alternate-site', 'os1', 'os2'}
ALLOWED = {'dod_id', 'display_name', 'team', 'areas'}
errors = []

# (1)
listed = [s['site'] for s in reg['systems']]
for s in sorted(SITES - set(listed)):
    errors.append(f'{s}: a KESTREL site with no physical access control system listed')
for s in sorted({x for x in listed if listed.count(x) > 1}):
    errors.append(f'{s}: listed twice')
for s in reg['systems']:
    if s['site'] not in SITES:
        errors.append(f"{s['site']}: not a KESTREL site")
    if not s.get('operator') or 'KESTREL' in s['operator']:
        errors.append(f"{s['site']}: its system is operated outside KESTREL, by the PSO or the facility")
    if not s.get('delivery') or not os.path.exists(os.path.join(ROOT, s['delivery'])):
        errors.append(f"{s['site']}: its operator's delivery record is missing")

# (2) and (3)
for a in reg['areas']:
    if a['site'] not in listed:
        errors.append(f"{a['id']}: sits at {a['site']}, which has no system listed")
    if not a.get('bundles') and not a.get('tiers'):
        errors.append(f"{a['id']}: no bundle or tier grants it")
    for b in a.get('bundles', []):
        if b not in bundles:
            errors.append(f"{a['id']}: {b} is not a bundle in entitlements.yaml")
    for t in a.get('tiers', []):
        if t not in tiers:
            errors.append(f"{a['id']}: {t} is not a tier in roles.yaml")
    if 'tier0' in a['id'] and (a.get('bundles') or a.get('tiers') != ['tier0']):
        errors.append(f"{a['id']}: a Tier 0 area is granted only by Tier 0")
for s in sorted(set(listed) - {a['site'] for a in reg['areas']}):
    errors.append(f'{s}: has no area KESTREL grants')

# (4)
fields = reg['roster']['fields']
if reg['anchor'] not in fields:
    errors.append('roster: every row carries the anchor')
for f in sorted(set(fields) - ALLOWED):
    errors.append(f'roster: {f} is not a field the badge offices receive')
if reg['roster'].get('absent_means') != 'remove' or reg['roster'].get('runs') != 'daily':
    errors.append('roster: built daily, and a person absent from it loses their areas')

# (5)
for phrase in (reg['roster']['request_type'], 'pacs.yaml', 'daily'):
    if phrase not in amp:
        errors.append(f'AMP Section 4 does not state {phrase!r}')

# (6) Removal on departure.
lc = reg.get('lifecycle') or {}
enrollment = load('enrollment.yaml')
play = open(os.path.join(ROOT, 'infra', 'ansible', lc.get('sent_by') or 'missing.yml'), encoding='utf-8').read() \
    if os.path.exists(os.path.join(ROOT, 'infra', 'ansible', lc.get('sent_by') or 'missing.yml')) else ''
task = next((b for b in play.split('\n    - name: ') if 'physical access removal' in b.lower()), '')
if lc.get('trigger') != 'departure' or not lc.get('removal_request'):
    errors.append('lifecycle: a departure opens a named removal request')
if 'personnel.disable' not in task or "lifecycle.removal_request" not in task:
    errors.append(f"lifecycle: {lc.get('sent_by')} does not open the removal request for each disable decision")
if not isinstance(lc.get('removal_within_hours'), int) or lc['removal_within_hours'] > enrollment['sync']['disable_within_hours']:
    errors.append('lifecycle: the badge removal lands no later than the accounts are disabled')
for d in lc.get('delivery') or ['missing']:
    if not os.path.exists(os.path.join(ROOT, d)):
        errors.append(f'lifecycle: the delivery {d} is missing')
for phrase in (lc.get('removal_request', '?'), f"{lc.get('removal_within_hours')} hours"):
    if phrase not in amp:
        errors.append(f'AMP Section 4 does not state {phrase!r}')

# (7) Correlation.
co = reg.get('correlation') or {}
srcs = {s['id']: s for s in yaml.safe_load(open(os.path.join(SPLUNK, 'sources.yaml'), encoding='utf-8'))['sources']}
src = srcs.get(co.get('source'))
if not src or co.get('sourcetype') != (src.get('parser') or {}).get('sourcetype'):
    errors.append(f"correlation: {co.get('source')} is not a Splunk source carrying {co.get('sourcetype')}")
for f in ('dod_id', 'site', 'area', 'direction', 'result'):
    if f not in (co.get('fields') or []):
        errors.append(f'correlation: badge events carry no {f}')
reports = ' '.join(r['search'] for f in glob.glob(os.path.join(SPLUNK, 'reports', '*.yaml'))
                   for r in yaml.safe_load(open(f, encoding='utf-8'))['reports'])
if f"outputlookup {co.get('identity_lookup')}" not in reports:
    errors.append(f"correlation: no report writes {co.get('identity_lookup')}")
dets = {d['name']: d for f in glob.glob(os.path.join(SPLUNK, 'detections', '*.yaml'))
        for d in yaml.safe_load(open(f, encoding='utf-8'))['detections']}
area_ids = {a['id']: a['site'] for a in reg['areas']}
watched = set()
for c in co.get('consoles') or []:
    d = dets.get(c.get('detection'))
    if not d:
        errors.append(f"correlation: the detection {c.get('detection')!r} is missing")
        continue
    if co['sourcetype'] not in d['search'] or co['identity_lookup'] not in d['search']:
        errors.append(f"correlation: {c['detection']} does not read the badge events and the identity lookup")
    for a in c.get('areas') or []:
        if a not in area_ids:
            errors.append(f"correlation: {a} is not a KESTREL area")
        elif f'"{a}"' not in d['search']:
            errors.append(f"correlation: {c['detection']} does not compare sign-ins with {a}")
        else:
            watched.add(area_ids[a])
    if c['detection'] not in amp7:
        errors.append(f"AMP Section 7 does not name {c['detection']!r}")
skipped = {n['site'] for n in co.get('not_correlated') or [] if n.get('reason')}
for s in sorted(set(area_ids.values()) - watched - skipped):
    errors.append(f'correlation: {s} has areas, but no console is correlated there and no reason is given')
if not os.path.exists(os.path.join(ROOT, co.get('delivery') or 'missing')):
    errors.append("correlation: the PSO's badge event delivery is missing")

# (8) Reconciliation.
rc = reg.get('reconciliation') or {}
sys.path.insert(0, HERE)
kinds = set(re.findall(r"'kind': '([a-z-]+)'", open(os.path.join(HERE, 'pacs_reconcile.py'), encoding='utf-8').read()))
if rc.get('cadence') != 'quarterly' or not os.path.exists(os.path.join(HERE, rc.get('script') or 'missing')):
    errors.append('reconciliation: runs quarterly with its script')
if set(rc.get('findings') or {}) != kinds:
    errors.append(f"reconciliation: the register's finding kinds differ from the script's, {sorted(kinds)}")
for d in rc.get('delivery') or ['missing']:
    if not os.path.exists(os.path.join(ROOT, d)):
        errors.append(f'reconciliation: the delivery {d} is missing')
limit = rc.get('close_within_days') or 0
for r in reg.get('reconciliations') or []:
    rid = r.get('id', '?')
    if not r.get('date') or not set(r.get('sites') or []) or not set(r['sites']) <= set(listed):
        errors.append(f'{rid}: a run names its date and the listed sites it covered')
    for f in r.get('findings') or []:
        if f.get('kind') not in kinds or not f.get('request'):
            errors.append(f"{rid}: a finding is a known kind with its removal request")
        closed = f.get('closed')
        if isinstance(r.get('date'), datetime.date):
            due = r['date'] + datetime.timedelta(days=limit)
            if (closed is None and clock > due) or (isinstance(closed, datetime.date) and closed > due):
                errors.append(f"{rid}: a finding for {f.get('dod_id')} was not closed within {limit} days")
if 'quarter' not in amp or 'pacs_reconcile.py' not in amp:
    errors.append('AMP Section 4 does not state the quarterly reconciliation and its script')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Physical access: {len(reg['systems'])} sites, {len(reg['areas'])} areas granted by role, a daily roster of {len(fields)} fields")
