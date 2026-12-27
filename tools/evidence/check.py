"""Check the evidence records against the board, the SADD, and the retention schedule. CO-1.3.1 and CO-1.3.2.

The rules, from the CO-1.3 design and the SABER's CO-1.3 guidance:
  (1) Every Done activity has a record, and every record names a SIP activity.
  (2) Each record's status, date, and issue agree with the board and the demo clock.
  (3) Each control a record supports is one its outcome claims in the SADD, so the
      SCTM never lists a record as evidence for a control its outcome does not carry. The
      one exception is a control the SCTM names an outcome to hold until the SADD's next
      revision (HELD_BY in tools/sctm/dispositions.py), which the records it names may
      support (SAR-2030-007, CRI-2030-014-F04).
  (4) Each cycle record names a closed cycle issue and a date on or before the clock.
  (5) The retention schedule sets its floor from the longest fixed period, cites a NARA
      authority for each class, and matches the evidence repository's locked period.
  (6) Each activity folder sits under its own outcome, capability, and focus area folders
      (evidence/RK/RK-1/RK-1.5/RK-1.5.3), and no other folder or file sits at those levels.

With --manifest it prints, instead, the tags the filing job writes beside each record in
the evidence repository: activity, outcome, controls, date, and assessment cycle.

Run from the repository root: python tools/evidence/check.py [evidence-dir] [--manifest]
"""
import datetime, glob, json, os, re, sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
EVIDENCE = args[0] if args else os.path.join(ROOT, 'evidence')
SCHEDULE = args[1] if len(args) > 1 else os.path.join(ROOT, 'infra', 'policy', 'evidence-retention.yaml')
TFVARS = os.path.join(ROOT, 'infra', 'landing-zone', 'evidence', 'kestrel.auto.tfvars')


def load(*p):
    return json.load(open(os.path.join(ROOT, *p), encoding='utf-8'))


board = load('tools', 'ssp', 'status.json')['status']
clock = load('tools', 'clock.json')['as_of']
activities = load('docs', '04-sip', 'dependencies.json')['activities']
issues = {}
for f in glob.glob(os.path.join(ROOT, 'tools', 'github', 'state', '[A-Z][A-Z].json')):
    issues |= {k: v['number'] for k, v in json.load(open(f, encoding='utf-8'))['issues'].items()}
cycles = load('tools', 'github', 'state', 'recurring.json')
claims = {}
for line in open(os.path.join(ROOT, 'docs', '03-sadd', 'control-coverage.md'), encoding='utf-8'):
    m = re.match(r'\| ([A-Z]{2}-\d+(?:\(\d+\))?) \| (?:Full|Partial) \| ([^|]+) \|', line)
    if m:
        claims[m[1]] = {o.strip() for o in m[2].split(',')}
sys.path.insert(0, os.path.join(ROOT, 'tools', 'sctm'))
from dispositions import HELD_BY  # noqa: E402
conmon = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Continuous-Monitoring-Plan.md'), encoding='utf-8').read()
ato = re.search(r'first cycle starts after the ATO decision on (\d{4}-\d{2}-\d{2})', conmon).group(1)
errors = []


def field(text, name):
    m = re.search(rf'^\| {name} \| (.+?) \|$', text, re.M)
    return m.group(1) if m else None


def cycle(date):
    """The assessment cycle a date falls in, from the ConMon plan."""
    if date <= ato:
        return 'ATO assessment'
    years = (datetime.date.fromisoformat(date) - datetime.date.fromisoformat(ato)).days // 365
    return f'Cycle {years // 3 + 1}, year {years % 3 + 1}'


manifest = []
records = {os.path.basename(os.path.dirname(p)): p for p in glob.glob(os.path.join(EVIDENCE, '*', '*', '*', '*', 'README.md'))}

# (1) Records against the board.
for a in sorted(activities):
    if board.get(a) == 'Done' and a not in records:
        errors.append(f'{a}: Done on the board, with no evidence record')
for a in sorted(records):
    if a not in activities:
        errors.append(f'{a}: a record for no SIP activity')

