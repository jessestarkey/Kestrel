"""Check the supply chain risk assessment, dependency map, and finding register. GV-3.3.1
to GV-3.3.3, under SCRM plan Section 4.

The rules:
  (1) The method names the charter's scale, the four factors, a cadence, and a change
      window. The latest assessment covers every Tier 1 supplier and every supplier the
      map names, answers each factor for each, and rates each on Section 1's bands. Every
      finding a source names exists in this register or the supplier register.
  (2) The latest assessment falls within the cadence of the clock. Every SCRM plan
      trigger event after it that names a supplier in scope has an update within the
      change window.
  (3) The map holds every dependency the business impact analysis names, and any other
      entry names the processes it serves. Every supplier it names is in the register,
      no entry carries a criticality of its own, and every entry names at least one
      subtier. A subtier the program cannot see names a finding that exists.
  (4) The concentrations recorded are exactly the ones the criteria find in the map, and
      each names a finding that exists.
  (5) Every finding has its fields and its Section 1 rating. An open finding's target
      has not passed. A closed one names its closure and date. A risk carried within
      tolerance is one its CCSD rows' tolerance tier carries, an accepted risk names a
      granted acceptance, and a finding rated Moderate or above names its risk register
      entry.

A date still reading DATE-PENDING is allowed until the coordinator records it.
Run from the repository root: python tools/suppliers/check_supply_chain_risk.py [supply-chain-risk.yaml]
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'supply-chain-risk.yaml'), encoding='utf-8'))
suppliers = load('tools', 'suppliers', 'suppliers.yaml')['suppliers']
scrm = load('tools', 'suppliers', 'scrm.yaml')
bia = load('infra', 'inventory', 'business-impact.yaml')['processes']
tiers = load('tools', 'risk', 'appetite.yaml')['tiers']
risks = {r['id'] for r in load('tools', 'risk', 'register.yaml').get('risks') or []}
acc = {a['id']: a for a in load('tools', 'risk', 'acceptances.yaml')['acceptances']}
gaps = {g.get('jira') for g in (load('tools', 'provenance', 'sources.yaml').get('gaps') or {}).values()}
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
PENDING = 'DATE-PENDING'
FACTORS = ('origin', 'ownership', 'practice', 'support')
CLOSURES = {'supplier fix', 'second source', 'compensating control', 'supplier not used', 'within tolerance', 'accepted risk'}
errors = []


def day(v):
    """A date, None for DATE-PENDING, or False when the value is neither."""
    if v == PENDING:
        return None
    try:
        return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))
    except ValueError:
        return False


def band(score):
    return 'Very Low' if score <= 3 else 'Low' if score <= 6 else 'Moderate' if score <= 12 else 'High' if score <= 16 else 'Very High'


def scored(where, x):
    l, i = x.get('likelihood'), x.get('impact')
    if l not in range(1, 6) or i not in range(1, 6) or x.get('rating') != band(l * i):
        errors.append(f'{where}: {l} x {i} is rated {band(l * i) if isinstance(l, int) and isinstance(i, int) else "on no scale"} under Section 1, not {x.get("rating")}')


def carried(rows, rating):
    tier = next((t for t in tiers if set(rows or []) & set(t['ccsd_rows'])), None) or next(t for t in tiers if t['id'] == 'mission-data')
    return rating in tier['carried']


findings = {f.get('id'): f for f in reg.get('findings') or []}
vendor_findings = {f['id'] for s in suppliers.values() for f in s.get('findings') or []}
known = set(findings) | vendor_findings | gaps
dm = reg.get('dependency_map') or {}
deps = dm.get('dependencies') or {}

# (1) The method and the latest assessment.
m = reg.get('method') or {}
if m.get('scale') != 'Risk Management Program Charter, Section 1' or set(m.get('factors') or {}) != set(FACTORS) \
        or not m.get('cadence_days') or not m.get('change_window_days'):
    errors.append('method: names the charter\'s Section 1 scale, the four factors, a cadence, and a change window')
assessments = reg.get('assessments') or []
if not assessments:
    errors.append('no assessment is recorded')
    assessments = [{}]
latest = assessments[-1]
sources = latest.get('sources') or {}
mapped = {s for d in deps.values() for s in d.get('suppliers') or []}
scope = {sid for sid, s in suppliers.items() if s.get('tier') == 1} | mapped
for sid in sorted(scope - set(sources)):
    errors.append(f'{latest.get("id")}: {sid} is in scope but not assessed')
for sid, s in sources.items():
    if sid not in suppliers:
        errors.append(f'{latest.get("id")}: {sid} is not in the supplier register')
    for f in FACTORS:
        if not s.get(f):
            errors.append(f'{latest.get("id")} {sid}: answers no {f}')
    scored(f'{latest.get("id")} {sid}', s)
    for fid in s.get('findings') or []:
        if fid not in known:
            errors.append(f'{latest.get("id")} {sid}: names finding {fid}, which no register holds')

# (2) Cadence and material changes.
when = day(latest.get('date'))
if when is False:
    errors.append(f'{latest.get("id")}: its date is not a date')
elif when:
    if when > clock or (clock - when).days > m.get('cadence_days', 365):
        errors.append(f'{latest.get("id")}: dated {when}, outside the {m.get("cadence_days")}-day cadence of the clock')
    win = dt.timedelta(days=m.get('change_window_days', 30))
    for e in scrm.get('events') or []:
        d = day(e.get('date'))
        if d and d > when and e.get('supplier') in scope:
            u = next((u for u in latest.get('updates') or [] if u.get('event') == e['id']), None)
            ud = day(u.get('date')) if u else None
            if not u or (ud and not d <= ud <= d + win):
                errors.append(f'{e["id"]}: changed {e["supplier"]} after {latest.get("id")}, with no update within {win.days} days')

# (3) The map.
named = {}
for p in bia:
    ex = p.get('execution') or {}
    for d in (ex.get('depends_on') or []) + (ex.get('traced_to') or []):
        named.setdefault(d, set()).add(p['name'])
processes = {p['name']: p for p in bia}
for d in sorted(set(named) - set(deps)):
    errors.append(f'map: {d} is a dependency the business impact analysis names, but the map does not')
for name, d in deps.items():
    if name not in named:
        if not d.get('serves') or set(d['serves']) - set(processes):
            errors.append(f'map {name}: an entry the analysis does not name lists the processes it serves')
        else:
            named[name] = set(d['serves'])
    if 'criticality' in d or 'mission_criticality' in d:
        errors.append(f'map {name}: criticality comes from the business impact analysis, not the map')
    if not d.get('suppliers') and not d.get('open_source'):
        errors.append(f'map {name}: names no supplier or open source product')
    for s in d.get('suppliers') or []:
        if s not in suppliers:
            errors.append(f'map {name}: {s} is not in the supplier register')
    if not d.get('subtier'):
        errors.append(f'map {name}: maps nothing below the direct supplier')
    for t in d.get('subtier') or []:
        if t.get('visibility') == 'none':
            if t.get('finding') not in known:
                errors.append(f'map {name}: a subtier it cannot see names no finding')
        elif not (t.get('what') and t.get('source') and t.get('country')):
            errors.append(f'map {name}: a subtier entry names what, its source, and its country')
    if not d.get('alternative'):
        errors.append(f'map {name}: names its alternative, or none')

# (4) Concentrations, derived from the map.
RANK = {'mission-critical': 0, 'mission-essential': 1, 'mission-support': 2, 'administrative': 3}
crit = {n: min((processes[p]['mission_criticality'] for p in ps), key=RANK.get) for n, ps in named.items() if n in deps}
group = lambda sid: (suppliers[sid].get('parent') or suppliers[sid]['name']).split(',')[0]
behind = {}
for name, d in deps.items():
    if crit.get(name) == 'mission-critical':
        for s in d.get('suppliers') or []:
            if s in suppliers:
                behind.setdefault(group(s), set()).add(name)
want = {('shared-supplier', g) for g, ds in behind.items() if len(ds) > 1}
want |= {('single-source', n) for n, d in deps.items() if d.get('alternative') == 'none'}
bad = set(dm.get('countries_of_concern') or [])
want |= {('country-of-concern', n) for n, d in deps.items() if any(t.get('country') in bad for t in d.get('subtier') or [])}
have = {(c.get('criterion'), c.get('subject')): c for c in dm.get('concentrations') or []}
for k in sorted(want - set(have)):
    errors.append(f'map: the {k[0]} criterion finds {k[1]}, with no recorded concentration')
for k in sorted(set(have) - want):
    errors.append(f'map: records a {k[0]} concentration at {k[1]}, which the criteria do not find')
for k, c in have.items():
    if c.get('finding') not in known:
        errors.append(f'map: the {k[0]} concentration at {k[1]} names no finding that exists')
if set(dm.get('criteria') or {}) != {'shared-supplier', 'single-source', 'country-of-concern'}:
    errors.append('map: states the three concentration criteria')

# (5) Findings.
for fid, f in findings.items():
    for k in ('source', 'summary', 'ccsd_rows', 'owner', 'treatment', 'target', 'state'):
        if not f.get(k):
            errors.append(f'{fid}: missing {k}')
    scored(fid, f)
    t = day(f.get('target'))
    if f.get('state') == 'open':
        if not t or t < clock:
            errors.append(f'{fid}: an open finding\'s target has passed or is not a date')
    elif f.get('state') == 'closed':
        if f.get('closure') not in CLOSURES or day(f.get('closed')) is False:
            errors.append(f'{fid}: a closed finding names a closure of {", ".join(sorted(CLOSURES))} and its date')
        if f.get('closure') == 'within tolerance' and not carried(f.get('ccsd_rows'), f.get('rating')):
            errors.append(f'{fid}: a {f.get("rating")} risk on rows {f.get("ccsd_rows")} is not carried in its tolerance tier, so it needs a treatment')
        if f.get('closure') == 'accepted risk' and (acc.get(f.get('acceptance')) or {}).get('status') != 'granted':
            errors.append(f'{fid}: closed as an accepted risk with no granted acceptance')
    else:
        errors.append(f'{fid}: a state is open or closed')
    if f.get('rating') in ('Moderate', 'High', 'Very High') and f.get('risk') not in risks:
        errors.append(f'{fid}: rated {f.get("rating")}, so it names its risk register entry')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{latest.get("id")} assesses {len(sources)} suppliers, the map traces {len(deps)} dependencies with '
      f'{len(have)} concentrations, and {sum(f.get("state") == "open" for f in findings.values())} of {len(findings)} findings are open')
