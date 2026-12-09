"""Check the Continuous Monitoring Plan against its sources. CO-2.1.1 and CO-2.1.2.

The rules, from the CO-2 design and the SABER's CO-2.1.1 guidance:
  (1) Every metric's producing outcome is in the Security Implementation Plan, and the
      metric starts in the phase that outcome starts.
  (2) Every frequency is precise enough to schedule from, such as "Every 7 days" or "On
      every build", and none is left vague.
  (3) The assessment tiers cover every control family in the SCTM.
  (4) The out-of-cycle reporting triggers name exactly the CCSD rows rated High.
  (5) The tailoring action 3 metric uses the date the CCSD now carries.

Run from the repository root: python tools/conmon/check.py [plan.md]
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
plan = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tools', 'github', 'wiki', 'Continuous-Monitoring-Plan.md'),
            encoding='utf-8').read()
ccsd = open(os.path.join(ROOT, 'docs', '02-ccsd.md'), encoding='utf-8').read()
sctm = open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read()
sip = {o['id']: o for o in json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))['outcomes']}
errors = []


def section(title):
    return plan.split(f'## {title}', 1)[1].split('\n## ', 1)[0]


def rows(text, cols):
    """Table body rows with the given column count."""
    out = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if line.startswith('|') and len(cells) == cols and not set(cells[0]) <= set('-') and cells[0] not in ('Focus Area', 'Check', 'Control Family', 'Recipient'):
            out.append(cells)
    return out


# (1) Metrics and their producing outcomes.
metrics = rows(section('1. Monitoring Strategy and Metrics'), 6)
for area, metric, oid, _, _, start in metrics:
    o = sip.get(oid)
    if not o:
        errors.append(f'metric {metric!r}: {oid} is not an outcome in the SIP')
    elif start != f"Phase {o['start']}":
        errors.append(f"metric {metric!r}: starts in {start}, but {oid} starts in Phase {o['start']} in the SIP")
if not metrics:
    errors.append('Section 1: no metrics found')

# (2) Frequencies.
PRECISE = re.compile(r'^(Continuous|Every \d+ (minutes|hours|days)|Every (day|week|month|quarter|year)|On every [a-z]+'
                     r'|In each maintenance window|Year [123] of each cycle|When each provider\'s assessment renews)')
VAGUE = re.compile(r'\b(regularly|periodically|as needed|frequently|routinely|occasionally|when possible)\b', re.I)
sec2 = section('2. Monitoring and Assessment Frequencies')
monitoring = rows(sec2.split('**Assessment frequencies.**')[0], 2)
assessment = rows(sec2.split('**Assessment frequencies.**')[1], 3)
for what, freq in [(r[0], r[1]) for r in monitoring] + [(r[0], r[1]) for r in assessment]:
    if not PRECISE.match(freq) or VAGUE.search(freq):
        errors.append(f'frequency for {what!r}: {freq!r} is not precise enough to schedule from')

# (3) Every SCTM family has an assessment tier.
families = set(re.findall(r'^\| ([A-Z]{2})-\d', sctm, re.M))
tiered = {f for r in assessment for f in re.findall(r'\b([A-Z]{2})\b', r[0])}
for f in sorted(families - tiered):
    errors.append(f'assessment: the {f} family has no assessment tier')
if not any(r[0] == 'Inherited controls' for r in assessment):
    errors.append('assessment: inherited controls have no tier')

# (4) The High rows.
high = set()
for line in ccsd.splitlines():
    m = re.match(r'^\| (\d+) \| [^|]+ \| (\w+|\*\*High\*\*) \| (\w+|\*\*High\*\*) \| (\w+|\*\*High\*\*) \|', line)
    if m and 'High' in ''.join(m.groups()[1:]):
        high.add(int(m.group(1)))


def named_rows(text):
    m = re.search(r'\brows? ((?:\d+(?:,? (?:and|or) |, ))*\d+)', text)
    return {int(n) for n in re.findall(r'\d+', m.group(1))} if m else set()


sec3 = section('3. Security Status Reporting')
for where, text in (('the AO summary trigger', next((r[3] for r in rows(sec3, 4) if r[1] == 'Monthly in summary'), '')),
                    ('reporting at once', sec3.split('**Reporting at once.**', 1)[-1])):
    if named_rows(text) != high:
        errors.append(f"reporting: {where} names CCSD rows {sorted(named_rows(text))}, but the High rows are {sorted(high)}")

# (5) Tailoring action 3's date.
dates = re.findall(r'tailoring action 3 to (\d{4}-\d{2}-\d{2})', ccsd)
row = next((r for r in metrics if r[1] == "CCSD tailoring action 3's date"), None)
if not dates or not row or dates[-1] not in row[3]:
    errors.append(f"tailoring action 3: the metric must use the CCSD's date, {dates[-1] if dates else 'none found'}")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'Continuous Monitoring Plan: {len(metrics)} metrics on their SIP phases, {len(monitoring) + len(assessment)} precise frequencies, '
      f'{len(families)} families tiered, and reporting on CCSD rows {sorted(high)}')
