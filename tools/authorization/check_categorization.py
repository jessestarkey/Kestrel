"""Check KESTREL's security categorization. GV-5.5.1 to GV-5.5.3.

The rules:
  (1) Each objective's level is the highest value the CCSD's information types hold for
      it, and names the rows that hold that value and no others, unless a recorded adjustment
      raised or lowered it.
  (2) Every adjustment names its objective, what was weighed, a decision, and a
      rationale, and a level that departs from the highest value has one that moved it.
  (3) The record evaluated the CCSD version now in force, over all of its rows, so a
      CCSD revision fails this check until the categorization is reassessed.
  (4) The CCSD's Section 4, the SSP, and the OSCAL SSP state the same three levels.
  (5) The first concurrence came before the baseline was selected and matches the date
      the CCSD records, and every concurrence names a CCSD version that existed by then.
  (6) The latest concurrence covers the version and rows evaluated, and none is dated
      after the demo clock.
  (7) The categorization was reassessed within the reassessment cadence before the demo
      clock, over the version and rows evaluated, and the review weighed every agreement
      in the interconnection register signed by its date. It records its result, its
      findings, and what it proposes (GV-5.5.3).

Run from the repository root: python tools/authorization/check_categorization.py [path-to-record]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
rec = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'categorization.yaml'), encoding='utf-8'))
ccsd = open(os.path.join(ROOT, 'docs', '02-ccsd.md'), encoding='utf-8').read()
ssp = open(os.path.join(ROOT, 'docs', '06-ssp', 'index.md'), encoding='utf-8').read()
oscal = json.load(open(os.path.join(ROOT, 'docs', '06-ssp', 'kestrel-ssp.oscal.json'), encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
LEVEL = {'Low': 1, 'Moderate': 2, 'High': 3}
OBJ = ['confidentiality', 'integrity', 'availability']
DECISIONS = {'Raised', 'Lowered', 'Not raised', 'Not lowered'}
errors = []


def day(v):
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def section(title):
    m = re.search(rf'^## {re.escape(title)}.*?(?=^## |\Z)', ccsd, re.M | re.S)
    return m.group(0) if m else ''


def rows(block):
    out = []
    for line in block.splitlines():
        if line.startswith('|') and not re.match(r'^\|[-: |]+\|$', line):
            out.append([c.strip().replace('*', '') for c in line.strip().strip('|').split('|')])
    return out[1:]


types = {int(r[0]): dict(zip(OBJ, r[2:5])) for r in rows(section('3. ')) if r[0].isdigit()}
version = re.search(r'^\| CCSD Version \| ([\d.]+)', ccsd, re.M).group(1)
history = {r[0]: day(r[1]) for r in rows(section('Document Control')) if re.fullmatch(r'[\d.]+', r[0])}

# (1) and (2) The levels and the adjustments.
moved = {a['objective']: a['decision'] for a in rec.get('adjustments') or [] if a.get('decision') in ('Raised', 'Lowered')}
for a in rec.get('adjustments') or []:
    for k in ('objective', 'considered', 'decision', 'rationale'):
        if not a.get(k):
            errors.append(f"adjustment to {a.get('objective', '?')}: missing {k}")
    if a.get('objective') not in OBJ:
        errors.append(f"adjustment: {a.get('objective')} is not an objective")
    if a.get('decision') not in DECISIONS:
        errors.append(f"adjustment to {a.get('objective')}: decision is one of {sorted(DECISIONS)}")
for o in OBJ:
    top = max(LEVEL[t[o]] for t in types.values())
    name = {v: k for k, v in LEVEL.items()}[top]
    got = rec['system'][o]
    if got['level'] != name and o not in moved:
        errors.append(f"{o}: the record says {got['level']}, but the highest information type value is {name}, and no adjustment moved it")
    if got['level'] == name:
        holders = sorted(n for n, t in types.items() if t[o] == name)
        if sorted(got['set_by']) != holders:
            errors.append(f"{o}: set by rows {holders}, not {sorted(got['set_by'])}")

# (3) The version and rows evaluated.
ev = rec['evaluated']
if str(ev['ccsd_version']) != version:
    errors.append(f"evaluated CCSD {ev['ccsd_version']}, but CCSD {version} is in force, so reassess under GV-5.5.3")
if ev['rows'] != len(types):
    errors.append(f"evaluated {ev['rows']} information types, but the CCSD lists {len(types)}")

# (4) One answer everywhere.
want = {o: rec['system'][o]['level'] for o in OBJ}
sec4 = {r[0].lower(): r[1] for r in rows(section('4. ')) if r[0].lower() in OBJ}
if sec4 != want:
    errors.append(f'CCSD Section 4 says {sec4}, not {want}')
m = re.search(r'\*\*System-level impact:\*\*\s*\n\s*\n\|[^\n]*\n\|[^\n]*\n\| (\w+) \| (\w+) \| (\w+) \|', ssp)
if not m or dict(zip(OBJ, m.groups())) != want:
    errors.append('the SSP\'s system-level impact differs from the record')
sil = oscal['system-security-plan']['system-characteristics']['security-impact-level']
got = {o: sil[f'security-objective-{o}'].replace('fips-199-', '').capitalize() for o in OBJ}
if got != want:
    errors.append(f'the OSCAL SSP says {got}, not {want}')

# (5) and (6) Concurrence.
con = rec['concurrence']
first, last = con[0], con[-1]
if day(first['date']) > day(rec['baseline_selected']):
    errors.append('the first concurrence must come before the baseline was selected')
m = re.search(r'\*\*AO concurrence:\*\* (\d{4}-\d{2}-\d{2})', ccsd)
if not m or day(m.group(1)) != day(first['date']):
    errors.append('the CCSD\'s AO concurrence date differs from the first concurrence')
for c in con:
    v = str(c['ccsd_version'])
    if v not in history or history[v] > day(c['date']):
        errors.append(f"concurrence of {c['date']}: CCSD {v} did not exist by then")
    if day(c['date']) > clock:
        errors.append(f"concurrence of {c['date']}: after the demo clock")
    if not c.get('instrument') or not c.get('by'):
        errors.append(f"concurrence of {c['date']}: names no instrument or concurring official")
if str(last['ccsd_version']) != str(ev['ccsd_version']) or last['rows'] != ev['rows']:
    errors.append('the latest concurrence does not cover the version and rows evaluated, so route it to the AO')

# (7) Reassessment.
agreements = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'interconnections', 'agreements.yaml'), encoding='utf-8'))['agreements']
rv = sorted(rec.get('reassessments') or [], key=lambda r: day(r['date']))
every = (rec.get('reassessment') or {}).get('every_days') or 0
if not 0 < every <= 365:
    errors.append('the categorization must be reassessed at least each year')
if not rv:
    errors.append('no reassessment of the categorization is recorded')
else:
    r = rv[-1]
    if day(r['date']) > clock or (clock - day(r['date'])).days > every:
        errors.append(f"the last reassessment, {r['date']}, is not within {every} days before the demo clock {clock}")
    if str(r.get('ccsd_version')) != str(ev['ccsd_version']) or r.get('rows') != ev['rows']:
        errors.append('the last reassessment does not cover the CCSD version and rows evaluated')
    signed = {k for k, a in agreements.items() if a.get('signed') and day(a['signed']) <= day(r['date'])}
    missing = sorted(signed - set(r.get('interconnections_weighed') or []))
    if missing:
        errors.append(f"the {r['date']} reassessment did not weigh the interconnections {', '.join(missing)}")
    if not r.get('by') or not r.get('result') or not r.get('findings') or 'proposed' not in r:
        errors.append(f"the {r['date']} reassessment must record who did it, its result, its findings, and what it proposes")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Categorization: {want['confidentiality']} confidentiality, {want['integrity']} integrity, "
      f"{want['availability']} availability over CCSD {version}'s {len(types)} information types, "
      f"the same in the CCSD, the SSP, and the OSCAL SSP, with the AO's concurrence of {last['date']}")
