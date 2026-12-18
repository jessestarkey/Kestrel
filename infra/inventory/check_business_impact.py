"""Check KESTREL's provisional business impact analysis and recovery objectives. RK-3.2.1 and RC-3.1.1.

The rules:
  (1) Every process carries a score from 1 to 5 for each consequence at each horizon.
  (2) Every process's recovery objective is the one its scores give, under the threshold.
      Its mission criticality is the worse of its outage rating and its output rating,
      and it states why its output rates as it does.
  (3) The register, the charter's Section 6, and the Contingency Plan's Section 1 list the
      same processes, and the plan gives each the register's recovery objective.
  (4) Each recovery objective's figures agree in the register, the charter, the
      Contingency Plan, and the tagging framework.
  (5) Every CCSD row a process cites exists.
  (6) Every segment a process needs has a mission criticality and a recovery objective.
      Each segment carries the most critical rating and the fastest objective of the
      processes that need it, or administrative and 7d if none does.
  (7) Each objective's recovery time is no later than the horizon at which its processes
      become intolerable, or the process names a manual fallback the Contingency Plan's
      Section 5 lists. Each objective states its basis, and the program manager approved
      them, provisional until the full analysis confirms them. RC-3.1.1.
  (8) Each objective's backups in the Contingency Plan's Section 1 run at least as often as
      its recovery point. RC-3.1.1.
  (9) Every process was worked through with its mission owner. Its record names the
      essential functions it supports, what it cannot run without, and its derivative
      dependencies, each a system in the backup coverage baseline. Identity, the PKI, the
      hubs' rule base, and the security monitoring platform are traced for every process,
      and every system it cannot run without recovers at least as fast as it does. Once
      every process is confirmed, the objectives read confirmed. RK-3.2.2.
 (10) Every process was reviewed within the review cadence before the demo clock. Every
      trigger event names the processes it affects and when each was rerun, after the
      event and not after the clock, and an event that moved an objective or rating
      names every follow-up the register lists. RK-3.2.3.

A date recorded as DATE-PENDING is one the coordinator has yet to set. It is read as the
demo clock's date and noted, so a review can be recorded before its date is fixed.

Run from the repository root: python infra/inventory/check_business_impact.py [register]
"""
import datetime, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'business-impact.yaml'), encoding='utf-8'))
fw = yaml.safe_load(open(os.path.join(HERE, 'tagging.yaml'), encoding='utf-8'))
charter = open(os.path.join(WIKI, 'Risk-Management-Program-Charter.md'), encoding='utf-8').read()
# The test points BIA_CP at an edited copy of the Contingency Plan.
cp = open(os.environ.get('BIA_CP') or os.path.join(WIKI, 'Contingency-Plan.md'), encoding='utf-8').read()
ccsd = open(os.path.join(ROOT, 'docs', '02-ccsd.md'), encoding='utf-8').read()
errors = []
procs = {p['name']: p for p in reg['processes']}
# Ratings most critical first, and objectives fastest first.
RATINGS = fw['tags']['mission-criticality']['allowed']
OBJECTIVES = [str(o) for o in fw['tags']['recovery-objective']['allowed']]
OBJ = '|'.join(OBJECTIVES)
UNIT = {'minute': 1, 'hour': 60, 'day': 1440}


def minutes(text):
    """Every duration in a phrase, in minutes, such as 4-hour or 15 minutes."""
    return [int(n) * UNIT[u] for n, u in re.findall(r'(\d+)[- ](minute|hour|day)s?', text)]


def section(text, heading):
    m = re.search(rf'^## {re.escape(heading)}.*?(?=^## |\Z)', text, re.M | re.S)
    return m.group(0) if m else ''


def worse(a, b):
    return RATINGS[min(RATINGS.index(a), RATINGS.index(b))]


# (1) and (2) The scores, and the objective and rating they give.
first_of = {}
for name, p in procs.items():
    first = 'never'
    for i, h in enumerate(reg['horizons']):
        row = []
        for c in reg['consequences']:
            s = p['scores'].get(c, [])
            if len(s) != len(reg['horizons']) or not all(isinstance(v, int) and 1 <= v <= 5 for v in s):
                errors.append(f'{name}: {c} needs a score from 1 to 5 at each of {len(reg["horizons"])} horizons')
                break
            row.append(s[i])
        else:
            if first == 'never' and max(row) >= reg['threshold']:
                first = h
            continue
        break
    else:
        first_of[name] = first
        obj = reg['recovery_for_horizon'][first]
        if p.get('recovery_objective') != obj:
            errors.append(f"{name}: its scores first become intolerable at {first}, which gives {obj}, not {p.get('recovery_objective')}")
        outage = reg['outage_criticality'][first]
        if outage == 'mission-critical' and p.get('fallback'):
            outage = 'mission-essential'
        output = reg['output_criticality'].get(p.get('output_effect'))
        if output is None:
            errors.append(f"{name}: output effect {p.get('output_effect')!r} is not one the register rates")
        elif not str(p.get('why_output') or '').strip():
            errors.append(f'{name}: states no reason for its output effect')
        else:
            want = worse(outage, output)
            if p.get('mission_criticality') != want:
                errors.append(f"{name}: its outage rates {outage} and its output {output}, which gives {want}, not {p.get('mission_criticality')}")

