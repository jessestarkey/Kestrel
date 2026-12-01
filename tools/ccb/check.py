"""Check the Configuration Control Board's decision log. GV-1.5.3.

The rules:
  (1) Decision IDs run in sequence with no gaps, and meeting dates never go backward or
      pass the demo clock.
  (2) Every decision is Approved, Rejected, Escalated, Recorded, or Deferred, and has a
      rationale.
  (3) Every source names at least one SABER activity or outcome, and each one is in the
      Security Implementation Plan.
  (4) Every decision with a condition either has a row under Open conditions or is
      closed by a later decision that cites it, and every open condition names a real
      decision.
  (5) Every CCB decision cited anywhere in the evidence, the wiki, or the SSP narratives
      exists in the log.
  (6) No decision predates the board's charter.

Run from the repository root: python tools/ccb/check.py [path-to-log]
"""
import datetime as dt, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
LOG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WIKI, 'Configuration-Control-Board-Decision-Log.md')
text = open(LOG, encoding='utf-8').read()
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
known = {o['id'] for o in deps['outcomes']} | set(deps['activities'])
charter = open(os.path.join(WIKI, 'Governance-Program-Charter.md'), encoding='utf-8').read()
DECISIONS = {'Approved', 'Rejected', 'Escalated', 'Recorded', 'Deferred'}
ID = re.compile(r'CCB-(\d{4})-(\d{3})')
errors = []

part = lambda h: (re.search(rf'^## {h}\n(.*?)(?=^## |\Z)', text, re.M | re.S) or [None, ''])[1]
rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in part('Decisions').splitlines() if ID.match(l.strip('| '))]
open_rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in part('Open conditions').splitlines() if ID.match(l.strip('| '))]

logged, prev = [], None
for i, r in enumerate(rows, 1):
    did, meeting, item, source, decision, why = r[:6]
    logged.append(did)
    if did != f'CCB-{did[4:8]}-{i:03d}':
        errors.append(f'{did}: out of sequence, expected number {i:03d}')
    day = dt.date.fromisoformat(meeting)
    if prev and day < prev:
        errors.append(f'{did}: meets on {meeting}, before the decision above it')
    if day > clock:
        errors.append(f'{did}: dated after the demo clock')
    prev = day
    if decision not in DECISIONS:
        errors.append(f'{did}: decision {decision!r} is not one of {sorted(DECISIONS)}')
    if not why:
        errors.append(f'{did}: has no rationale')
    cited = re.findall(r'\b[A-Z]{2}-\d+\.\d+(?:\.\d+)?\b', source)
    if not cited:
        errors.append(f'{did}: its source names no SABER activity or outcome')
    for c in cited:
        if c not in known:
            errors.append(f'{did}: source {c} is not in the Security Implementation Plan')
    if '**Condition:**' in why:
        tracked = any(o[0] == did for o in open_rows)
        closed = any(did in later[5] or did in later[2] for later in rows[i:])
        if not (tracked or closed):
            errors.append(f'{did}: its condition is neither open nor closed by a later decision')
for o in open_rows:
    if o[0] not in logged:
        errors.append(f'open condition cites {o[0]}, which is not a decision')

for path in glob.glob(os.path.join(ROOT, 'evidence', '**', '*.md'), recursive=True) + glob.glob(os.path.join(WIKI, '*.md')) + glob.glob(os.path.join(ROOT, 'tools', 'ssp', 'narrative', '*.md')):
    if os.path.abspath(path) == os.path.abspath(LOG):
        continue
    for m in ID.finditer(open(path, encoding='utf-8').read()):
        if m.group(0) not in logged:
            errors.append(f'{os.path.relpath(path, ROOT)} cites {m.group(0)}, which is not in the log')

m = re.search(r'^\| 4\. Configuration Control Board \|[^|]*\| Approved (\d{4}-\d{2}-\d{2})', charter, re.M)
if not m:
    errors.append("the charter's Section 4 is not approved, so the board has no charter")
elif rows and dt.date.fromisoformat(rows[0][1]) < dt.date.fromisoformat(m.group(1)):
    errors.append('the first decision predates the charter')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(rows)} decisions in sequence from {rows[0][1]} to {rows[-1][1]}, {len(open_rows)} open condition(s), every citation resolves')