for a, path in sorted(records.items()):
    text = open(path, encoding='utf-8').read()
    # (2) Status, date, and issue.
    status, as_of, issue = field(text, 'Status'), field(text, 'As of'), field(text, 'Issue')
    if status != board.get(a):
        errors.append(f'{a}: the record says {status}, and the board says {board.get(a)}')
    date = re.match(r'(\d{4}-\d{2}-\d{2})', as_of or '')
    if not date or date.group(1) > clock:
        errors.append(f'{a}: the record must carry a date on or before the demo clock, {clock}')
    number = re.search(r'issues/(\d+)\)', issue or '')
    if not number or int(number.group(1)) != issues.get(a):
        errors.append(f'{a}: the record must link its board issue, #{issues.get(a)}')
    # (3) Controls the outcome claims.
    outcome = '.'.join(a.split('.')[:2])
    supported = field(text, 'Controls supported') or ''
    controls = [] if supported.startswith('None') else re.findall(r'\b[A-Z]{2}-\d+(?:\(\d+\))?', supported)
    for c in controls:
        held = c in HELD_BY and HELD_BY[c][0] == outcome and a in HELD_BY[c][1]
        if outcome not in claims.get(c, set()) and not held:
            errors.append(f'{a}: supports {c}, which {outcome} does not claim in the SADD')
    if date:
        manifest.append({'record': os.path.relpath(path, ROOT if EVIDENCE.startswith(ROOT) else EVIDENCE).replace(os.sep, '/'),
                         'activity': a, 'outcome': outcome, 'controls': controls, 'date': date.group(1), 'cycle': cycle(date.group(1))})
    # (4) Cycle records beside it.
    for c in sorted(glob.glob(os.path.join(os.path.dirname(path), '*.md'))):
        ctext = open(c, encoding='utf-8').read()
        name = os.path.basename(c)[:-3]
        # An outside party's delivery is filed as delivered and is never a cycle record, even
        # when one of its tables is headed Cycle.
        if name == 'README' or name.startswith('delivery-') or not field(ctext, 'Cycle'):
            continue
        key, done = f'{a}@{name}', re.match(r'(\d{4}-\d{2}-\d{2})', field(ctext, 'Performed') or '')
        number = re.search(r'issues/(\d+)\)', field(ctext, 'Issue') or '')
        if key not in cycles or not cycles[key].get('closed') or not number or int(number.group(1)) != cycles[key]['number']:
            errors.append(f'{key}: the cycle record must link its closed cycle issue')
        if not done or done.group(1) > clock:
            errors.append(f'{key}: the cycle record must carry a date on or before the demo clock, {clock}')
        elif date:
            manifest.append({'record': f'{manifest[-1]["record"].rsplit("/", 1)[0]}/{name}.md', 'activity': a, 'outcome': outcome,
                             'controls': controls, 'date': done.group(1), 'cycle': cycle(done.group(1))})

# (5) The retention schedule and the repository's locked period.
schedule = yaml.safe_load(open(SCHEDULE, encoding='utf-8'))
longest = max(c['years_after_event'] for c in schedule['classes']) * 365
if schedule['floor_days'] != longest:
    errors.append(f"retention: the floor is {schedule['floor_days']} days, and the longest fixed period is {longest}")
for c in schedule['classes']:
    if not re.search(r'GRS \d+\.\d+ item \d{3}\b.*DAA-GRS-\d{4}-\d{4}-\d{4}', c.get('source', '')):
        errors.append(f"retention: {c['name']} must cite its GRS item and disposition authority")
locked = re.search(r'^immutability_period_in_days\s*=\s*(\d+)', open(TFVARS, encoding='utf-8').read(), re.M)
if not locked or int(locked.group(1)) != schedule['floor_days']:
    errors.append(f"retention: the evidence repository must lock artifacts for the schedule's floor, {schedule['floor_days']} days")

# (6) Placement. Each level holds only the folders of the level below it, named with full IDs.
LEVEL = ('focus area', 'capability', 'outcome', 'activity')


def placed(base, depth=0, parent=None):
    out = []
    for name in sorted(os.listdir(base)):
        path = os.path.join(base, name)
        if depth == 0 and name == 'README.md':
            continue
        want = r'[A-Z]{2}' if depth == 0 else (rf'{re.escape(parent)}-\d+' if depth == 1 else rf'{re.escape(parent)}\.\d+')
        rel = os.path.relpath(path, EVIDENCE).replace(os.sep, '/')
        if not os.path.isdir(path) or not re.fullmatch(want, name):
            out.append(f'evidence/{rel}: not a {LEVEL[depth]} folder of its parent')
        elif depth < 3:
            out += placed(path, depth + 1, name)
    return out


errors += placed(EVIDENCE)

if errors:
    print('\n'.join(errors))
    sys.exit(1)
if '--manifest' in sys.argv:
    print(json.dumps(manifest, indent=1))
    sys.exit(0)
print(f'Evidence: {len(records)} records agree with the board, the clock, and the SADD claims, '
      f"{len(manifest) - len(records)} cycle records name closed cycles, and the repository locks artifacts for the {schedule['floor_days']}-day floor")
