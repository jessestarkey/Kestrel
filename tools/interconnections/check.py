"""Check the interconnection agreement register. GV-5.6.1 to GV-5.6.3.

The rules:
  (1) Every flow the system description marks as crossing the authorization boundary
      is covered by an agreement or a recorded exclusion, and every flow the register
      names exists.
  (2) Every agreement documents its instrument, information, impact, interfaces, both
      sides' controls, responsibilities, onward exchanges, and compromise notification.
  (3) Every rule an agreement names exists in the firewall rule base and carries at
      least one of its flows, and every flow an agreement names has a rule.
  (4) A signed agreement has signatories from both sides, a signing date on or before
      the demo clock, and a review due within a year of its signing or its last renewal, and
      not yet passed. A renewal falls after the signing and on or before the clock.
  (5) A drafted agreement has an owner, a date it is needed by, and a gate that keeps
      its exchange shut until it is signed.
  (6) No expired or terminated agreement is the only cover for a rule that still allows
      traffic, so an exchange stops when its agreement does.

Run from the repository root: python tools/interconnections/check.py [path-to-register]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'agreements.yaml'), encoding='utf-8'))
rb = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'rulebase.yaml'), encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
table = open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read()
flows, boundary = set(), set()
for m in re.finditer(r'^\| (F\d+) \|[^|]*\|[^|]*\|[^|]*\| ([^|]*) \|', table, re.M):
    flows.add(m.group(1))
    if re.search(r'authorization boundary|internet|external', m.group(2), re.I):
        boundary.add(m.group(1))
rules = {r['name']: r for r in rb['rules']}
errors = []
FIELDS = ['party', 'instrument', 'number', 'flows', 'rules', 'information', 'impact', 'interfaces',
          'kestrel_controls', 'party_controls', 'responsibilities', 'onward', 'notification', 'signatories', 'status']


def day(v):
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


agreements = reg['agreements']
covered = {f for a in agreements.values() for f in a.get('flows', [])} | {f for x in reg['exclusions'] for f in x['flows']}

# (1) Coverage.
for f in sorted(boundary - covered, key=lambda x: int(x[1:])):
    errors.append(f'{f}: crosses the authorization boundary with no agreement or recorded exclusion')
for f in sorted(covered - flows):
    errors.append(f'{f}: is not in the system description')
for x in reg['exclusions']:
    if not x.get('reason'):
        errors.append(f"{x['party']}: an exclusion needs a reason")

for aid, a in agreements.items():
    # (2) Contents.
    for k in FIELDS:
        if not a.get(k):
            errors.append(f'{aid}: missing {k}')
    # (3) Rules.
    for rn in a.get('rules', []):
        if rn not in rules:
            errors.append(f'{aid}: names rule {rn}, which is not in the rule base')
        elif not set(rules[rn].get('flows', [])) & set(a.get('flows', [])):
            errors.append(f'{aid}: rule {rn} carries none of its flows')
    for f in a.get('flows', []):
        if not any(f in rules[rn].get('flows', []) for rn in a.get('rules', []) if rn in rules):
            errors.append(f'{aid}: {f} has no rule among those it names')
    # (4) and (5) Status.
    status = a.get('status')
    if status == 'signed':
        if len(a.get('signatories', [])) < 2:
            errors.append(f'{aid}: needs signatories from both sides')
        if not a.get('signed') or day(a['signed']) > clock:
            errors.append(f'{aid}: a signed agreement needs a signing date on or before the clock')
        elif a.get('renewed') and not day(a['signed']) <= day(a['renewed']) <= clock:
            errors.append(f'{aid}: a renewal must fall after the signing and on or before the clock')
        elif not a.get('review_due') or day(a['review_due']) > day(a.get('renewed') or a['signed']) + dt.timedelta(days=366):
            errors.append(f'{aid}: needs a review within a year')
        elif day(a['review_due']) < clock:
            errors.append(f'{aid}: its review is overdue')
    elif status == 'drafted':
        for k in ('owner', 'needed_by', 'gate'):
            if not a.get(k):
                errors.append(f'{aid}: a drafted agreement needs {k.replace("_", " ")}')
        if a.get('needed_by') and day(a['needed_by']) < clock:
            errors.append(f'{aid}: was needed by {a["needed_by"]} and is still unsigned')
    elif status not in ('expired', 'terminated'):
        errors.append(f'{aid}: unknown status {status}')

# (6) A lapsed agreement does not keep a rule open.
live = {rn for a in agreements.values() if a.get('status') in ('signed', 'drafted') for rn in a.get('rules', [])}
for aid, a in agreements.items():
    if a.get('status') in ('expired', 'terminated'):
        for rn in a.get('rules', []):
            if rn in rules and rn not in live and rules[rn]['action'] == 'allow':
                errors.append(f'{aid}: is {a["status"]}, but rule {rn} still allows its traffic')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
signed = sum(a['status'] == 'signed' for a in agreements.values())
print(f'{len(boundary)} boundary flows covered by {len(agreements)} agreements ({signed} signed) and {len(reg["exclusions"])} exclusions, each paired with its firewall rules')
