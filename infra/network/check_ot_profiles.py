"""Check the ground segment's learned traffic profiles. NE-3.8.1 to NE-3.8.4.

The rules:
  (1) Guardian learns both the network and the process, per zone, with two-phase
      switching, so a zone moves to protecting only by a recorded decision.
  (2) Every operating site and the bench has a profile. A protecting profile spans at
      least min_days and both teams approved it, and at an operating site it observed
      every required event of the operational cycle.
  (3) Every live zone has a detection approach, the security profile is the sensors' own,
      and the network alerts are the zone model's.
  (4) The conversation profile report reads the active conduit rules, keeps profile_days,
      leaves out unexplained hours, and writes the lookup the rate and silence detections
      read. Those detections apply the register's sigma, floors, minimum history, and
      presence share.
  (5) Every alerting detection exists, goes to the fleet watch, writes nothing, names the
      deviating conversation, the process each zone pair of the register carries, and the
      maintenance window the zone model sets. The process detection reads every process
      alert, and each process context key is a zone pair an active conduit joins.
  (6) A mute names one alert type between two hosts, a reason, a change record, and a
      review date after the clock, and never mutes a process alert in a zone that
      commands aircraft.
  (7) Every re-profiling record names an approved change record, a site, live zones, an
      allowed method within max_days, learns only what the change record expected, has
      nothing unexplained, and both teams approved it.
  (8) CMP Section 11 describes the profiling, the tuning, and re-profiling only from a
      change record.

Run from the repository root:
  python infra/network/check_ot_profiles.py [ot-profiles.yaml] [detections-dir] [reports-dir] [reprofiles-dir]
"""
import datetime, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 4
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'ot-profiles.yaml'), encoding='utf-8'))
DET = args[1] or os.path.join(ROOT, 'infra', 'splunk', 'detections')
REP = args[2] or os.path.join(ROOT, 'infra', 'splunk', 'reports')
REC = args[3] or os.path.join(ROOT, reg['reprofiling']['records'])
zones = load('infra', 'network', 'ot-zones.yaml')
sensors = load('infra', 'network', 'ot-sensors.yaml')
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json')))['as_of'])
cmp_ = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
dets = {d['name']: d for f in sorted(glob.glob(os.path.join(DET, '*.yaml'))) for d in yaml.safe_load(open(f, encoding='utf-8'))['detections']}
reps = {r['name']: r for f in sorted(glob.glob(os.path.join(REP, '*.yaml'))) for r in yaml.safe_load(open(f, encoding='utf-8'))['reports']}
flat = lambda q: ' '.join(q.split())
TEAMS = {'Fleet Operations', 'Security Team'}
WRITES = re.compile(r'\|\s*(collect|outputlookup|sendalert|sendemail|delete|outputcsv)\b')
errors = []

# (1) Learning.
ln = reg['learning']
if set(ln['goals']) != {'network', 'process'} or not all(ln['goals'].values()):
    errors.append('learning: Guardian must learn both the network and the process')
if ln.get('phase_switching') != 'two-phase':
    errors.append('learning: only two-phase switching makes the move to protecting a recorded decision')
if ln.get('configured_per') != 'zone':
    errors.append('learning: the learning settings are set per zone')

# (2) Profiles.
win = reg['window']
sites = {s['id'] for s in zones['sites']}
prof = {p['site']: p for p in reg['profiles']}
for s in sorted((sites | {'bench'}) - set(prof)):
    errors.append(f'{s}: has no profile')
for s, p in prof.items():
    if s not in sites | {'bench'}:
        errors.append(f'{s}: a profile for a site the zone model lacks')
    if p.get('status') not in ('learning', 'protecting'):
        errors.append(f"{s}: status {p.get('status')!r} is neither learning nor protecting")
    if p.get('status') == 'protecting':
        if (p.get('window_days') or 0) < win['min_days']:
            errors.append(f"{s}: switched to protecting after {p.get('window_days')} days, under the {win['min_days']}-day window")
        if set(p.get('approved_by') or []) != TEAMS:
            errors.append(f'{s}: the switch to protecting needs both Fleet Operations and the Security Team')
        missing = set(win['required_events']) - set(p.get('observed') or []) if s in sites else set()
        if missing:
            errors.append(f'{s}: switched to protecting before its window saw {sorted(missing)}')
    for e in set(p.get('observed') or []) - set(win['required_events']):
        errors.append(f'{s}: observed {e}, which is no required event')

