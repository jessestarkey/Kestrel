"""Check the threat modeling champion program. AP-1.4.8, under ASP Section 2.

The rules:
  (1) Every team that owns an intake record has exactly one champion, except the
      Security Team, which is security engineering. No one champions two teams, and no
      champion is the PMO ISSE or a Security Team official.
  (2) A designated champion finished the workshop within its refresher period and
      co-facilitated a model that cleared its design gate. A champion in training has
      neither yet, or names the workshop date as DATE-PENDING.
  (3) Every escalation trigger names an intake question and only options it offers, and
      the triggers cover a new trust boundary, a new external interface, the most
      sensitive data, and an agent that acts.
  (4) The workshop is recorded through the training records' request type.
  (5) ASP Section 2 names this file.

It prints which intake records go to security engineering and which a champion may
first-pass. Run from the repository root: python tools/threat-models/check_champions.py [--root DIR]
"""
import datetime, glob, json, os, sys

import yaml

ARGS = sys.argv[1:]
ROOT = ARGS[ARGS.index('--root') + 1] if '--root' in ARGS else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'infra', 'jira'))
import intake as I  # noqa: E402

read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()  # noqa: E731
ch = yaml.safe_load(read('threat-models', 'champions.yaml'))
reg = yaml.safe_load(read('threat-models', 'register.yaml'))
form = I.load(os.path.join(ROOT, 'infra', 'jira', 'intake.yaml'))
training = yaml.safe_load(read('infra', 'identity', 'training.yaml'))
appts = yaml.safe_load(read('tools', 'appointments', 'register.yaml'))
asp = read('tools', 'github', 'wiki', 'Application-Security-Plan.md')
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
records = {os.path.basename(p): yaml.safe_load(open(p, encoding='utf-8')) for p in glob.glob(os.path.join(ROOT, 'infra', 'jira', 'records', '*.yaml'))}
errors = []
REASONS = {'a new trust boundary', 'a new external interface', 'the most sensitive data', 'an agent that acts'}


def day(v):
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


# (1) One champion per building team.
teams = {r['fields']['owning_team'] for r in records.values()} - {'Security Team'}
champs = ch.get('champions') or []
officials = {l['holder'] for l in appts.get('letters', [])} | set(appts.get('officials', {}).values()) | {'Jordan Ellery'}
by_team = {}
for c in champs:
    by_team.setdefault(c.get('team'), []).append(c)
for t in sorted(teams):
    if len(by_team.get(t, [])) != 1:
        errors.append(f'{t}: owns an intake record and needs exactly one champion, not {len(by_team.get(t, []))}')
for t in sorted(set(by_team) - teams):
    errors.append(f'{t}: has a champion but owns no intake record')
names = [c.get('champion') for c in champs]
for c in champs:
    if not c.get('champion') or names.count(c['champion']) != 1:
        errors.append(f"{c.get('team')}: needs a named champion who champions no other team")
    if c.get('champion') in officials:
        errors.append(f"{c.get('team')}: {c['champion']} is a security official, not a team engineer")

# (2) Training and designation.
tr = ch['program']['training']
cleared = {e['id'] for e in reg.get('models') or [] if (e.get('gate') or {}).get('decision') == 'cleared'}
for c in champs:
    where = f"{c.get('team')} champion"
    w = c.get('workshop')
    if c.get('status') == 'designated':
        if w in (None, 'DATE-PENDING') or day(w) > clock or (clock - day(w)).days > 31 * tr['refresher_months']:
            errors.append(f'{where}: is designated without a workshop in the last {tr["refresher_months"]} months')
        if c.get('co_facilitated') not in cleared:
            errors.append(f'{where}: is designated without co-facilitating a model that cleared its gate')
    elif c.get('status') == 'in-training':
        if w not in (None, 'DATE-PENDING') and day(w) > clock:
            errors.append(f'{where}: records a workshop after the clock')
    else:
        errors.append(f'{where}: status must be designated or in-training')

# (3) The escalation triggers.
questions = {q['item']: set(map(str, q['options'])) for q in form['questions']}
reasons = set()
for e in ch.get('escalation') or []:
    reasons.add(e.get('reason'))
    for w in e.get('when') or []:
        if w.get('item') not in questions:
            errors.append(f"escalation {e.get('reason')}: {w.get('item')} is not an intake question")
        elif not w.get('any_of') or set(map(str, w['any_of'])) - questions[w['item']]:
            errors.append(f"escalation {e.get('reason')}: {w.get('item')} offers no option {sorted(set(map(str, w.get('any_of') or [])) - questions[w['item']])}")
if reasons != REASONS:
    errors.append(f'escalation: the triggers must be exactly {sorted(REASONS)}')

# (4) and (5) The training record and the ASP.
if tr.get('recorded_through') != training['records']['request_type']:
    errors.append(f"training: the workshop must be recorded through {training['records']['request_type']}")
if tr.get('co_facilitated_models', 0) < 1 or not tr.get('content'):
    errors.append('training: the workshop needs its content and at least one co-facilitated model')
if 'threat-models/champions.yaml' not in asp.split('## 2.')[1].split('\n## 3.')[0]:
    errors.append('ASP Section 2 must name threat-models/champions.yaml')


def path(rec):
    hits = [e['reason'] for e in ch.get('escalation') or []
            if any(set(I.answers(rec, w['item'], form['unconfirmed_marker'])) & set(map(str, w['any_of'])) for w in e['when'])]
    return hits


if errors:
    sys.exit('\n'.join(errors))
esc = {r['record']: path(r) for r in records.values() if r['fields']['owning_team'] != 'Security Team'}
up = sorted(k for k, v in esc.items() if v)
first = sorted(k for k, v in esc.items() if not v)
print(f"{len(champs)} champions, {sum(c['status'] == 'designated' for c in champs)} designated. Of {len(esc)} intake records "
      f"their teams own, {len(up)} go to security engineering and {len(first)} may take a champion's first pass: {', '.join(first) or 'none'}")
