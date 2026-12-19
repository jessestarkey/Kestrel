"""Check the enterprise remediation ranking against the records it builds on. RK-3.1.1 to RK-3.1.3.

The rules:
  (1) The model scores every VPMP tier in infra/vpmp/tiers.yaml and no other, and a
      faster tier never scores below a slower one.
  (2) It weights every mission criticality rating the business impact analysis can
      give, and no other, with a more critical rating never weighted below a less
      critical one.
  (3) The tolerance weights cover carried, treated, and never, rising in that order, and
      the effort factors are at least 1 and rise with effort.
  (4) The classes run directive, exploited-critical, scored, and the VPMP's Section 2
      still hands the order of work to this ranking.
  (5) Every deviation names the item, its rank, the direction and scope, a reason, and
      the approver its scope requires. A steering committee approval names a real item
      in the committee's log, and a POA&M rebaseline names a real item. None is dated
      after the demo clock.
  (6) Recalibration happens by its first due date and then within its cadence, each
      record says what it read and found, and any change raises the model version and
      re-ranks the backlog. Deviations reaching the early trigger in one direction since
      the last recalibration need a recalibration within 30 days.

Run from the repository root: python tools/risk/check_ranking.py [ranking.yaml]
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'ranking.yaml')
y = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
r = yaml.safe_load(open(PATH, encoding='utf-8'))
m = r['model']
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
SEVERITY = ['mission-critical', 'mission-essential', 'mission-support', 'administrative']
errors = []


def day(v):
    try:
        return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))
    except ValueError:
        return None


def falling(values):
    return all(a >= b for a, b in zip(values, values[1:]))


# (1) VPMP tiers.
tiers = list(y('infra', 'vpmp', 'tiers.yaml')['tiers'])
scores = m.get('vpmp_tier_score') or {}
if set(scores) != set(tiers):
    errors.append(f'model: scores tiers {sorted(scores)}, but the VPMP has {tiers}')
elif not falling([scores[t] for t in tiers]):
    errors.append('model: a faster VPMP tier scores below a slower one')
elif any(not 1 <= v <= 25 for v in scores.values()):
    errors.append("model: a VPMP tier's score falls outside Section 1's 1 to 25 scale")

# (2) Mission criticality.
bia = y('infra', 'inventory', 'business-impact.yaml')
ratings = set(bia['outage_criticality'].values()) | set(bia['output_criticality'].values())
crit = m.get('criticality_weight') or {}
if set(crit) != ratings:
    errors.append(f'model: weights criticality {sorted(crit)}, but the business impact analysis rates {sorted(ratings)}')
elif not falling([crit[s] for s in SEVERITY if s in crit]):
    errors.append('model: a more critical rating is weighted below a less critical one')

# (3) Tolerance and effort.
tol = m.get('tolerance_weight') or {}
if list(tol) != ['carried', 'treated', 'never'] or not falling(list(tol.values())[::-1]):
    errors.append('model: tolerance weights must cover carried, treated, and never, rising in that order')
eff = list((m.get('effort_factor') or {}).values())
if not eff or min(eff) < 1 or not falling(eff[::-1]):
    errors.append('model: effort factors must be at least 1 and rise with effort')
if not set(m.get('tie_break') or []) <= {'deadline', 'opened', 'id'} or not m.get('tie_break'):
    errors.append('model: the tie-break must use deadline, opened, and id')

# (4) Classes, and the VPMP handing over the order of work.
if [c.get('id') for c in m.get('classes') or []] != ['directive', 'exploited-critical', 'scored']:
    errors.append('model: the classes must run directive, exploited-critical, scored')
vpmp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Vulnerability-and-Patch-Management-Plan.md'), encoding='utf-8').read()
if "risk charter's enterprise remediation ranking orders work across every team" not in vpmp:
    errors.append("VPMP Section 2 no longer hands the order of work to the risk charter's ranking")

# (5) Deviations.
f = r.get('forum') or {}
appr = f.get('approvers') or {}
gov = {i['id'] for i in y('tools', 'governance', 'steering.yaml')['items']}
poam = {i['id']: i for i in y('tools', 'poam', 'poam.yaml')['items']}
if not f.get('cadence') or not f.get('capacity') or appr.get('within-team') != 'ISSM':
    errors.append('forum: name the cadence and the capacity rule, and let the ISSM approve a deviation within one team')
for dv in r.get('deviations') or []:
    did = dv.get('id', '?')
    for k in ('date', 'item', 'ranked', 'worked_instead_of', 'direction', 'scope', 'reason', 'approved_by'):
        if dv.get(k) in (None, ''):
            errors.append(f'{did}: missing its {k}')
    if dv.get('direction') not in ('up', 'down'):
        errors.append(f'{did}: direction must be up or down')
    if dv.get('scope') not in appr:
        errors.append(f"{did}: scope {dv.get('scope')!r} is not one the forum names")
    elif dv.get('approved_by') != appr[dv['scope']]:
        errors.append(f"{did}: a {dv['scope']} deviation is approved by the {appr[dv['scope']]}, not {dv.get('approved_by')}")
    if dv.get('approved_by') == 'steering committee' and dv.get('ref') not in gov:
        errors.append(f'{did}: names no item in the steering committee log')
    if dv.get('poam_rebaseline') and dv['poam_rebaseline'] not in poam:
        errors.append(f"{did}: rebaselines {dv['poam_rebaseline']}, which the POA&M lacks")
    if not day(dv.get('date')) or day(dv.get('date')) > clock:
        errors.append(f'{did}: needs a date on or before the demo clock')

# (6) Recalibration.
cal = r.get('recalibration') or {}
recs = r.get('recalibrations') or []
first = day(cal.get('first_due'))
months = cal.get('cadence_months')
if not first or not isinstance(months, int):
    errors.append('recalibration: needs a first due date and a cadence in months')
else:
    last = None
    version = 1
    for rc in recs:
        d = day(rc.get('date'))
        if not d or d > clock or (last and d < last):
            errors.append(f"recalibration {rc.get('date')}: dated out of order or after the demo clock")
        for k in ('by', 'deviations_read', 'exploited_read', 'finding'):
            if rc.get(k) is None:
                errors.append(f"recalibration {rc.get('date')}: missing its {k}")
        if rc.get('changes'):
            if rc.get('version') != version + 1 or rc.get('reranked') is not True:
                errors.append(f"recalibration {rc.get('date')}: a change raises the model version by one and re-ranks the backlog")
            version = rc.get('version', version)
        last = d or last
    if m.get('version') != version:
        errors.append(f"model: version {m.get('version')}, but the recalibrations leave it at {version}")
    due = first if not last else last + dt.timedelta(days=31 * months)
    if clock > due:
        errors.append(f'recalibration: due by {due} and not recorded')
    since = [dv for dv in r.get('deviations') or [] if not last or (day(dv.get('date')) or clock) > last]
    for way in ('up', 'down'):
        hits = sorted(day(dv['date']) for dv in since if dv.get('direction') == way and day(dv.get('date')))
        trig = cal.get('early_trigger') or 3
        if len(hits) >= trig and clock > hits[trig - 1] + dt.timedelta(days=30):
            errors.append(f'recalibration: {len(hits)} deviations {way} since the last one, with no recalibration within 30 days')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"ranking model version {m['version']} matches the VPMP tiers and the business impact ratings, "
      f"{len(r.get('deviations') or [])} deviations and {len(recs)} recalibrations recorded")