# (3) Tuning.
tn = reg['tuning']
live = [z for z, v in zones['zones'].items() if not v.get('reserved')]
for z in live:
    if tn['detection_approach'].get(z) not in ('strict', 'adaptive'):
        errors.append(f'{z}: a live zone with no strict or adaptive detection approach')
for z in set(tn['detection_approach']) - set(live):
    errors.append(f'{z}: a detection approach for a zone that is not live')
if tn.get('security_profile') != sensors['settings']['security_profile']:
    errors.append("tuning: the security profile differs from the sensors' own")
if tn['network_alerts'] != zones['monitoring']['guardian_alerts']:
    errors.append("tuning: the network alerts must be the zone model's")
if any(not a.startswith('VI:PROC:') for a in tn['process_alerts']) or not tn['process_alerts']:
    errors.append('tuning: the process alerts must be Guardian process learning alerts')

# (4) The rate profile.
rt = tn['rates']
active = sorted({c['id'][1:] for c in zones['conduits'] if c.get('active', True)})
rule_re = f'match(rule, "^c[{"".join(active)}]-")'
rep = reps.get(rt['report'])
if not rep:
    errors.append(f"rates: the report {rt['report']} does not exist")
else:
    q = flat(rep['search'])
    if rule_re not in q:
        errors.append(f'rates: the profile report must read exactly the active conduits, {rule_re}')
    if f"outputlookup {rt['lookup']}" not in q:
        errors.append(f"rates: the profile report must write {rt['lookup']}")
    if rep.get('earliest') != f"-{rt['profile_days']}d@h" or f"24 * {rt['profile_days']}" not in q:
        errors.append(f"rates: the profile report must keep {rt['profile_days']} days")
    if rt.get('excludes_unexplained') is not True or 'NOT status_label="Closed - Explained"' not in q:
        errors.append('rates: the profile must leave out hours with a finding not closed as explained')
rate = dets.get('Ground segment conversation rate outside its profile')
silent = dets.get('Periodic ground segment conversation went silent')
if rate:
    q = flat(rate['search'])
    for need in (rule_re, f"lookup {rt['lookup']}", f"hours_seen>={rt['min_hours']}",
                 f"{rt['sigma']} * max(sd_sessions, {rt['sd_floor_sessions']})", f"{rt['sigma']} * max(sd_bytes, {rt['sd_floor_bytes']})"):
        if need not in q:
            errors.append(f'rates: the rate detection must apply {need}')
if silent:
    q = flat(silent['search'])
    if f"inputlookup {rt['lookup']} where presence>={rt['always_on_share']} AND hours_seen>={rt['min_hours']}" not in q:
        errors.append(f"rates: the silence detection must read periodic conversations, present in {rt['always_on_share']} of hours")

# (5) Alerting.
al = reg['alerting']
win_z = zones['schedules']['maintenance-window']['weekly']
day, span = next(iter(win_z.items()))
h0, h1 = [int(x.split(':')[0]) for x in span[0].split('-')]
mw = f'strftime(_time, "%a")="{day[:3].title()}" AND tonumber(strftime(_time, "%H"))>={h0} AND tonumber(strftime(_time, "%H"))<{h1}'
pairs = set()
for c in zones['conduits']:
    if not c.get('active', True) or c.get('tunnel'):
        continue
    for r in c['rules']:
        for f in ([r['from']] if isinstance(r['from'], str) else r['from']):
            pairs.add('+'.join(sorted({f, r['to']})))
for key in reg['process_context']:
    if key not in pairs and not any(key in p.split('+') for p in pairs):
        errors.append(f'process context {key}: no active conduit joins it')
for p in sorted(pairs):
    if p not in reg['process_context'] and not any(k in p.split('+') for k in reg['process_context']):
        errors.append(f'process context: the zone pair {p} an active conduit joins has no process named')
