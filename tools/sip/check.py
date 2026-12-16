"""Check that the Security Implementation Plan is approved and current. GV-5.2.1 to GV-5.2.3.

The rules:
  (1) Document Control's version is the version history's last row, the history's dates
      never run backwards, and none is after the demo clock.
  (2) The plan is built on the SADD version in force, as the SADD's own Document Control
      gives it.
  (3) The approving authority is the program manager. Once approved, the Approval section
      names the program manager in the appointment register, and its date is the date of
      the history row that records the approval.
  (4) Every record carries its story's status from the board snapshot, so the plan shows
      what teams are working to. A stale record means the plan was not rebuilt after the
      snapshot.
  (5) The plan is reviewed quarterly.

Run from the repository root: python tools/sip/check.py [docs/04-sip]
"""
import datetime as dt, glob, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DOCS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'docs', '04-sip')
index = open(os.path.join(DOCS, 'index.md'), encoding='utf-8').read()
sadd = open(os.path.join(ROOT, 'docs', '03-sadd', 'index.md'), encoding='utf-8').read()
board = json.load(open(os.path.join(ROOT, 'tools', 'ssp', 'status.json'), encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
pm = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'appointments', 'register.yaml'), encoding='utf-8'))['officials']['program manager']
STATUS = {'Backlog': 'Not Started', 'Ready': 'Not Started', 'In Progress': 'In Progress', 'Blocked': 'Blocked',
          'Done': 'Delivered', 'Closed': 'Delivered'}
errors = []


def field(text, name):
    m = re.search(rf'^\| {re.escape(name)} \| ([^|]+) \|', text, re.M)
    return m.group(1).strip() if m else None


# (1) Version and history.
history = re.findall(r'^\| ([0-9][0-9.]*|NEXT) \| ([^|]+) \| [^|]+ \| ([^|]+) \|$', index, re.M)
version = field(index, 'SIP Version')
if not history or history[-1][0] != version:
    errors.append(f'Document Control gives version {version}, but the history ends at {history[-1][0] if history else "nothing"}')
dates = []
for v, d, _ in history:
    try:
        dates.append(dt.date.fromisoformat(d.strip()))
    except ValueError:
        errors.append(f'version {v}: {d.strip()} is not a date')
if dates != sorted(dates) or (dates and dates[-1] > clock):
    errors.append('the version history\'s dates must run forward and stop at the clock')

# (2) The SADD in force.
sadd_v = field(sadd, 'SADD Version')
src = field(index, 'Source SADD Version') or ''
if not sadd_v or not src.startswith(sadd_v + ','):
    errors.append(f'the plan is built on SADD {src.split(",")[0]}, but the SADD in force is {sadd_v}')

# (3) Approval.
if not (field(index, 'Approving Authority') or '').startswith('KESTREL program manager'):
    errors.append('the approving authority must be the program manager, who commits the staff, contracts, and budget')
appr = index.split('## Approval', 1)[-1].split('\n---', 1)[0]
approvals = [(v, d.strip()) for v, d, desc in history if desc.strip().startswith('Approved by the program manager')]
when = re.search(r'^\*\*Approval Date:\*\* (\S+?)\.?$', appr, re.M)
if approvals:
    if pm not in appr.split('**Reviewed By:**')[0] or 'program manager' not in appr:
        errors.append(f'the Approval section must name the program manager, {pm}')
    if not when or when.group(1) != approvals[-1][1]:
        errors.append(f'the approval date must be the date of version {approvals[-1][0]}, which records the approval')
elif not when or when.group(1) != 'Pending':
    errors.append('no history row records the program manager\'s approval, so the approval date must be Pending')

# (4) Record status.
checked = 0
for path in sorted(glob.glob(os.path.join(DOCS, '[01][0-9]-*.md'))):
    for oid, shown in re.findall(r'^### ([A-Z]{2}-\d+\.\d+): .*?\n(?:.*\n)*?\*\*Status:\*\* (.+)$', open(path, encoding='utf-8').read(), re.M):
        checked += 1
        want = STATUS.get(board['status'].get(oid), 'Not Started')
        if shown.strip() != want:
            errors.append(f'{oid}: the plan shows {shown.strip()}, but its story is {board["status"].get(oid)}. Rebuild with python tools/sip/build.py')
if not checked:
    errors.append('no record carries a status')
if board['taken'] not in index:
    errors.append(f'the plan does not cite the board snapshot of {board["taken"]}')

# (5) Cadence.
review = index.split('## Periodic Review and Revision', 1)[-1]
if not re.search(r'^\*\*Review Cadence:\*\* quarterly', review, re.M | re.I):
    errors.append('the plan must be reviewed quarterly')

if errors:
    print('\n'.join(errors[:40]) + (f'\n... and {len(errors) - 40} more' if len(errors) > 40 else ''))
    sys.exit(1)
print(f'SIP {version}: built on SADD {sadd_v}, approved by the program manager on {approvals[-1][1] if approvals else "nothing yet"}, '
      f'{checked} records carrying the board status of {board["taken"]}')
