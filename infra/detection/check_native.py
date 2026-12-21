"""Check KESTREL's platform-native detection services. DE-1.1.1 and DE-1.1.4.

The rules:
  (1) Every service names its product, estate, and where it runs. A cloud plan for every
      subscription is turned on in both the hub and spoke roots, and one for every spoke in
      the spoke root, with the reason the hub needs none.
  (2) Every subscription a landing zone root deploys into is the hub's or a spoke's, so
      the roots that turn the plans on reach it.
  (3) Every file a service names exists and holds the text that turns it on. A held
      service names its variable, which defaults to off in the spoke root, and what it
      waits for.
  (4) Every service's alerts arrive through a Splunk source that exists, and every
      detection it names exists. A service that is on has a detection or joins Defender
      XDR's incidents.
  (5) A service that raises only some severities filters on exactly those in its
      detections, and one that raises all filters on none.
  (6) Every suppression names its service, alert type, entities, reason, approver, and
      change record, and expires within the policy's limit of the demo clock. CMP Section
      11 lists each one by its ID and states the limit.
  (7) The quality thresholds are set: the closings, a minimum number of findings, rates
      between 0 and 1, a disposition target for every severity routing.yaml knows, and a
      report that exists.

Run from the repository root: python infra/detection/check_native.py [native.yaml] [cmp-page]
"""
import datetime, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LZ = os.path.join(ROOT, 'infra', 'landing-zone')
SPLUNK = os.path.join(ROOT, 'infra', 'splunk')
args = sys.argv[1:] + [None] * 2
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'native.yaml'), encoding='utf-8'))
cmp_page = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'),
                encoding='utf-8').read().replace('\r\n', '\n')
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
WHERE = {'every subscription', 'every spoke', 'on premises', 'tenant'}
errors = []


def read(rel):
    p = os.path.join(ROOT, rel)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else None


def plans(root):
    """The Defender for Cloud plans a root's defender.tf turns on, including a for_each set."""
    tf = read(f'infra/landing-zone/{root}/defender.tf') or ''
    found = set(re.findall(r'resource_type\s*=\s*"(\w+)"', tf))
    for m in re.finditer(r'for_each\s*=\s*toset\(\[([^\]]*)\]\)', tf):
        found |= set(re.findall(r'"(\w+)"', m.group(1)))
    return found


detections = {}
for f in sorted(glob.glob(os.path.join(SPLUNK, 'detections', '*.yaml'))):
    for d in yaml.safe_load(open(f, encoding='utf-8'))['detections']:
        detections[d['name']] = d['search']
sources = {s['id'] for s in yaml.safe_load(open(os.path.join(SPLUNK, 'sources.yaml'), encoding='utf-8'))['sources']}
routing = yaml.safe_load(open(os.path.join(SPLUNK, 'routing.yaml'), encoding='utf-8'))
reports = set()
for f in sorted(glob.glob(os.path.join(SPLUNK, 'reports', '*.yaml'))):
    reports |= {r['name'] for r in yaml.safe_load(open(f, encoding='utf-8'))['reports']}
hub_plans, spoke_plans = plans('hub'), plans('spoke')
spoke_vars = read('infra/landing-zone/spoke/variables.tf') or ''

services = reg.get('services') or []
ids = [s.get('id') for s in services]
if len(set(ids)) != len(ids):
    errors.append('service IDs must be unique')
