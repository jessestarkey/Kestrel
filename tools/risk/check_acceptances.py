"""Check KESTREL's risk acceptance register against the Risk Acceptance Process. RK-1.4.1 to RK-1.4.3.

The rules, from the RK-1.4 design and the Risk Acceptance Process wiki page:
  (1) Every entry has a unique ID and the fields the process names, a source of a listed
      kind, an owner, the team its finding blocks, and at least one compensating measure.
  (2) The ISSM in office scored it, and its rating is Section 1's rating of its
      likelihood and impact.
  (3) The role the acceptance ladder entitles for that rating, in the column its CCSD rows
      set, granted it, or the AO did. Nothing in a never-carried band stands.
  (4) The deciding authority never sits in the team whose delivery the finding blocks.
  (5) It was decided after it was requested and not after the clock, and it expires
      within a year of the decision. Each extension also runs a year at most, and the
      second and later extensions are the AO's.
  (6) A granted acceptance was decided or re-reviewed within the last quarter, and each
      review was made by an authority entitled to decide it.
  (7) An acceptance past its expiry is no longer granted. An expired one names the open
      finding or POA&M item that replaced it.
  (8) Its source finding exists. A threat model finding is marked accepted, citing this
      entry and its expiration, exactly while the entry is granted, and no threat model
      finding is marked accepted without a granted entry behind it.
  (9) AI-6.4.1. An acceptance an AI gate needs carries an ai_gate block naming a known
      gate, the model version or configuration, the use cases, the certification record
      where the gate has one, and the finding, which is its source's reference rather than
      a restatement. It touches CCSD row 8 or 10, so the ladder's flight safety column
      decides it, and at AL 4 only the AO grants it.

Run from the repository root: python tools/risk/check_acceptances.py [path-to-register [threat-models-dir]]
"""
import datetime as dt, glob, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acceptances as A  # noqa: E402

ROOT = A.ROOT
reg = A.load(sys.argv[1] if len(sys.argv) > 1 else None)
MODELS = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'threat-models', 'models')
appetite = yaml.safe_load(open(os.path.join(HERE, 'appetite.yaml'), encoding='utf-8'))
charter = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Risk-Management-Program-Charter.md'), encoding='utf-8').read()
appts = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'appointments', 'register.yaml'), encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
BANDS = A.bands(charter)
FLIGHT = 'flight-safety-and-keys'
NEVER = 'Never carried'
KINDS = {'Threat model', 'Hardening waiver', 'Policy exception', 'Assessment finding', 'Vulnerability',
         'Supply chain finding', 'AI review board condition', 'Other'}
STATUSES = {'requested', 'granted', 'refused', 'closed', 'expired'}
DECISIONS = {'continue', 'close', 'extend'}
QUARTER = dt.timedelta(days=92)
FIELDS = ('id', 'request', 'source', 'risk', 'owner', 'blocks', 'ccsd_rows', 'likelihood', 'impact', 'rating',
          'scored_by', 'compensating', 'ends_when', 'requested', 'status')
# The organization each accepting role belongs to, for rule (4).
HOME = {'AO': 'Government', 'PMO ISSE': 'Program Office'}
errors, notices = [], []

flight_rows = set(next(t['ccsd_rows'] for t in appetite['tiers'] if t['id'] == FLIGHT))
all_rows = {r for t in appetite['tiers'] for r in t['ccsd_rows']}
ladder = {row['rating']: row for row in appetite['ladder']}
issm = {l['holder'] for l in appts['letters'] if l['role'] == 'ISSM' and l.get('status') == 'current'}


def date(e, key, where):
    # DATE-PENDING is a decision the board has yet to date. Until it is filled it reads as
    # the clock's date, as in check_register.py.
    if e.get(key) == 'DATE-PENDING':
        return clock
    try:
        return A.day(e[key])
    except (KeyError, TypeError, ValueError):
        errors.append(f'{where}: {key} must be a date, not {e.get(key)!r}')
        return None


def year_after(d):
    try:
        return d.replace(year=d.year + 1)
    except ValueError:  # 29 February
        return d.replace(year=d.year + 1, day=28)


def entitled(e):
    """The roles that may decide this entry under today's ladder, or None if never carried."""
    col = FLIGHT if set(e.get('ccsd_rows') or []) & flight_rows else 'elsewhere'
    by = ladder.get(e.get('rating'), {}).get(col, {}).get('by')
    if by in (None, NEVER):
        return None, col
    return {by, 'AO'}, col


