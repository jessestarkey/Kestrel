"""Check the simulated social engineering exercises. GV-2.3.2, under Section 4 of the
training procedures.

The rules:
  (1) Rounds run every six months, on a ConMon value the board knows.
  (2) Every status that takes the baseline is reached by a phishing round or is listed
      as not exercised with a reason, never both, and every listed status exists.
  (3) An inherited round names its outside runner and has its delivery record. The
      service desk, whose bundle the pretext test names, is tested by KESTREL itself.
  (4) Every failure is a result some program records, and the refresher is due within
      30 days. A repeat failure is two rounds in a row.
  (5) The training procedures name the refresher, its due days, the repeat rule, the
      team threshold, and each outside runner, and the refresher's owner is a team the
      register already uses.

Run from the repository root: python infra/identity/check_exercises.py [training.yaml] [procedures.md]
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None, None]
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'training.yaml'), encoding='utf-8'))
proc = ' '.join(open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Security-Awareness-and-Training-Procedures.md'),
                     encoding='utf-8').read().split())
enr = yaml.safe_load(open(os.path.join(HERE, 'enrollment.yaml'), encoding='utf-8'))
bundles = {b['id'] for b in yaml.safe_load(open(os.path.join(HERE, 'entitlements.yaml'), encoding='utf-8'))['bundles']}
ex = reg['exercises']
errors = []

# (1)
if ex.get('cadence') != 'Periodic (Semi-Annual)':
    errors.append('exercises: rounds run on the Periodic (Semi-Annual) cadence')

# (2)
statuses = {s['id'] for s in enr['marking']['statuses']}
phished = {s for p in ex['programs'] if p['kind'] == 'phishing' for s in p.get('statuses', [])}
skipped = {n['status'] for n in ex.get('not_exercised', []) if n.get('reason')}
for s in sorted(phished | skipped):
    if s not in statuses:
        errors.append(f'exercises: {s} is not a status in the marking taxonomy')
for s in sorted(statuses - phished - skipped):
    errors.append(f'exercises: no phishing round reaches {s} staff, and no reason says why')
for s in sorted(phished & skipped):
    errors.append(f'exercises: {s} is both phished and listed as not exercised')

# (3)
for p in ex['programs']:
    if p['kind'] not in ex['results']:
        errors.append(f"{p['id']}: records no results for kind {p['kind']}")
    if p.get('inherited'):
        if not p.get('run_by') or not p.get('delivery') or not os.path.exists(os.path.join(ROOT, p['delivery'])):
            errors.append(f"{p['id']}: an inherited round names its runner and has its delivery record")
    for b in p.get('bundles', []):
        if b not in bundles:
            errors.append(f'{p["id"]}: {b} is not a bundle in entitlements.yaml')
if not any(p['kind'] == 'pretext' and not p.get('inherited') and 'it-operations' in p.get('bundles', []) for p in ex['programs']):
    errors.append('exercises: KESTREL tests the service desk against pretexted requests itself')

# (4)
recorded = {r for v in ex['results'].values() for r in v}
for f in ex['failures']:
    if f not in recorded:
        errors.append(f'exercises: {f} is a failure no program records')
fu = ex['follow_up']
if not 0 < fu['refresher']['due_days'] <= 30:
    errors.append('exercises: the refresher is due within 30 days of the round')
if fu['repeat_rounds'] != 2:
    errors.append('exercises: a repeat failure is two rounds in a row')

# (5)
need = [fu['refresher']['title'], f"{fu['refresher']['due_days']} days", f"{fu['team_failure_percent']} percent",
        'two rounds in a row'] + [p['run_by'] for p in ex['programs'] if p.get('inherited')]
for phrase in need:
    if phrase not in proc:
        errors.append(f'the training procedures do not state {phrase!r}')
owners = {c.get('owner') for c in reg['courses'] + reg['curricula']}
if fu['refresher']['owner'] not in owners:
    errors.append(f"exercises: the refresher's owner {fu['refresher']['owner']} owns no other course")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Exercises: {len(ex['programs'])} programs each half year, reaching {len(phished)} statuses by phishing "
      f"and the service desk by pretext, with a refresher due in {fu['refresher']['due_days']} days")
