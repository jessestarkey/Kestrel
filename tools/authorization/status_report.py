"""Draft the quarterly authorization status report to the AO. GV-5.10.3.

The ISSM runs this at each quarter's end and finishes the draft with a determination.
It gathers what the report must cover from the program's own records, so no figure is
typed by hand:
  (1) The authorization's standing, with any extension and lapse, from tools/authorization/iatt.yaml.
  (2) Each condition, with the POA&M item it rests on, from tools/poam/poam.yaml.
  (3) Each change assessed since the last report, from the Security Impact Analysis
      records whose reporting row is still Pending, and the trigger it met, if any.
  (4) The dated triggers that fall within the next year, from triggers.yaml.
  (5) The controls whose status moved in the quarter, from the evidence records filed.
The Ongoing Authorization wiki page sets the procedure.

Run from the repository root: python tools/authorization/status_report.py 2028-Q1 [--out FILE]
"""
import datetime as dt, glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')


def day(v):
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def quarter(cycle):
    m = re.fullmatch(r'(\d{4})-Q([1-4])', cycle)
    if not m:
        sys.exit('The cycle is a quarter, such as 2028-Q1')
    y, q = int(m.group(1)), int(m.group(2))
    start = dt.date(y, 3 * q - 2, 1)
    end = (dt.date(y + (q == 4), (3 * q) % 12 + 1, 1) - dt.timedelta(days=1))
    return start, end


def sia_records(end):
    out = []
    for path in sorted(glob.glob(os.path.join(WIKI, 'SIA-*.md'))):
        t = open(path, encoding='utf-8').read()
        rid = re.search(r'\| SIA Record ID \| (\S+) \|', t).group(1)
        opened = day(re.search(r'\| Date Opened \| (\d{4}-\d{2}-\d{2}) \|', t).group(1))
        row = re.search(r'\| Reported in Periodic Authorization Status Reporting[^|]*\|[^|]*\| ([^|]+) \|', t)
        if opened > end or not row or row.group(1).strip() != 'Pending':
            continue
        title = re.search(r'^# (SIA-\S+): (.+)$', t, re.M).group(2)
        sig = re.search(r'\*\*Significant:\*\* (\w+)', t).group(1).rstrip('.')
        out.append((rid, title, opened, sig))
    return out


def moved_controls(start, end):
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, 'evidence', '*', '*', '*', '*', 'README.md'))):
        t = open(path, encoding='utf-8').read()
        m = re.search(r'\| As of \| (\d{4}-\d{2}-\d{2})', t)
        c = re.search(r'\| Controls supported \| ([^|]+) \|', t)
        if m and c and start <= day(m.group(1)) <= end:
            out.append((os.path.basename(os.path.dirname(path)), c.group(1).strip()))
    return out


def report(cycle):
    start, end = quarter(cycle)
    iatt = yaml.safe_load(open(os.path.join(HERE, 'iatt.yaml'), encoding='utf-8'))
    trig = yaml.safe_load(open(os.path.join(HERE, 'triggers.yaml'), encoding='utf-8'))
    poam = {i['id']: i for i in yaml.safe_load(open(os.path.join(ROOT, 'tools', 'poam', 'poam.yaml'), encoding='utf-8'))['items']}
    d = iatt['decision']
    L = [f'# GV-5.10.3 Cycle {cycle}: Authorization Status Report', '',
         f'Draft built from the program\'s records for {start} to {end}. The ISSM adds the determination before it goes to the AO.', '',
         '## Authorization Standing', '',
         f"The {d['type'].lower()} was granted on {d['granted']} and ends on {d['ends']}, at the ATO decision. "
         f"At the quarter's end, {(day(d['ends']) - end).days} days remain."
         + ''.join(f" {e['id']} extended it on {e['determined']}, from {e['from_end']} to {e['to_end']}."
                   for e in iatt.get('extended_by') or [] if day(e['determined']) <= end)
         + ''.join(f" The record holds a lapse from {x['from']} to {x['to']}, ratified by {x['ratified_by']}."
                   for x in iatt.get('lapses') or [] if day(x['ratified']) <= end), '',
         '## Conditions', '',
         '| Condition | Owner | Due | POA&M item | Item status | Next milestone | Standing |', '|---|---|---|---|---|---|---|']
    for c in iatt['conditions']:
        item = poam.get(c.get('poam'))
        nxt = next((m for m in item['milestones'] if not m.get('done')), None) if item else None
        if c['status'] == 'Closed':
            standing = f"Closed {c.get('closed')}"
        elif day(c['due']) < end:
            standing = 'Past due'
        elif item and day(item['scheduled_completion']) > day(c['due']):
            standing = 'Item finishes after the condition is due'
        else:
            standing = 'On track'
        L.append(f"| {c['id']}: {c['condition']} | {c['owner']} | {c['due']} | {c.get('poam') or 'None'} | "
                 f"{item['status'] if item else 'Not applicable'} | {nxt['action'] + ', ' + str(nxt['due']) if nxt else 'None'} | {standing} |")
    L += ['', '## Changes Assessed Against the Trigger Criteria', '']
    recs = sia_records(end)
    if recs:
        L += ['| Record | Change | Opened | Significant |', '|---|---|---|---|']
        L += [f'| {r} | {t} | {o} | {s} |' for r, t, o, s in recs]
    else:
        L.append('No Security Impact Analysis record awaits this report.')
    L += ['', '## Dated Triggers Ahead', '', '| Trigger | Due | Response |', '|---|---|---|']
    for c in trig['criteria']:
        if c.get('due') and end < day(c['due']) <= end.replace(year=end.year + 1):
            L.append(f"| {c['text']} | {c['due']} | {c['response']} |")
    L += ['', '## Controls Whose Status Moved', '']
    moved = moved_controls(start, end)
    if moved:
        L += ['| Activity | Controls supported |', '|---|---|'] + [f'| {a} | {c} |' for a, c in moved]
    else:
        L.append('No evidence record was filed in the quarter.')
    L += ['', '## Determination', '', 'Written by the ISSM.']
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    text = report(sys.argv[1])
    if '--out' in sys.argv:
        open(sys.argv[sys.argv.index('--out') + 1], 'w', encoding='utf-8', newline='\n').write(text)
    else:
        sys.stdout.write(text)
