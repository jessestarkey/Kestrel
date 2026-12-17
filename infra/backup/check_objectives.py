"""Check that KESTREL's recovery objectives are held to measured restores. RC-3.1.2.

The rules:
  (1) Every measurement names a system in the backup baseline, that system's recovery
      objective, a source of restore test or failover exercise, a date no later than the
      demo clock, and its elapsed time and data lost.
  (2) Every measurement that misses its objective's recovery time or recovery point has
      exactly one gap, and every gap names a measurement that missed.
  (3) Every gap is closed by a disposition the file defines and approved by the program
      manager on a date no earlier than its measurement. An engineering change names its
      change request and a due date. A revised objective names its risk acceptance, and
      the business impact analysis now carries figures the measurement meets.
  (4) The program manager reviewed the measurements within the cadence before the demo
      clock, each review counts the measurements since the one before, and its open gap
      count is the number of gaps with no approval.
  (5) The Contingency Plan's Section 3 links this file and states the two dispositions.

Run from the repository root: python infra/backup/check_objectives.py [register]
"""
import datetime, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'objective-validation.yaml'), encoding='utf-8'))
bia = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'business-impact.yaml'), encoding='utf-8'))
coverage = yaml.safe_load(open(os.path.join(HERE, 'coverage.yaml'), encoding='utf-8'))
acc = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'risk', 'acceptances.yaml'), encoding='utf-8'))
cp = ' '.join(open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read().split())
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
day = lambda v: v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))
errors = []
objectives = bia['objectives']
systems = {s['name']: s for s in coverage['systems']}
pm = reg['owner']
acceptances = {a['id'] for a in acc.get('acceptances') or []}

# (1) and (2) Measurements and gaps.
missed = set()
for m in reg.get('measurements') or []:
    mid = m.get('id', '?')
    s = systems.get(m.get('system'))
    if not s:
        errors.append(f'(1) {mid}: system {m.get("system")} is not in the backup baseline')
        continue
    if m.get('objective') != s.get('recovery_objective') or m.get('objective') not in objectives:
        errors.append(f'(1) {mid}: objective {m.get("objective")} is not {m["system"]}\'s {s.get("recovery_objective")}')
        continue
    if m.get('source') not in ('restore test', 'failover exercise'):
        errors.append(f'(1) {mid}: source must be a restore test or a failover exercise')
    if day(m['date']) > clock:
        errors.append(f'(1) {mid}: dated {m["date"]}, after the demo clock {clock}')
    if not isinstance(m.get('elapsed'), int) or not isinstance(m.get('data_lost'), int):
        errors.append(f'(1) {mid}: needs its elapsed time and data lost in minutes')
        continue
    o = objectives[m['objective']]
    if m['elapsed'] > o['rto'] or m['data_lost'] > o['rpo']:
        missed.add(mid)
gaps = reg.get('gaps') or []
named = [g.get('measurement') for g in gaps]
for mid in missed:
    if named.count(mid) != 1:
        errors.append(f'(2) {mid} missed its objective but has {named.count(mid)} gaps, not one')
for g in gaps:
    if g.get('measurement') not in missed:
        errors.append(f'(2) gap {g.get("id")}: names {g.get("measurement")}, which did not miss its objective')

# (3) Dispositions.
meas = {m.get('id'): m for m in reg.get('measurements') or []}
for g in gaps:
    gid, m = g.get('id', '?'), meas.get(g.get('measurement'))
    if not g.get('approved'):
        continue
    if g.get('disposition') not in reg['dispositions']:
        errors.append(f'(3) {gid}: disposition must be one of {reg["dispositions"]}')
    if g.get('approved_by') != pm:
        errors.append(f'(3) {gid}: only the program manager approves a disposition')
    if m and day(g['approved']) < day(m['date']):
        errors.append(f'(3) {gid}: approved before its measurement')
    if g.get('disposition') == 'engineering change' and (not g.get('change') or not g.get('due')):
        errors.append(f'(3) {gid}: an engineering change names its change request and due date')
    if g.get('disposition') == 'revised objective':
        if g.get('acceptance') not in acceptances:
            errors.append(f'(3) {gid}: a revised objective names its risk acceptance')
        if m and m.get('objective') in objectives:
            o = objectives[m['objective']]
            if m['elapsed'] > o['rto'] or m['data_lost'] > o['rpo']:
                errors.append(f'(3) {gid}: the business impact analysis still carries the objective {m["objective"]} missed')

# (4) Reviews.
reviews = sorted(reg.get('reviews') or [], key=lambda r: day(r['date']))
if not reviews:
    errors.append('(4) no review is recorded')
else:
    last = reviews[-1]
    if day(last['date']) > clock or (clock - day(last['date'])).days > reg['cadence_days']:
        errors.append(f'(4) the last review, {last["date"]}, is not within {reg["cadence_days"]} days before the demo clock {clock}')
    prev = None
    for r in reviews:
        if r.get('by') != pm or not r.get('finding'):
            errors.append(f'(4) the {r["date"]} review must be the program manager\'s and record its finding')
        since = [m for m in reg.get('measurements') or [] if (prev is None or day(m['date']) > prev) and day(m['date']) <= day(r['date'])]
        if r.get('measurements_reviewed') != len(since):
            errors.append(f'(4) the {r["date"]} review counts {r.get("measurements_reviewed")} measurements, but {len(since)} fall in its period')
        prev = day(r['date'])
    open_gaps = sum(1 for g in gaps if not g.get('approved'))
    if last.get('gaps_open') != open_gaps:
        errors.append(f'(4) the last review counts {last.get("gaps_open")} open gaps, but {open_gaps} have no approval')

# (5) The Contingency Plan.
s3 = cp.split('## 3.', 1)[1].split('## 4.', 1)[0]
if 'infra/backup/objective-validation.yaml' not in s3 or 'engineering change' not in s3 or 'revised objective' not in s3:
    errors.append('(5) the Contingency Plan\'s Section 3 must link the validation register and state both dispositions')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(reg.get("measurements") or [])} measurements against {len(objectives)} objectives, {len(gaps)} gaps, '
      f'last reviewed {reviews[-1]["date"]} by the program manager')
