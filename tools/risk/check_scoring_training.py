"""Check the risk scoring training and its worked examples. RK-1.1.2.

The rules:
  (1) Every example scores within the charter's scales, and its rating is the band the
      charter's Section 1 gives for likelihood times impact. An example taken from the
      risk acceptance register carries the register's own scores and rating.
  (2) At least one example records a first score that differs from its final one, with
      its source, so the training can dwell on a wrong score.
  (3) The charter's Section 1 table shows every example with its score and band.
  (4) The PMO ISSE taught the last session within the cadence before the demo clock, and
      the ISSM, every ISSO, and every team lead attended it. Each recorded miss names an
      attendee, an example, and a score that differs from the example's.
  (5) Every risk the acceptance register scored on or after applies_from was scored by
      someone who attended a session within the cadence before that date.

Run from the repository root: python tools/risk/check_scoring_training.py [scoring-training.yaml]
"""
import datetime, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'scoring-training.yaml'), encoding='utf-8'))
acc = {a['id']: a for a in yaml.safe_load(open(os.path.join(HERE, 'acceptances.yaml'), encoding='utf-8'))['acceptances']}
charter = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Risk-Management-Program-Charter.md'), encoding='utf-8').read()
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
day = lambda v: v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))
errors = []
s1 = charter.split('## 1.', 1)[1].split('\n## ', 1)[0]
ISSM = 'Marcus Oyelaran'

# The charter's bands, read from its Rating table.
bands = []
for line in s1.split('**Rating.**', 1)[1].split('\n\n', 2)[1].splitlines()[2:]:
    cells = [c.strip() for c in line.strip('|').split('|')]
    lo, hi = (int(x) for x in cells[0].split(' to '))
    bands.append((lo, hi, cells[1]))


def band(p):
    return next((r for lo, hi, r in bands if lo <= p <= hi), None)


# (1) to (3) Examples.
examples = {e['ref']: e for e in reg['examples']}
for ref, e in examples.items():
    l, i = e.get('likelihood'), e.get('impact')
    if l not in range(1, 6) or i not in range(1, 6):
        errors.append(f'(1) {ref}: likelihood and impact are each scored 1 to 5')
        continue
    r = band(l * i)
    if ref in acc:
        a = acc[ref]
        if (a['likelihood'], a['impact'], a['rating']) != (l, i, r):
            errors.append(f'(1) {ref}: the example scores {l} x {i} {r}, but the register holds {a["likelihood"]} x {a["impact"]} {a["rating"]}')
    elif ref.startswith('ACC-'):
        errors.append(f'(1) {ref}: not in the risk acceptance register')
    first = e.get('first')
    shown = f'{l} × {i} = {l * i}, {r}'
    if first:
        fl, fi = first['likelihood'], first['impact']
        shown = f'{fl} × {fi} = {fl * fi}, {band(fl * fi)} at first, then {shown}'
    row = next((x for x in s1.splitlines() if x.startswith(f'| {ref}: ')), '')
    if f'| {shown} |' not in row:
        errors.append(f'(3) {ref}: the charter\'s Section 1 does not show it as {shown}')
wrong = [e for e in reg['examples'] if e.get('first') and (e['first']['likelihood'], e['first']['impact']) != (e['likelihood'], e['impact'])]
if not wrong or not all(e.get('source') or e['ref'] in acc for e in wrong):
    errors.append('(2) no example records a wrong first score with its source')

# (4) Sessions.
sessions = sorted(reg.get('sessions') or [], key=lambda s: day(s['date']))
months = reg['cadence_months']
fresh = lambda d, at: d <= at and (at - d).days <= months * 31
if not sessions:
    errors.append('(4) no training session is recorded')
else:
    last = sessions[-1]
    if not fresh(day(last['date']), clock):
        errors.append(f'(4) the last session, {last["date"]}, is not within {months} months before the demo clock {clock}')
    for s in sessions:
        if s.get('instructor') != reg['owner']:
            errors.append(f'(4) the {s["date"]} session must be taught by {reg["owner"]}')
        for m in s.get('misses') or []:
            e = examples.get(m.get('example'))
            if m.get('attendee') not in s['attendees'] or not e or list(m.get('gave') or []) == [e['likelihood'], e['impact']]:
                errors.append(f'(4) the {s["date"]} session records a miss by {m.get("attendee")} on {m.get("example")} that is not a miss by an attendee')
    need = [ISSM] + reg['issos'] + reg['team_leads']
    absent = [p for p in need if p not in last['attendees']]
    if absent:
        errors.append(f'(4) the last session missed {", ".join(absent)}')

# (5) Scorers trained before they scored.
since = day(reg['applies_from'])
for a in acc.values():
    # A request not yet decided has no decision date to hold the scorer's training to.
    if not a.get('decided') or day(a['decided']) < since:
        continue
    ok = any(a['scored_by'] in s['attendees'] and fresh(day(s['date']), day(a['decided'])) for s in sessions)
    if not ok:
        errors.append(f'(5) {a["id"]}: scored by {a["scored_by"]}, who had no scoring training in the {months} months before {a["decided"]}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(examples)} worked examples matching the register and the bands, {len(sessions)} session(s), the last on {sessions[-1]["date"]} '
      f'with {len(sessions[-1]["attendees"])} attendees and {len(sessions[-1].get("misses") or [])} misses worked through')
