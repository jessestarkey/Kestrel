"""Check KESTREL's reauthorization trigger criteria. GV-5.10.2.

The rules:
  (1) Every criterion has a unique ID, a known kind and response, the text engineers
      read, how it is detected, and its source.
  (2) The criteria use all three responses, so each says whether it needs
      reauthorization, notification only, or nothing.
  (3) The criteria marked for the intake are the Security Impact Analysis
      intake's triggers, with the same text, and none of them needs nothing.
  (4) Each dated criterion matches the record its date comes from: tailoring action 3's
      date in the CCSD, a year after tailoring action 6's approval, and the end of the
      interim authorization to test. A date the demo clock has passed records what
      happened.
  (5) The agreement names the AO, the ISSM, and its basis. It was last agreed on or after
      the authorization it serves, and its next review falls within a year of that
      agreement and has not passed.

Run from the repository root: python tools/authorization/check_triggers.py [path-to-criteria]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'triggers.yaml'), encoding='utf-8'))
iatt = yaml.safe_load(open(os.path.join(HERE, 'iatt.yaml'), encoding='utf-8'))
sia = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'pipeline', 'scripts', 'sia_classification.yaml'), encoding='utf-8'))
ccsd = open(os.path.join(ROOT, 'docs', '02-ccsd.md'), encoding='utf-8').read()
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = []


def day(v):
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def action(n):
    """Tailoring action n's row in the CCSD's Section 7."""
    sec = re.search(r'^## 7\. .*?(?=^## |\Z)', ccsd, re.M | re.S)
    m = re.search(rf'^\| {n} \| .*$', sec.group(0) if sec else '', re.M)
    return m.group(0) if m else ''


# (1) and (2) Each criterion.
seen = set()
for c in reg['criteria']:
    cid = c.get('id')
    if cid in seen:
        errors.append(f'{cid}: IDs must be unique')
    seen.add(cid)
    for k in ('text', 'detected_by', 'source'):
        if not c.get(k):
            errors.append(f'{cid}: missing {k}')
    if c.get('kind') not in reg['kinds']:
        errors.append(f"{cid}: kind is one of {reg['kinds']}")
    if c.get('response') not in reg['responses']:
        errors.append(f"{cid}: response is one of {reg['responses']}")
    if not isinstance(c.get('intake'), bool):
        errors.append(f'{cid}: intake is true or false')
for r in reg['responses']:
    if not any(c.get('response') == r for c in reg['criteria']):
        errors.append(f'no criterion has the response {r}')

# (3) The intake's list.
mine = {c['id']: c for c in reg['criteria'] if c.get('intake')}
theirs = {t['id']: t for t in sia['triggers']}
for t in sorted(set(theirs) - set(mine)):
    errors.append(f'{t}: the intake flags it, but the criteria do not mark it for the intake')
for t in sorted(set(mine) - set(theirs)):
    errors.append(f'{t}: marked for the intake, but the intake does not list it')
for t in sorted(set(mine) & set(theirs)):
    if mine[t]['text'] != theirs[t]['text']:
        errors.append(f'{t}: the intake reads "{theirs[t]["text"]}", not "{mine[t]["text"]}"')
    if mine[t].get('response') == 'None':
        errors.append(f'{t}: a trigger the intake flags must need the AO')

# (4) Dates.
dated = {c['id']: c for c in reg['criteria'] if c.get('due')}
want = {}
m = re.findall(r'no later than (\d{4}-\d{2}-\d{2})', action(3))
if m:
    want['tailoring-action-3'] = day(m[-1])
m = re.search(r'Approved on (\d{4}-\d{2}-\d{2})', action(6))
if m:
    a = day(m.group(1))
    want['tailoring-action-6'] = a.replace(year=a.year + 1)
# The authorization in force sets the end date: ATO-2030 once it exists, else the interim
# authorization to test.
ato_path = os.path.join(HERE, 'ato.yaml')
ato = yaml.safe_load(open(ato_path, encoding='utf-8')) if os.path.exists(ato_path) else None
want['authorization-end'] = day((ato or iatt)['decision']['ends'])
if len(want) < 3:
    errors.append('the CCSD no longer gives the dates for tailoring actions 3 and 6')
for cid, d in want.items():
    c = dated.get(cid)
    if not c:
        errors.append(f'{cid}: missing, or carries no due date')
    elif day(c['due']) != d:
        errors.append(f"{cid}: due {c['due']}, but its source gives {d}")
for cid, c in dated.items():
    if cid == 'tailoring-action-3' and str(c['due']) not in c['text']:
        errors.append(f'{cid}: the text must state the date engineers work to')
    if day(c['due']) < clock and not c.get('reached'):
        errors.append(f"{cid}: its date {c['due']} has passed with no record of what happened")

# (5) The agreement.
ag = reg['agreed']
for k in ('by', 'with', 'date', 'basis'):
    if not ag.get(k):
        errors.append(f'agreement: missing {k}')
granted, agreed_on = day(iatt['decision']['granted']), day(ag['date'])
nxt = day(ag['next_review'])
if agreed_on < granted:
    errors.append('agreement: it must be agreed on or after the authorization it serves')
if not (agreed_on < nxt <= agreed_on.replace(year=agreed_on.year + 1)):
    errors.append('agreement: the next review must fall within a year of the last agreement')
if nxt < clock:
    errors.append('agreement: the annual review is past due')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
count = {r: sum(c['response'] == r for c in reg['criteria']) for r in reg['responses']}
print(f"Reauthorization triggers: {len(reg['criteria'])} criteria, {count['Reauthorization']} needing reauthorization, "
      f"{count['Notification']} notification, and {count['None']} nothing more, {len(mine)} flagged by the intake, "
      f"dates matching the CCSD and the authorization, next review {ag['next_review']}")
