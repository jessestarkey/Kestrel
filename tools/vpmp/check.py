"""Check the Vulnerability and Patch Management Plan against its sources. DI-7.1.1 and DI-7.1.2.

The rules, from the DI-7 design and the SABER's DI-7.1 guidance:
  (1) The severity bands cover 0.1 to 10.0 with no gap or overlap.
  (2) Deadlines lengthen as severity falls, and the faster column is never slower than
      the standard one.
  (3) Every section marked "from Phase N" traces to an outcome or activity that starts
      in that phase in the Security Implementation Plan.
  (4) Section 5 points to the risk charter's acceptance-authority table rather than
      restating it, so the two cannot drift apart.
  (5) The exception limits Section 5 states are the ones the container gate's check
      enforces on accepted vulnerabilities.

Run from the repository root: python tools/vpmp/check.py [plan.md]
"""
import importlib.util, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
plan = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tools', 'github', 'wiki', 'Vulnerability-and-Patch-Management-Plan.md'),
            encoding='utf-8').read()
charter = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Risk-Management-Program-Charter.md'), encoding='utf-8').read()
dep = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
phase = {o['id']: o['start'] for o in dep['outcomes']} | {a: m['phase'] for a, m in dep['activities'].items()}
errors = []
SEV = ['Critical', 'High', 'Medium', 'Low']


def section(n):
    return plan.split(f'\n## {n}. ', 1)[1].split('\n## ', 1)[0]


# (1) Severity bands.
bands = {s: (float(lo), float(hi)) for lo, hi, s in re.findall(r'^\| (\d+\.\d) to (\d+\.\d) \| (\w+) \|', section(2), re.M)}
if sorted(bands) != sorted(SEV):
    errors.append(f'prioritization: the score bands must set each of {SEV}, not {sorted(bands)}')
else:
    edges = sorted(bands.values())
    if edges[0][0] != 0.1 or edges[-1][1] != 10.0 or any(round(b[0] - a[1], 1) != 0.1 for a, b in zip(edges, edges[1:])):
        errors.append('prioritization: the score bands must run from 0.1 to 10.0 with no gap or overlap')

# (2) Deadlines.
deadlines = {s: (int(a), int(b)) for s, a, b in re.findall(r'^\| (\w+) \| (\d+) days \| (\d+) days \|', section(1), re.M)}
if [s for s in SEV if s in deadlines] != SEV:
    errors.append('timeframes: the infrastructure table must set a deadline for every severity')
else:
    for col, name in ((0, 'standard'), (1, 'faster')):
        days = [deadlines[s][col] for s in SEV]
        if days != sorted(days):
            errors.append(f'timeframes: the {name} deadlines must lengthen as severity falls, not {days}')
    for s in SEV:
        if deadlines[s][1] > deadlines[s][0]:
            errors.append(f'timeframes: the faster {s} deadline is slower than the standard one')

# (3) Phase markers.
for block in re.split(r'\n(?=## |\*\*)', plan):
    marked = re.search(r'[Ff]rom Phase (\d)', block)
    traced = re.findall(r'`([A-Z]{2}-\d+\.\d+(?:\.\d+)?)`|Traces to ([^*]+)\*', block)
    ids = [i for t in traced for i in ([t[0]] if t[0] else re.findall(r'[A-Z]{2}-\d+\.\d+(?:\.\d+)?', t[1]))]
    if marked and ids and not any(phase.get(i) == int(marked.group(1)) for i in ids):
        errors.append(f"phases: {block.splitlines()[0][:60]!r} is marked Phase {marked.group(1)}, "
                      f"but {', '.join(f'{i} starts in Phase {phase.get(i)}' for i in ids)}")
if 'AI training dependencies, from Phase 2' in plan and phase.get('AI-4.6') != 2:
    errors.append(f"phases: AI training dependencies are marked Phase 2, but AI-4.6 starts in Phase {phase.get('AI-4.6')}")

# (4) Section 5 defers to the charter.
s5 = section(5)
if 'Tolerance-to-Acceptance-Authority Tier Table' not in charter or 'acceptance-authority table' not in s5:
    errors.append("exceptions: Section 5 must point to the risk charter's acceptance-authority table")
if re.search(r'Very Low|approves everything else|approves (Very )?Low', s5):
    errors.append("exceptions: Section 5 restates who approves which risk, which belongs only in the risk charter's table")

# (5) The container gate's limits.
spec = importlib.util.spec_from_file_location('cs', os.path.join(ROOT, 'infra', 'pipeline', 'scripts', 'check_container_scanning.py'))
src = open(spec.origin, encoding='utf-8').read()
m = re.search(r'^MAX_DAYS, REVIEW_DAYS = (\d+), (\d+)', src, re.M)
review = re.search(r'High or Critical exception is reviewed again within (\d+) days', s5)
if not m or not review or int(review.group(1)) != int(m.group(2)):
    errors.append('exceptions: the container gate must enforce the review interval Section 5 sets for a High or Critical exception')
if 'at most a year' not in s5 or (m and int(m.group(1)) != 366):
    errors.append('exceptions: Section 5 and the container gate must both hold an exception to at most a year')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"VPMP: severity bands from 0.1 to 10.0, deadlines for {len(deadlines)} severities in order, phase markers matching the SIP, "
      'acceptance authority left to the risk charter, and exception limits the container gate enforces')
