"""Check the Vulnerability and Patch Management Plan against its sources. DI-7.1.1 and DI-7.1.2.

The rules, from the DI-7 design and the SABER's DI-7.1 guidance:
  (1) Section 2's decision table sets a tier for each of the sixteen combinations of its
      four inputs, and matches infra/vpmp/tiers.yaml, which the tiering job applies.
  (2) Section 1's deadlines match tiers.yaml and lengthen from the first tier to the
      last, and the first tier's forensic triage hands any sign of compromise to the
      Incident Response Plan's investigation, RS-2.2.
  (3) Every section marked "from Phase N" traces to an outcome or activity that starts
      in that phase in the Security Implementation Plan.
  (4) Section 5 points to the risk charter's acceptance-authority table rather than
      restating it, so the two cannot drift apart.
  (5) The exception limits Section 5 states are the ones the container gate's check
      enforces on accepted vulnerabilities.

Run from the repository root: python tools/vpmp/check.py [plan.md]
"""
import importlib.util, itertools, json, os, re, sys
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
plan = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tools', 'github', 'wiki', 'Vulnerability-and-Patch-Management-Plan.md'),
            encoding='utf-8').read()
charter = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Risk-Management-Program-Charter.md'), encoding='utf-8').read()
dep = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
phase = {o['id']: o['start'] for o in dep['outcomes']} | {a: m['phase'] for a, m in dep['activities'].items()}
tiers = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'vpmp', 'tiers.yaml'), encoding='utf-8'))
errors = []


def section(n):
    return plan.split(f'\n## {n}. ', 1)[1].split('\n## ', 1)[0]


# (1) The decision table.
yes = {'Yes': True, 'No': False}
rows = re.findall(r'^\| (Yes|No) \| (Yes|No) \| (Yes|No) \| (Yes|No) \| `([a-z0-9-]+)` \|', section(2), re.M)
table = {tuple(yes[v] for v in r[:4]): r[4] for r in rows}
if len(rows) != 16 or set(table) != set(itertools.product([True, False], repeat=4)):
    errors.append('prioritization: the decision table must set one tier for each of the sixteen combinations')
want = {(r['exposed'], r['kev'], r['automatable'], r['total']): r['tier'] for r in tiers['decision']}
for k in sorted(set(table) & set(want)):
    if table[k] != want[k]:
        errors.append(f'prioritization: the plan places {k} in {table[k]}, but the tiering job places it in {want[k]}')
for tier in set(table.values()) - set(tiers['tiers']):
    errors.append(f'prioritization: {tier} is not a tier Section 1 sets')

# (2) Deadlines and forensic triage.
s1 = section(1)
deadlines = {n: int(d) for n, d in re.findall(r'^\| `([a-z0-9-]+)` \| (\d+) days \|', s1.split('**Infrastructure.**', 1)[-1].split('**A deadline moves', 1)[0], re.M)}
want_days = {n: v['days'] for n, v in tiers['tiers'].items()}
if deadlines != want_days:
    errors.append(f"timeframes: the plan sets {deadlines}, but the tiering job sets {want_days}")
fielded = s1.split('**Fielded application dependencies.**', 1)[-1].split('**AI training dependencies', 1)[0]
fielded_days = {n: int(d) for n, d in re.findall(r'^\| `([a-z0-9-]+)` \| (\d+) days', fielded, re.M)}
if fielded_days != want_days:
    errors.append(f"timeframes: the plan sets {fielded_days} for fielded application dependencies, but the tiering job sets {want_days}")
if 'met when the rebuilt release is running' not in fielded:
    errors.append('timeframes: a fielded dependency deadline must be met only when the rebuilt release is running')
if list(deadlines.values()) != sorted(deadlines.values()):
    errors.append('timeframes: deadlines must lengthen from the first tier to the last')
triage = [n for n, v in tiers['tiers'].items() if v.get('forensic_triage')]
if not triage or '**Forensic triage.**' not in s1 or '`RS-2.2`' not in s1 or f'`{triage[0]}` finding' not in s1:
    errors.append('timeframes: the triage tier must set forensic triage and hand any sign of compromise to RS-2.2')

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
print(f"VPMP: {len(rows)} input combinations and {len(deadlines)} tier deadlines matching the tiering job, forensic triage handed to RS-2.2, phase markers matching the SIP, "
      'acceptance authority left to the risk charter, and exception limits the container gate enforces')
