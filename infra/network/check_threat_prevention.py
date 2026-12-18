"""Check KESTREL's intrusion prevention settings. NE-3.2.1, NE-3.2.3 to NE-3.2.5.

The rules:
  (1) The subscription sits under a contract in the license register, and content
      installs automatically after a threshold of six to 48 hours.
  (2) Every application an allow rule names belongs to exactly one exposure class, so a
      new protocol cannot reach the rule base without a scoping decision.
  (3) Each rule set covers every severity once. The blocking set resets or drops
      critical, high, and medium matches, and the alert set only logs them.
  (4) Inbound, circuit, and outbound paths block, as the SADD requires.
  (5) A path in alert mode records when it started, a promotion window of at most 30
      days, and its approver. Once the window has passed on the demo clock, it fails
      unless the board extended it.
  (6) Signature tuning (NE-3.2.5). Each narrowing exempts named rule base addresses from
      one signature in one rule set, never every address, and names its alerts, its
      approver, and a review date the clock has not passed. The quarterly review is
      filed within its cadence: the latest record is no older than 92 days, or the first
      review is not yet due. A review record names every narrowing it decided.

Run from the repository root: python infra/network/check_threat_prevention.py [register]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
tp = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'threat-prevention.yaml'), encoding='utf-8'))
rb = yaml.safe_load(open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
licenses = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'licenses.yaml'), encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = []
SEVERITIES = {'critical', 'high', 'medium', 'low', 'informational'}
SERIOUS = {'critical', 'high', 'medium'}
BLOCKING = {'reset-both', 'reset-server', 'reset-client', 'drop', 'block-ip'}
PATHS = {'inbound', 'circuit', 'outbound', 'east-west'}

# (1) License and content.
if tp['license']['contract'] not in licenses['contracts']:
    errors.append(f"license contract {tp['license']['contract']} is not in the license register")
c = tp['content']
if c['action'] != 'download-and-install':
    errors.append('content must download and install on its own schedule')
if not 6 <= c['threshold_hours'] <= 48:
    errors.append('content must wait six to 48 hours before it installs')

# (2) Exposure.
owner = {}
for x in tp['exposure']:
    for a in x['applications']:
        if a in owner:
            errors.append(f"application {a} sits in two exposure classes")
        owner[a] = x['class']
for r in rb['rules']:
    if r['action'] == 'allow':
        for a in r['applications']:
            if a not in owner:
                errors.append(f"{r['name']}: application {a} belongs to no exposure class, so no rule set was scoped for it")

# (3) Rule sets.
for mode in ('block', 'alert'):
    rs = tp['rule_sets'].get(mode)
    if not rs:
        errors.append(f'the {mode} rule set is missing')
        continue
    seen = [s for r in rs['rules'] for s in r['severity']]
    if sorted(seen) != sorted(SEVERITIES):
        errors.append(f'the {mode} rule set must cover each severity exactly once')
    for r in rs['rules']:
        if set(r['severity']) & SERIOUS:
            if mode == 'block' and r['action'] not in BLOCKING:
                errors.append(f"block rule set: {r['name']} must reset or drop critical, high, and medium matches")
            if mode == 'alert' and r['action'] != 'alert':
                errors.append(f"alert rule set: {r['name']} must only log, so promotion changes nothing but the action")

# (4) and (5) Modes.
modes = tp['modes']
if set(modes) != PATHS:
    errors.append(f'modes must cover exactly {sorted(PATHS)}')
for p in ('inbound', 'circuit', 'outbound'):
    if modes.get(p, {}).get('mode') != 'block':
        errors.append(f'{p} paths must block')
for p, m in modes.items():
    if m.get('mode') not in tp['rule_sets']:
        errors.append(f'{p}: mode {m.get("mode")} has no rule set')
    if m.get('mode') != 'alert':
        continue
    try:
        since = dt.date.fromisoformat(str(m.get('alert_since')))
    except ValueError:
        errors.append(f'{p}: alert mode must record the date it started')
        continue
    days = m.get('promote_after_days') or 0
    if not 0 < days <= 30:
        errors.append(f'{p}: a path may stay in alert for at most 30 days')
    if not m.get('approver'):
        errors.append(f'{p}: alert mode must name who approves its promotion')
    ext = m.get('extension')
    if (clock - since).days > days and not (ext and re.fullmatch(r'CCB-\d{4}-\d{3}', str(ext.get('decision', ''))) and dt.date.fromisoformat(str(ext['until'])) >= clock):
        errors.append(f'{p}: in alert since {since}, past its {days} days, with no board extension')

# (6) Signature tuning. NE-3.2.5.
tu = tp.get('tuning') or {}
if tu.get('cadence') != 'quarterly' or not tu.get('approver'):
    errors.append('tuning: reviewed quarterly, with a named approver')
for n in tu.get('narrowings') or []:
    tid = n.get('threat_id', '?')
    if n.get('profile') not in ('vulnerability', 'spyware', 'sensor') or n.get('rule_set') not in tp['rule_sets'] and n.get('profile') != 'sensor':
        errors.append(f'{tid}: a narrowing names its profile and rule set')
    ex = n.get('exempt') or []
    if not ex or any(a in ('any', 'all') or a not in rb['addresses'] for a in ex):
        errors.append(f'{tid}: a narrowing exempts named rule base addresses, never every address')
    elif any(int(str(rb['addresses'][a]).split('/')[1] if '/' in str(rb['addresses'][a]) else 32) < 27 for a in ex):
        errors.append(f'{tid}: a narrowing exempts hosts, so each address object holds at most 32 addresses')
    for f in ('signature', 'reason', 'alerts', 'approver', 'decided'):
        if not n.get(f):
            errors.append(f'{tid}: a narrowing needs its {f}')
    try:
        if dt.date.fromisoformat(str(n.get('review_by'))) < clock:
            errors.append(f"{tid}: its review fell due on {n['review_by']}")
    except ValueError:
        errors.append(f'{tid}: a narrowing needs the date it is next reviewed')
rec_dir = os.path.join(os.path.dirname(sys.argv[1]) if len(sys.argv) > 1 else HERE, tu.get('records') or 'tuning-reviews')
records = sorted(f for f in (os.listdir(rec_dir) if os.path.isdir(rec_dir) else []) if re.fullmatch(r'\d{4}-q[1-4]\.yaml', f))
done = []
for f in records:
    r = yaml.safe_load(open(os.path.join(rec_dir, f), encoding='utf-8'))
    try:
        done.append(dt.date.fromisoformat(str(r.get('completed'))))
    except ValueError:
        errors.append(f'{f}: a filed review needs its completion date')
    decided = {x.get('threat_id') for x in r.get('narrowings') or []}
    for n in tu.get('narrowings') or []:
        if f == records[-1] and n.get('decided') and str(n['decided']) <= str(r.get('completed')) and n.get('threat_id') not in decided:
            errors.append(f"{f}: does not decide narrowing {n.get('threat_id')}")
try:
    first = dt.date.fromisoformat(str(tu.get('first_review_due')))
    if (done and (clock - max(done)).days > 92) or (not done and first < clock):
        errors.append('tuning: the quarterly review is overdue')
except ValueError:
    errors.append('tuning: needs the date its first review is due')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
alert = sorted(p for p, m in modes.items() if m['mode'] == 'alert')
print(f"{len(owner)} applications scoped into {len(tp['exposure'])} exposure classes, every path blocking"
      + (f" except {', '.join(alert)} in alert" if alert else ''))