tracked = {}
for path in glob.glob(os.path.join(MODELS, '**', '08-risk-tracking.yml'), recursive=True):
    rel = 'threat-models/models/' + os.path.relpath(path, MODELS).replace(os.sep, '/')
    for k, v in ((yaml.safe_load(open(path, encoding='utf-8')) or {}).get('risk_tracking') or {}).items():
        tracked[(rel, k)] = v or {}

entries = reg.get('acceptances') or []
ids = [e.get('id') for e in entries]
for e in entries:
    where = e.get('id') or '(no id)'

    # (1) Fields.
    missing = [f for f in FIELDS if e.get(f) in (None, '', [])]
    if missing:
        errors.append(f'{where}: missing {", ".join(missing)}')
        continue
    if not re.fullmatch(r'ACC-\d{4}-\d{3}', where) or ids.count(where) != 1:
        errors.append(f'{where}: needs a unique ID of the form ACC-YYYY-NNN')
    if e['status'] not in STATUSES:
        errors.append(f'{where}: status {e["status"]} is not one of {sorted(STATUSES)}')
    src = e['source']
    if src.get('kind') not in KINDS or not src.get('ref'):
        errors.append(f'{where}: its source must be one of the listed kinds and name its record')
    for r in e['ccsd_rows']:
        if r not in all_rows:
            errors.append(f'{where}: CCSD row {r} is not in the CCSD')

    # (2) Scoring.
    if e['scored_by'] not in issm:
        errors.append(f'{where}: must be scored by the ISSM in office, not {e["scored_by"]}')
    if not all(isinstance(e[k], int) and 1 <= e[k] <= 5 for k in ('likelihood', 'impact')):
        errors.append(f'{where}: likelihood and impact are each scored 1 to 5')
    elif A.rating(e['likelihood'], e['impact'], BANDS) != e['rating']:
        errors.append(f'{where}: {e["likelihood"]} x {e["impact"]} rates {A.rating(e["likelihood"], e["impact"], BANDS)}, not {e["rating"]}')

    if e['status'] in ('requested', 'refused'):
        continue
    roles, col = entitled(e)
    decided = date(e, 'decided', where)
    requested = date(e, 'requested', where)
    expires = date(e, 'expires', where)
    if not (decided and requested and expires):
        continue

    # (3) and (4) Authority.
    if e.get('granted_by') not in HOME:
        errors.append(f'{where}: granted by {e.get("granted_by")}, which is not an accepting role')
    if e['status'] == 'granted':
        if roles is None:
            errors.append(f'{where}: a {e["rating"]} risk in the {col} column is never carried, so it cannot stand')
        elif e.get('granted_by') not in roles:
            errors.append(f'{where}: a {e["rating"]} risk in the {col} column is the {" or the ".join(sorted(roles))}\'s to accept, not the {e.get("granted_by")}\'s')
    if e['blocks'].split(' (')[0] == HOME.get(e.get('granted_by')):
        errors.append(f'{where}: the {e["granted_by"]} cannot accept a risk that blocks its own team\'s delivery')

    # (5) Dates and extensions.
    if not requested <= decided <= clock:
        errors.append(f'{where}: must be decided on or after its request and not after the clock')
    if not decided < expires <= year_after(decided):
        errors.append(f'{where}: must expire after its decision and within a year of it')
    last = decided
    for i, x in enumerate(e.get('extensions') or []):
        xd, xe = date(x, 'date', where), date(x, 'expires', where)
        if not (xd and xe):
            continue
        if not last <= xd <= clock or not xd < xe <= year_after(xd):
            errors.append(f'{where}: extension {i + 1} must follow the last decision, not pass the clock, and run a year at most')
        if i >= 1 and x.get('by') != 'AO':
            errors.append(f'{where}: extension {i + 1} goes to the AO, since an acceptance extended twice is a finding about the program')
        elif roles and x.get('by') not in roles:
            errors.append(f'{where}: extension {i + 1} was made by {x.get("by")}, who is not entitled to decide it')
        last = xd

    # (6) Re-review.
    for rv in e.get('reviews') or []:
        rd = date(rv, 'date', where)
        if rd and not decided <= rd <= clock:
            errors.append(f'{where}: a review dated {rd} falls outside its decision and the clock')
        if rv.get('decision') not in DECISIONS:
            errors.append(f'{where}: a review must decide continue, close, or extend')
        if roles and rv.get('by') not in roles:
            errors.append(f'{where}: a review by {rv.get("by")}, who is not entitled to decide it')
        if rd:
            last = max(last, rd)
    end = A.expires_on(e)
    if e['status'] == 'granted':
        if last + QUARTER < clock:
            errors.append(f'{where}: last decided or reviewed {last}, so its quarterly re-review is overdue')
        # (7) Expiry.
        if end < clock:
            errors.append(f'{where}: expired {end} but is still granted. Mark it expired and reopen the finding')
        elif end <= clock + dt.timedelta(days=30):
            notices.append(f'{where} expires {end}, within 30 days: re-decide it before then')
    elif e['status'] == 'expired' and not e.get('reopened'):
        errors.append(f'{where}: is expired but names no open finding or POA&M item in its place')

    # (8) The source finding.
    if src.get('file'):
        fpath = os.path.join(ROOT, src['file'])
        if src['file'].startswith('threat-models/models/'):
            fpath = os.path.join(MODELS, src['file'][len('threat-models/models/'):])
        if not os.path.isfile(fpath) or src.get('finding', src['ref']) not in open(fpath, encoding='utf-8').read():
            errors.append(f'{where}: its source file does not hold {src.get("finding", src["ref"])}')
    if src.get('kind') == 'Threat model':
        t = tracked.get((src.get('file'), src.get('finding')))
        if t is None:
            errors.append(f'{where}: no threat model tracking entry {src.get("finding")}')
        elif e['status'] == 'granted':
            text = ' '.join(str(t.get('justification') or '').split())
            if t.get('status') != 'accepted' or t.get('ticket') != where or f'Expiration: {end}' not in text:
                errors.append(f'{where}: its threat model finding must be accepted, cite {where}, and state "Expiration: {end}"')
        elif t.get('status') == 'accepted' and t.get('ticket') == where:
            errors.append(f'{where}: is {e["status"]}, but its threat model finding is still marked accepted')

    # (9) AI gate acceptances.
    g = e.get('ai_gate')
    if g is not None:
        if g.get('gate') not in A.AI_GATES:
            errors.append(f'{where}: names AI gate {g.get("gate")}, which is not one of {sorted(A.AI_GATES)}')
        if not g.get('model_version') or not g.get('use_cases'):
            errors.append(f'{where}: an AI gate acceptance names the model version or configuration and its use cases')
        unknown = set(g.get('use_cases') or []) - set(A.ai_levels())
        if unknown:
            errors.append(f'{where}: names use cases the robustness register does not hold: {sorted(unknown)}')
        if g.get('gate') in A.CERTIFIED_GATES and not re.fullmatch(r'CERT-\d{4}-\d{3}', str(g.get('certification'))):
            errors.append(f'{where}: a gate acceptance at certification names its CERT record')
        if g.get('finding') != src.get('ref'):
            errors.append(f'{where}: the AI gate finding must be the source reference, not a restatement')
        if not set(e['ccsd_rows']) & {8, 10}:
            errors.append(f'{where}: an AI gate acceptance touches CCSD row 8 or 10')
        if e['status'] == 'granted' and e.get('granted_by') != A.route(e['rating'], e['ccsd_rows'], g.get('use_cases'), appetite):
            errors.append(f'{where}: an AI gate acceptance rated {e["rating"]} at AL {A.level(g.get("use_cases"))} is the {A.route(e["rating"], e["ccsd_rows"], g.get("use_cases"), appetite)}\'s to grant')

granted = {e['id']: e for e in entries if e.get('status') == 'granted' and e.get('id')}
for (rel, k), t in sorted(tracked.items()):
    if t.get('status') == 'accepted' and t.get('ticket') not in granted:
        errors.append(f'{rel}: {k} is accepted, but cites no granted acceptance in the register')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
for n in notices:
    print('Notice:', n)
by = {}
for e in granted.values():
    by[e['granted_by']] = by.get(e['granted_by'], 0) + 1
print(f"Risk acceptance register: {len(entries)} entries, {len(granted)} granted ("
      + ', '.join(f'{n} by the {r}' for r, n in sorted(by.items())) + '), each within the ladder, re-reviewed this quarter, and unexpired')
