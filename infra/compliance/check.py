"""Check the compliance monitoring schedule and the finding register. CO-1.2.1 to CO-1.2.3.

The schedule's rules:
  (1) Every surface runs under a row of the ConMon's monitoring frequency table and
      repeats that row's frequency. The cloud, container, host, and fleet rows each have
      a surface.
  (2) Each surface reads a format the schedule names, and its query or baseline exists
      in the repository. A window is at least the frequency it allows for.
  (3) A surface checked by hand in a maintenance window has no clock window and no
      automated correction.
The finding register's rules:
  (4) Every finding has a unique CF-year-number ID, a surface in the schedule, a severity
      the configuration monitoring register rates, an owning team, and a disposition.
  (5) An open finding past its deadline is bound to an open POA&M item. No finding
      carries milestones of its own.
  (6) A fixed finding was verified by an ISSO, by a rescan, after it was first seen and
      no later than the demo clock. A deviated finding cites an entry in a register the
      exception index lists, and an accepted one a granted risk acceptance.

Run from the repository root: python infra/compliance/check.py [schedule.yaml [findings.yaml [acceptances.yaml]]]
"""
import datetime as dt, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None, None, None]
sch = yaml.safe_load(open(args[0] or os.path.join(HERE, 'schedule.yaml'), encoding='utf-8'))
reg = yaml.safe_load(open(args[1] or os.path.join(HERE, 'findings.yaml'), encoding='utf-8'))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
plan = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Continuous-Monitoring-Plan.md'), encoding='utf-8').read()
section = plan.split('## 2. Monitoring and Assessment Frequencies', 1)[1].split('**Assessment frequencies.**', 1)[0]
conmon = {m.group(1): m.group(2) for m in re.finditer(r'^\| ([^|]+?) \| ([^|]+?) \|\s*$', section, re.M) if m.group(1) not in ('Check', '---')}
severities = load('infra', 'drift', 'monitoring.yaml')['severities']
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
poam = {i['id']: i for i in load('tools', 'poam', 'poam.yaml').get('items') or []}
acceptances = {a['id']: a for a in (yaml.safe_load(open(args[2], encoding='utf-8')) if args[2] else load('tools', 'risk', 'acceptances.yaml'))['acceptances']}
index = load('tools', 'exceptions', 'register.yaml')
registers = {r['id']: r['file'] for r in index['registers']}
letters = load('tools', 'appointments', 'register.yaml')['letters']
issos = {l['holder'] for l in letters if l['role'] == 'ISSO'}
NEEDED = ('Configuration and policy checks in the cloud', 'Container and benchmark checks',
          'Authenticated vulnerability scans of on-premises hosts', 'Fleet baseline checks')
errors = []


def hours(freq):
    """The longest gap a frequency allows, in hours, or None when it is not clock-based."""
    m = re.search(r'every (\d+) (hour|day)s?', freq, re.I)
    return int(m.group(1)) * (24 if m.group(2).lower() == 'day' else 1) if m else None


def when(v):
    v = str(v).replace('Z', '+00:00')
    t = dt.datetime.fromisoformat(v)
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


# (1) to (3)
ids = set()
for s in sch['surfaces']:
    sid = s['id']
    ids.add(sid)
    if conmon.get(s.get('conmon')) != s.get('frequency'):
        errors.append(f"{sid}: it runs under a ConMon monitoring row and repeats its frequency")
    if s.get('format') not in sch['formats']:
        errors.append(f"{sid}: {s.get('format')} is not a format the schedule names")
    for key in ('query', 'baseline'):
        v = s.get(key)
        if v and (v.startswith('infra/') or v.startswith('tools/')) and not os.path.exists(os.path.join(ROOT, v)):
            errors.append(f'{sid}: its {key} {v} is not in the repository')
    need = hours(s.get('frequency', ''))
    if s.get('format') == 'manual':
        if s.get('window_hours') is not None or s.get('automated_correction') is not False:
            errors.append(f'{sid}: a surface checked by hand has no clock window and no automated correction')
    elif need is None or not s.get('window_hours') or s['window_hours'] < need:
        errors.append(f'{sid}: its window must be at least the {need} hours its frequency allows')
    if not s.get('assets') or not s.get('owner'):
        errors.append(f'{sid}: a surface names the assets it covers and its owner')
for row in NEEDED:
    if row not in {s.get('conmon') for s in sch['surfaces']}:
        errors.append(f'the ConMon row "{row}" has no surface')
for k, v in sch['severity'].items():
    if v not in severities:
        errors.append(f'severity {k} maps to {v}, which the configuration monitoring register does not rate')

# (4) to (6)
seen = set()
now = dt.datetime.combine(clock, dt.time(23, 59), dt.timezone.utc)
for f in reg.get('findings') or []:
    fid = f.get('id', '?')
    if not re.fullmatch(r'CF-\d{4}-\d{3}', fid) or fid in seen:
        errors.append(f'{fid}: IDs are CF-year-number and unique')
    seen.add(fid)
    if f.get('surface') not in ids or f.get('severity') not in severities or not f.get('owner_team') or not f.get('rule') or not f.get('asset'):
        errors.append(f'{fid}: a finding names its asset, rule, a surface in the schedule, a rated severity, and its owning team')
        continue
    if 'milestones' in f:
        errors.append(f'{fid}: milestones belong to the POA&M item, not the finding')
    first = when(f['first_seen'])
    due = first + dt.timedelta(hours=severities[f['severity']]['fix_within_hours'])
    d = f.get('disposition')
    if d == 'open':
        p = poam.get(f.get('poam'))
        if due < now and (not p or p.get('status') == 'Completed'):
            errors.append(f'{fid}: it passed its deadline of {due:%Y-%m-%d} without an open POA&M item')
    elif d == 'fixed':
        x = f.get('fixed') or {}
        ok = x.get('verified_by') in issos and x.get('method') == 'rescan' and x.get('date')
        if not ok or not (first.date() <= dt.date.fromisoformat(str(x['date'])) <= clock):
            errors.append(f'{fid}: a fix is verified by an ISSO, by a rescan, between first seen and the demo clock')
    elif d == 'deviated':
        reg_id, _, entry = str(f.get('deviation_ref', '')).partition(':')
        path = registers.get(reg_id)
        if not path or not entry or entry not in open(os.path.join(ROOT, path), encoding='utf-8').read():
            errors.append(f'{fid}: a deviation cites an entry in a register the exception index lists')
    elif d == 'accepted':
        if (acceptances.get(f.get('acceptance')) or {}).get('status') != 'granted':
            errors.append(f'{fid}: an accepted finding cites a granted risk acceptance')
    else:
        errors.append(f'{fid}: the disposition is open, fixed, deviated, or accepted')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
fs = reg.get('findings') or []
print(f"Compliance monitoring: {len(sch['surfaces'])} surfaces on their ConMon rows and windows, "
      f"{len(fs)} findings, {sum(f['disposition'] == 'open' for f in fs)} open, none past its deadline without a POA&M item")
