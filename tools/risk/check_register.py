"""Check KESTREL's risk register against its procedure. RK-1.3.1 to RK-1.3.3.

The rules, from the RK-1.3 design and the Risk Register wiki page:
  (1) Every intake route names the outcomes that feed it, each in the SIP, and the
      routes include every source the design names.
  (2) Every entry has a unique RISK-year-number ID, the fields the schema lists, a route
      the intake names, and controls in the SCTM. No two open entries share a source
      record, since duplicates are merged at intake.
  (3) The score is likelihood times impact on Section 1's scales, and the rating is the
      band Section 1 gives it. An accepted entry carries the same score as its acceptance.
  (4) The treatment is mitigate, accept, avoid, or transfer. Mitigate links to POA&M
      items that exist, accept to a granted acceptance, and the status agrees.
  (5) Every entry is owned by a named person, never a team, and every status update was
      made by that owner. An entry the program cannot own is escalated rather than
      assigned, with a record of where it went.
  (6) An open entry's status was updated within 35 days, and its review date has not
      passed. A date may read DATE-PENDING until the board records it.
  (7) The quarterly review is held by its first due date and within three months of the
      last, with the owners present, and each review reports to the steering committee
      and the ISSM.

Run from the repository root: python tools/risk/check_register.py [register.yaml]
"""
import datetime as dt, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'register.yaml'), encoding='utf-8'))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
outcomes = {o['id'] for o in deps['outcomes']}
teams = {re.split(r',| \(', o['team'])[0] for o in deps['outcomes']} | {'Security Team', 'Platform Team', 'Program Office'}
sctm = set(re.findall(r'^\| ([A-Z]{2}-\d+(?:\(\d+\))?) \| ', open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read(), re.M))
poam = {i['id']: i for i in load('tools', 'poam', 'poam.yaml').get('items') or []}
acc = {a['id']: a for a in load('tools', 'risk', 'acceptances.yaml')['acceptances']}
ROUTES_NEEDED = {'threat-model', 'architecture-risk', 'penetration-test', 'assessment', 'continuous-monitoring',
                 'ai-certification', 'supply-chain', 'stig', 'emerging-technology', 'poam', 'risk-acceptance'}
TREATMENTS = {'mitigate': 'treating', 'accept': 'accepted', 'avoid': 'treating', 'transfer': 'escalated'}
FIELDS = ('id', 'risk', 'source', 'controls', 'ccsd_rows', 'likelihood', 'impact', 'rating', 'treatment', 'owner',
          'owner_role', 'opened', 'review_date', 'status', 'updates')
errors = []


def band(score):
    """Section 1's rating for a likelihood times impact score."""
    return 'Very Low' if score <= 3 else 'Low' if score <= 6 else 'Moderate' if score <= 12 else 'High' if score <= 16 else 'Very High'


def day(v):
    """A date, None for DATE-PENDING, or False when the value is neither."""
    if v == 'DATE-PENDING':
        return None
    try:
        return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))
    except ValueError:
        return False