# (3) The same processes in all three documents.
sec6 = section(charter, '6. Business Impact Analysis')
listed = re.search(r'\*\*Processes\.\*\*.*?\n\n(.*?)\n\n', sec6, re.S)
charter_names = set(re.findall(r'^- (.+)$', listed.group(1), re.M)) if listed else set()
cp_rows = dict(re.findall(rf'^\| ([A-Z][^|]+?) \| [^|]+ \| [^|]+ \| `({OBJ})` \|$', section(cp, '1. Essential Functions'), re.M))
for doc, names in (('the charter', charter_names), ('the Contingency Plan', set(cp_rows))):
    for n in sorted(set(procs) - names):
        errors.append(f'{n}: in the register but not in {doc}')
    for n in sorted(names - set(procs)):
        errors.append(f'{n}: in {doc} but not in the register')
for n, t in cp_rows.items():
    if n in procs and t != procs[n].get('recovery_objective'):
        errors.append(f"{n}: the Contingency Plan gives it {t}, the register {procs[n].get('recovery_objective')}")

# (4) The objectives.
cp_obj = {t: minutes(a) + minutes(b) for t, a, b in
          re.findall(rf'^\| `({OBJ})` \| (\d+ \w+) \| (\d+ \w+) \|$', section(cp, '3. Recovery Objectives'), re.M)}
ch_obj = {t: minutes(o) * (2 if 'both' in o else 1) for t, o in re.findall(rf'^\| `({OBJ})` \| [^|]+ \| ([^|]+) \|$', sec6, re.M)}
for t in OBJECTIVES:
    if t not in reg['objectives']:
        errors.append(f'{t}: the register gives it no figures')
for t, o in reg['objectives'].items():
    want = [o['rto'], o['rpo']]
    for doc, got in (('the charter', ch_obj.get(t)), ('the Contingency Plan', cp_obj.get(t)),
                     ('the tagging framework', minutes(fw['recovery_objectives'].get(t, {}).get('objectives', '')))):
        if got != want:
            errors.append(f'{t}: {doc} gives {got} minutes, the register {want}')

# (7) Each objective follows from the analysis. RC-3.1.1.
HORIZON = {'1h': 60, '4h': 240, '24h': 1440, '7d': 10080}
fallbacks = set(re.findall(r'^\| ([A-Z][^|]+?) \| [^|]+ \| [^|]+ \| [^|]+ \|$', section(cp, '5. Restoration Testing'), re.M)) - {'Process'}
for name, p in procs.items():
    first = first_of.get(name)
    rto = reg['objectives'].get(p.get('recovery_objective'), {}).get('rto')
    if first in HORIZON and rto and rto > HORIZON[first]:
        if not p.get('fallback'):
            errors.append(f"{name}: is intolerable at {first}, sooner than its {rto}-minute recovery time, and names no manual fallback")
        elif p['fallback'] not in fallbacks:
            errors.append(f"{name}: names fallback {p['fallback']!r}, which the Contingency Plan's Section 5 does not list")
for t in reg['objectives']:
    basis = (reg.get('objective_basis') or {}).get(t) or {}
    for k in ('rto', 'rpo'):
        if not str(basis.get(k) or '').strip():
            errors.append(f'{t}: its {k} has no basis in the analysis')
ap = reg.get('objective_approval') or {}
if 'program manager' not in str(ap.get('by', '')) or not ap.get('date'):
    errors.append('objectives: the program manager must approve them, with a date')
elif ap.get('status') not in ('provisional', 'confirmed') or (ap['status'] == 'provisional' and ap.get('confirmed_by') != 'RK-3.2.2'):
    errors.append('objectives: provisional objectives must name the full analysis (RK-3.2.2) that confirms them')

# (8) Each objective's backups run at least as often as its recovery point. RC-3.1.1.
EVERY = {'continuous': 0, 'every 15 minutes': 15, 'hourly': 60, 'daily': 1440, 'weekly': 10080}
for t, how in re.findall(rf'^\| `({OBJ})` \| [^|]+ \| ([^|]+) \|$', section(cp, '1. Essential Functions'), re.M):
    got = next((m for word, m in EVERY.items() if how.strip().lower().startswith(word)), None)
    rpo = reg['objectives'].get(t, {}).get('rpo')
    if got is None:
        errors.append(f'{t}: the Contingency Plan backs it up "{how.strip()}", which names no frequency')
    elif rpo is not None and got > rpo:
        errors.append(f'{t}: backed up "{how.strip()}", which cannot meet its {rpo}-minute recovery point')

# (5) The CCSD rows.
rows = {int(r) for r in re.findall(r'^\| (\d+) \| ', section(ccsd, '2. Information Type Inventory'), re.M)}
for name, p in procs.items():
    for r in p['ccsd_rows']:
        if r not in rows:
            errors.append(f'{name}: CCSD row {r} does not exist')