for a in al['detections']:
    d = dets.get(a['name'])
    if not d or not os.path.isfile(os.path.join(ROOT, a['file'])):
        errors.append(f"alerting: the detection {a['name']} does not exist in {a['file']}")
        continue
    q = flat(d['search'])
    if d.get('queue') != al['queue']:
        errors.append(f"{a['name']}: goes to {d.get('queue')}, not the {al['queue']}")
    if WRITES.search(q):
        errors.append(f"{a['name']}: writes records, but an alert takes no action")
    for need in ['src_ip', 'dest_ip', mw] + list(reg['process_context'].values()):
        if need not in q:
            errors.append(f"{a['name']}: does not carry {need}")
proc = dets.get('Ground segment process value outside its learned profile')
if proc and not all(f'"{x}"' in proc['search'] for x in tn['process_alerts']):
    errors.append('alerting: the process detection must read every process alert')

# (6) Mutes.
for m in tn.get('mutes') or []:
    if not (m.get('alert') and m.get('src') and m.get('dest') and m.get('reason')):
        errors.append(f'mute {m}: needs one alert type, a source, a destination, and a reason')
    if not re.fullmatch(r'CHG-\d{4}-\d{4}', str(m.get('change_record', ''))):
        errors.append(f'mute {m}: names no change record')
    rev = m.get('review')
    if not isinstance(rev, datetime.date) or rev <= clock:
        errors.append(f'mute {m}: its review date must fall after the clock')
    if str(m.get('alert', '')).startswith('VI:PROC:') and zones['zones'].get(m.get('zone'), {}).get('consequence') == 'aircraft':
        errors.append(f"mute {m}: a process alert is never muted in a zone that commands aircraft")

# (7) Re-profiling records.
rp = reg['reprofiling']
for f in sorted(glob.glob(os.path.join(REC, '*.yaml'))):
    if os.path.basename(f) == 'TEMPLATE.yaml':
        continue
    r = yaml.safe_load(open(f, encoding='utf-8'))
    n = os.path.basename(f)
    if not re.fullmatch(r'CHG-\d{4}-\d{4}', str(r.get('change_record', ''))) or n != f"{r.get('change_record')}.yaml":
        errors.append(f'{n}: a re-profiling is named for, and starts only from, its approved change record')
    if r.get('site') not in sites | {'bench'}:
        errors.append(f"{n}: site {r.get('site')} is unknown")
    for z in r.get('zones') or []:
        if z not in live:
            errors.append(f'{n}: zone {z} is not live')
    if r.get('method') not in rp['methods']:
        errors.append(f"{n}: method {r.get('method')} is not one of {rp['methods']}")
    if r.get('method') == 'zone-learning' and not 0 < (r.get('learning_days') or 0) <= rp['max_days']:
        errors.append(f"{n}: a zone returns to learning for at most {rp['max_days']} days")
    exp = {(e['alert'], e['src'], e['dest']) for e in r.get('expected') or []}
    for l in r.get('learned') or []:
        if (l['alert'], l['src'], l['dest']) not in exp:
            errors.append(f"{n}: learned {l['alert']} {l['src']} {l['dest']}, which the change record did not expect")
        if l.get('closed_as') != 'This is a change':
            errors.append(f"{n}: a learned object is closed as This is a change")
    if r.get('unexplained'):
        errors.append(f'{n}: has unexplained objects, which block the re-profiling')
    if set(r.get('approved_by') or []) != set(rp['approvers']):
        errors.append(f'{n}: needs both teams to approve')

# (8) The CMP.
sec11 = re.search(r'^## 11\. .*?(?=^## |\Z)', cmp_, re.S | re.M)
sec11 = sec11.group(0) if sec11 else ''
for need in ('Passive baseline profiling', 'only from an approved change record', 'NE-3.8.2'):
    if need not in sec11:
        errors.append(f'CMP Section 11 must carry "{need}"')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(prof)} site profiles, {len(tn['detection_approach'])} zone approaches, {len(al['detections'])} alerting detections, "
      f"and {len([f for f in glob.glob(os.path.join(REC, '*.yaml')) if not f.endswith('TEMPLATE.yaml')])} re-profiling records")