for s in services:
    sid = s.get('id', '?')
    # (1) Where it runs.
    for k in ('product', 'estate'):
        if not s.get(k):
            errors.append(f'{sid}: needs its {k}')
    where = s.get('where')
    if where not in WHERE:
        errors.append(f'{sid}: where must be one of {sorted(WHERE)}')
    wanted = s.get('plan')
    wanted = [wanted] if isinstance(wanted, str) else list(wanted or [])
    if where in ('every subscription', 'every spoke') and not wanted:
        errors.append(f'{sid}: a cloud service names its Defender for Cloud plan')
    for p in wanted:
        if p not in spoke_plans:
            errors.append(f'{sid}: plan {p} is not turned on in the spoke root')
        if where == 'every subscription' and p not in hub_plans:
            errors.append(f'{sid}: plan {p} is for every subscription but the hub root does not turn it on')
    if where == 'every spoke' and not s.get('why_spokes'):
        errors.append(f'{sid}: a plan for the spokes alone says why the hub needs none')
    # (3) The code that turns it on.
    if not s.get('enabled_by'):
        errors.append(f'{sid}: names the code that turns it on')
    for e in s.get('enabled_by') or []:
        text = read(e.get('file', ''))
        if text is None or e.get('text', '\0') not in text:
            errors.append(f"{sid}: {e.get('file')} does not hold {e.get('text')!r}")
    held = s.get('held')
    if held:
        var = held.get('variable', '')
        m = re.search(r'variable "' + re.escape(var) + r'" \{.*?default\s*=\s*(\w+)', spoke_vars, re.S)
        if not var or not m or m.group(1) != 'false' or not held.get('waits_for'):
            errors.append(f'{sid}: a held service names a spoke variable that defaults to false, and what it waits for')
    # (4) Where its alerts go.
    if s.get('source') not in sources:
        errors.append(f"{sid}: source {s.get('source')} is not in sources.yaml")
    for d in s.get('detections') or []:
        if d not in detections:
            errors.append(f'{sid}: detection {d!r} does not exist')
    if not held and not s.get('detections') and not s.get('joins'):
        errors.append(f'{sid}: a service that is on needs a detection, or joins Defender XDR incidents')
    # (5) The severity threshold.
    ra = s.get('raise_at')
    found = set()
    for d in s.get('detections') or []:
        q = detections.get(d, '')
        for m in re.finditer(r'\b(?:AlertSeverity|severity)\s*(?:IN\s*\(([^)]*)\)|=\s*"?(\w+)"?)', q):
            found |= {x.strip(' "').lower() for x in (m.group(1) or m.group(2)).split(',')}
    if ra == 'all':
        if found:
            errors.append(f'{sid}: raises all severities, but a detection filters on {sorted(found)}')
    elif isinstance(ra, list) and ra:
        if found != {x.lower() for x in ra}:
            errors.append(f'{sid}: raises {ra}, but its detections filter on {sorted(found) or "nothing"}')
    else:
        errors.append(f'{sid}: raise_at is all or a list of severities')

# (2) Every subscription is covered.
hub_sub = re.search(r'^subscription_id\s*=\s*"([^"]+)"', read('infra/landing-zone/hub/kestrel.auto.tfvars') or '', re.M)
covered = {hub_sub.group(1)} if hub_sub else set()
for f in glob.glob(os.path.join(LZ, 'spokes', '*.tfvars')):
    m = re.search(r'^subscription_id\s*=\s*"([^"]+)"', open(f, encoding='utf-8').read(), re.M)
    if m:
        covered.add(m.group(1))
for f in sorted(glob.glob(os.path.join(LZ, '*', '*.tfvars'))):
    for sub in re.findall(r'subscription_id\s*=\s*"([^"]+)"', open(f, encoding='utf-8').read()):
        if sub not in covered:
            errors.append(f'{os.path.relpath(f, ROOT)}: deploys into subscription {sub}, which neither the hub nor a spoke root covers')

# (6) Suppressions.
pol = reg.get('suppression_policy') or {}
limit = pol.get('max_days')
if not isinstance(limit, int) or not 0 < limit <= 365 or not pol.get('approved_by'):
    errors.append('suppression policy: needs an approver and a limit of at most a year')
    limit = 0
cmp11 = re.search(r'^## 11\. .*?(?=^## )', cmp_page, re.S | re.M)
cmp11 = cmp11.group(0) if cmp11 else ''
if f'{limit} days' not in cmp11:
    errors.append(f'CMP Section 11 must state the {limit}-day limit on a suppression')
for x in reg.get('suppressions') or []:
    xid = x.get('id', '?')
    for k in ('alert_type', 'entities', 'reason', 'approved_by', 'change'):
        if not x.get(k):
            errors.append(f'suppression {xid}: needs its {k}')
    if x.get('service') not in ids:
        errors.append(f"suppression {xid}: service {x.get('service')} is not in the register")
    exp = x.get('expires')
    if not isinstance(exp, datetime.date) or not clock < exp <= clock + datetime.timedelta(days=limit or 0):
        errors.append(f'suppression {xid}: must expire after the demo clock and within {limit} days of it')
    if f'`{xid}`' not in cmp11:
        errors.append(f'suppression {xid}: CMP Section 11 does not list it')

# (7) Quality thresholds.
q = reg.get('quality') or {}
if set(q.get('closings') or {}) != {'incident', 'explained', 'false_positive'}:
    errors.append('quality: names the status labels for an incident, an explained finding, and a false positive')
if not isinstance(q.get('min_findings'), int) or q['min_findings'] < 1 or not isinstance(q.get('window_days'), int):
    errors.append('quality: needs its window and a minimum number of findings')
for k in ('false_positive_rate', 'explained_rate', 'duplicate_rate'):
    if not isinstance(q.get(k), (int, float)) or not 0 < q[k] <= 1:
        errors.append(f'quality: {k} must be above 0 and at most 1')
if set(q.get('disposition_hours') or {}) != set(routing['severities']):
    errors.append('quality: needs a disposition target for every severity routing.yaml knows')
if q.get('report') not in reports:
    errors.append(f"quality: report {q.get('report')!r} is not a Splunk report")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(services)} native detection services, every subscription covered, '
      f"{len(reg.get('suppressions') or [])} suppressions, and the quality thresholds set.")