# (6) Each segment's rating and objective.
rating, obj = {}, {}
for name, p in procs.items():
    if p.get('mission_criticality') not in RATINGS or p.get('recovery_objective') not in OBJECTIVES:
        continue
    for s in p['segments'] + reg['shared_segments']:
        rating[s] = min(rating.get(s, len(RATINGS) - 1), RATINGS.index(p['mission_criticality']))
        obj[s] = min(obj.get(s, len(OBJECTIVES) - 1), OBJECTIVES.index(p['recovery_objective']))
for attr, tagged, need, scale in (('mission criticality', fw['segment_criticality'], rating, RATINGS),
                                  ('recovery objective', fw['segment_recovery'], obj, OBJECTIVES)):
    for s, t in tagged.items():
        want = scale[need.get(s, len(scale) - 1)]
        if str(t) != want:
            errors.append(f'{s}: tagged {t}, but the processes that need it give a {attr} of {want}')
    for s in sorted(set(need) - set(tagged)):
        errors.append(f'{s}: a process needs it, but it has no {attr}')

# (9) The full analysis. RK-3.2.2.
coverage = {c['name']: c for c in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'backup', 'coverage.yaml'), encoding='utf-8'))['systems']}
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
FOUNDATIONS = ['Identity provider and directory', 'PKI and HSMs', 'Firewall rule base', 'Security monitoring platform']
pending = []


def day(v, what):
    if str(v) == 'DATE-PENDING':
        pending.append(what)
        return clock
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


confirmed = 0
for name, p in procs.items():
    ex = p.get('execution') or {}
    if not ex:
        errors.append(f'{name}: has no execution record from the full analysis')
        continue
    if not str(ex.get('mission_owner') or '').strip() or not ex.get('interviewed') or not ex.get('essential_functions'):
        errors.append(f'{name}: its execution record names no mission owner, interview date, or essential function')
    deps, traced = ex.get('depends_on') or [], ex.get('traced_to') or []
    for d in deps + traced:
        if d not in coverage:
            errors.append(f'{name}: depends on {d!r}, which is not a system in the backup coverage baseline')
    for f in FOUNDATIONS:
        if f not in deps + traced:
            errors.append(f'{name}: does not trace its dependency on {f}')
    for d in deps:
        c = coverage.get(d)
        if c and p.get('recovery_objective') in OBJECTIVES and OBJECTIVES.index(str(c['recovery_objective'])) > OBJECTIVES.index(p['recovery_objective']):
            errors.append(f"{name}: cannot run without {d}, which recovers at {c['recovery_objective']}, slower than its {p['recovery_objective']}")
    if ex.get('result') == 'confirmed':
        confirmed += 1
        day(ex.get('interviewed'), f'{name} interview')
    elif ex.get('result') != 'pending':
        errors.append(f'{name}: its result must be confirmed or pending')
if ap.get('status') == 'confirmed' and (confirmed != len(procs) or not ap.get('confirmed')):
    errors.append(f'objectives: read confirmed, but only {confirmed} of {len(procs)} processes are confirmed')

# (10) Review and rerun. RK-3.2.3.
rv = reg.get('review') or {}
for name, p in procs.items():
    last = (p.get('execution') or {}).get('last_reviewed')
    if not last:
        errors.append(f'{name}: has no review date')
        continue
    d = day(last, f'{name} review')
    if d > clock or (clock - d).days > rv.get('cadence_days', 0):
        errors.append(f'{name}: last reviewed {last}, not within {rv.get("cadence_days")} days before the demo clock {clock}')
if not rv.get('triggers') or not rv.get('follow_ups'):
    errors.append('review: names no triggers or no follow-ups')
for ev in rv.get('events') or []:
    when = day(ev.get('date'), 'a trigger event')
    if not ev.get('change') or not ev.get('processes'):
        errors.append(f'review event {ev.get("date")}: names no change or no affected process')
    for n in ev.get('processes') or []:
        if n not in procs:
            errors.append(f'review event {ev.get("date")}: affects {n!r}, which is not a process')
        rerun = (ev.get('reruns') or {}).get(n)
        if not rerun or not (when <= day(rerun, 'a rerun') <= clock):
            errors.append(f'review event {ev.get("date")}: {n} has no rerun on or after the event and not after the clock')
    if ev.get('moved') and sorted(ev.get('follow_ups_done') or []) != sorted(rv.get('follow_ups') or []):
        errors.append(f'review event {ev.get("date")}: moved an objective or rating but did not complete every follow-up')
if pending:
    print(f'Note: {len(pending)} dates are DATE-PENDING and read as the demo clock until the coordinator sets them.')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
rated = [p['mission_criticality'] for p in procs.values()]
counts = ', '.join(f'{rated.count(v)} {v}' for v in RATINGS if rated.count(v))
print(f"{len(procs)} mission processes rated from their scores and outputs ({counts}), matching the charter and "
      f"the Contingency Plan, {len(fw['segment_criticality'])} segments rated and given objectives from them, and each "
      f"objective following from the analysis and met by its backup frequency")