def months(d, n):
    m = d.month - 1 + n
    return dt.date(d.year + m // 12, m % 12 + 1, min(d.day, 28))


# (1)
routes = {}
for r in reg.get('intake') or []:
    routes[r['route']] = r
    if not r.get('outcomes') or set(r['outcomes']) - outcomes or not r.get('how'):
        errors.append(f"intake {r['route']}: a route names how a risk arrives and the SIP outcomes that feed it")
for missing in sorted(ROUTES_NEEDED - set(routes)):
    errors.append(f'intake: no route from {missing}')

# (2) to (6)
seen, sources = set(), {}
for e in reg.get('risks') or []:
    rid = e.get('id', '?')
    missing = [f for f in FIELDS if e.get(f) in (None, '', [])]
    if missing:
        errors.append(f"{rid}: missing {', '.join(missing)}")
        continue
    if not re.fullmatch(r'RISK-\d{4}-\d{3}', rid) or rid in seen:
        errors.append(f'{rid}: IDs are RISK-year-number and unique')
    seen.add(rid)
    src = e['source']
    if src.get('route') not in routes or not src.get('ref'):
        errors.append(f'{rid}: its source is an intake route with the record it came from')
    if e['status'] != 'closed':
        key = (src.get('route'), src.get('ref'))
        if key in sources:
            errors.append(f'{rid}: it duplicates {sources[key]}, so the two are merged at intake')
        sources[key] = rid
    for c in e['controls']:
        if c not in sctm:
            errors.append(f'{rid}: {c} is not in the SCTM')
    # (3)
    if not (e['likelihood'] in range(1, 6) and e['impact'] in range(1, 6)) or e['rating'] != band(e['likelihood'] * e['impact']):
        errors.append(f"{rid}: {e['likelihood']} x {e['impact']} is rated {band(e['likelihood'] * e['impact'])} under Section 1")
    # (4)
    t = e['treatment']
    if t not in TREATMENTS:
        errors.append(f'{rid}: the treatment is mitigate, accept, avoid, or transfer')
    if t == 'mitigate' and (not e.get('poam') or any(p not in poam for p in e['poam'])):
        errors.append(f'{rid}: a mitigated risk links to POA&M items that exist')
    if t == 'accept':
        a = acc.get(e.get('acceptance'))
        # A closed entry's acceptance is closed or expired with it, since the fix or the
        # expiry that ended one ends the other.
        want = ('closed', 'expired') if e['status'] == 'closed' else ('granted',)
        if not a or a.get('status') not in want:
            errors.append(f"{rid}: an accepted risk links to a granted acceptance, or a closed or expired one once the risk is closed")
        elif (a['likelihood'], a['impact']) != (e['likelihood'], e['impact']):
            errors.append(f"{rid}: it is scored differently from {a['id']}")
    if e['status'] not in ('open', 'closed', TREATMENTS.get(t)):
        errors.append(f"{rid}: a {t} treatment leaves the entry open, {TREATMENTS.get(t)}, or closed")
    # (5)
    owner = str(e['owner'])
    if owner in teams or 'Team' in owner or not re.fullmatch(r"[A-Z][\w'-]+( [A-Z][\w'-]+)+", owner):
        errors.append(f'{rid}: the owner is a named person, not a team')
    if any(u.get('by') != owner for u in e['updates']):
        errors.append(f'{rid}: only the owner updates the status')
    if e.get('program_owned') is False:
        x = e.get('escalated') or {}
        if e['status'] not in ('escalated', 'closed') or not x.get('to') or not x.get('ref') or day(x.get('date')) is False:
            errors.append(f'{rid}: a risk the program cannot own is escalated, with where it went')
    # (6)
    dates = [day(u.get('date')) for u in e['updates']]
    if False in dates or day(e['opened']) is False or day(e['review_date']) in (None, False):
        errors.append(f'{rid}: its dates are ISO dates, or DATE-PENDING where the board records them')
        continue
    if e['updates'][-1].get('status') != e['status']:
        errors.append(f'{rid}: its status is the one its owner last recorded')
    if e['status'] != 'closed':
        real = [d for d in dates if d]
        if len(real) == len(dates) and (clock - max(real)).days > 35:
            errors.append(f'{rid}: its owner has not updated it in 35 days')
        if day(e['review_date']) < clock:
            errors.append(f'{rid}: its review date has passed')

# (7)
rv = reg.get('review') or {}
held = sorted(day(r['date']) for r in reg.get('reviews') or [] if day(r.get('date')))
due = day(rv.get('first_due'))
if not held and due and due < clock:
    errors.append('the first quarterly review is past due')
for a, b in zip(held, held[1:] + [clock]):
    if months(a, rv.get('cadence_months', 3)) < b:
        errors.append(f'the review after {a} was not held within {rv.get("cadence_months", 3)} months')
for r in reg.get('reviews') or []:
    present = {e['owner'] for e in reg.get('risks') or [] if e.get('status') != 'closed' and day(e.get('opened')) and day(e['opened']) <= day(r.get('date'))}
    if not set(r.get('attendees') or []) >= present:
        errors.append(f"the review on {r.get('date')}: every open entry's owner attends")
    if set(rv.get('reported_to') or []) - set(r.get('reported_to') or []):
        errors.append(f"the review on {r.get('date')}: it reports to the steering committee and the ISSM")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
risks = reg.get('risks') or []
print(f"Risk register: {len(risks)} entries from {len(routes)} intake routes, {sum(e['status'] != 'closed' for e in risks)} open, "
      'each scored on Section 1, owned by a named person, linked to its POA&M items or acceptance, and current')
