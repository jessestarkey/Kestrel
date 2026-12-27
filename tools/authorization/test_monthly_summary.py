"""Prove monthly_summary.py drafts what condition C5 asks for and rejects a broken filing.

The draft must name every condition and state the test traffic standing. Each case copies
the filed summaries into a temporary folder, breaks one, and expects the check to name
the rule. Clocks are built from the filed months, never from today.
Run from the repository root: python tools/authorization/test_monthly_summary.py
"""
import datetime as dt, glob, json, os, shutil, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import monthly_summary as M  # noqa: E402

failed = []
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
iatt = yaml.safe_load(open(os.path.join(HERE, 'iatt.yaml'), encoding='utf-8'))
draft = M.summary('2030-01')
# The January draft names every condition in force at January's end, and none an AO
# decision set later.
jan_last = M.month('2030-01')[1]
in_force = {c['id'] for c in M.iatt_as_of(iatt, jan_last)['conditions']}
for c in iatt['conditions']:
    if (f"| {c['id']} | " in draft) != (c['id'] in in_force):
        failed.append(f"the draft {'leaves out' if c['id'] in in_force else 'names'} condition {c['id']}")
if not {'C1', 'C10'} <= in_force or 'C11' in in_force:
    failed.append('the conditions in force at January\'s end are not C1 to C10')
for section in ('## Metrics Against Thresholds', '## Open POA&M Items by Severity', '## Accepted Risks', '## Test Traffic', M.DRAFT):
    if section not in draft:
        failed.append(f'the draft leaves out {section}')
# A draft made late reads the records as they stood at the month's end. Where a record
# entered late still moves a figure, the summary as sent stays and a correction is filed
# beside it, so the January draft made now carries the filed January figures, or January
# has its correction.
def figures(text):
    text = text.replace('\r\n', '\n')
    return ' '.join(text[text.index('## Metrics Against Thresholds'):text.index('## Conditions')].split())


jan = open(os.path.join(ROOT, 'evidence', 'RK', 'RK-1', 'RK-1.8', 'RK-1.8.2', 'summary-2030-01.md'), encoding='utf-8').read()
if figures(draft) != figures(jan) and not os.path.exists(os.path.join(ROOT, 'evidence', 'RK', 'RK-1', 'RK-1.8', 'RK-1.8.2', 'summary-2030-01-correction.md')):
    failed.append('the January draft no longer carries the figures the filed January summary does, and no correction is filed')
if M.month('2030-12') != (dt.date(2030, 12, 1), dt.date(2030, 12, 31)):
    failed.append('December ends on the wrong day')

filed = sorted(glob.glob(os.path.join(ROOT, 'evidence', 'RK', 'RK-1', 'RK-1.8', 'RK-1.8.2', 'summary-*.md')))
sent = [p for p in filed if not p.endswith('-correction.md')]
latest = M.month(os.path.basename(sent[-1])[8:15])[1]
errs, _ = M.check(os.path.join(ROOT, 'evidence'), max(clock, latest))
if errs:
    failed.append(f'the filed summaries: {errs}')


def case(name, change, at, rule):
    tmp = tempfile.mkdtemp()
    try:
        folder = os.path.join(tmp, 'RK', 'RK-1', 'RK-1.8', 'RK-1.8.2')
        os.makedirs(folder)
        for p in filed:
            shutil.copy(p, folder)
        change(folder)
        errs, _ = M.check(tmp, at)
        ok = any(e.startswith(rule) for e in errs)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"{'rejected' if ok else 'NOT REJECTED AS EXPECTED'}: {name}")
    if not ok:
        failed.append(name)


def edit(old, new, name='summary-2030-01.md'):
    def go(folder):
        p = os.path.join(folder, name)
        t = open(p, encoding='utf-8').read()
        assert old in t, old
        open(p, 'w', encoding='utf-8').write(t.replace(old, new, 1))
    return go


def drop(folder):
    os.remove(os.path.join(folder, 'summary-2030-01.md'))


after = latest + dt.timedelta(days=40)
case('a month ended with no summary filed', lambda f: None, after, '(a)')
case('the first month left unfiled', drop, latest, '(a)')
case('a summary filed after its month', edit('| Filed | 2030-01-31', '| Filed | 2030-02-03'), dt.date(2030, 2, 3), '(b)')
case('a summary filed after the clock', lambda f: None, dt.date(2030, 1, 30), '(b)')
case('a summary that names no eMASS record', edit('| eMASS record | KESTREL', '| eMASS record |  KESTREL'), latest, '(b)')
case('a summary still carrying the draft determination', edit('This is the first summary', M.DRAFT + '\n\nThis is the first summary'), latest, '(b)')
case('a summary that does not name its month', edit('| Month | 2030-01,', '| Month | January,'), latest, '(b)')
# Each correction case breaks a copy of the January correction, or adds a file of its own.
FIX = 'summary-2030-01-correction.md'


def write_fix(name, text):
    def go(folder):
        open(os.path.join(folder, name), 'w', encoding='utf-8').write(text)
    return go


fix_text = open(os.path.join(ROOT, 'evidence', 'RK', 'RK-1', 'RK-1.8', 'RK-1.8.2', FIX), encoding='utf-8').read().replace('\r\n', '\n')
case('a correction filed before the summary it corrects', write_fix(FIX, fix_text.replace('| Filed | 2030-05-31', '| Filed | 2030-01-15')), latest, '(c)')
case('a correction filed after the clock', write_fix(FIX, fix_text), dt.date(2030, 3, 1), '(c)')
case('a correction that does not link its summary', write_fix(FIX, fix_text.replace('(summary-2030-01.md)', '(summary.md)')), latest, '(c)')
case('a correction for a month with no summary filed', write_fix('summary-2030-12-correction.md', fix_text.replace('| Month | 2030-01,', '| Month | 2030-12,')), latest, '(c)')
case('a correction that lists nothing wrong', write_fix(FIX, fix_text.split('| Section |')[0] + '## Effect on the Determination\n\nNone.\n'), latest, '(c)')
case('a correction that names no eMASS record', write_fix(FIX, fix_text.replace('| eMASS record | KESTREL', '| eMASS record |  KESTREL')), latest, '(c)')
case('a correction filed under another name', write_fix('summary-2030-01-fix.md', fix_text), latest, '(c)')
if failed:
    sys.exit(f'{len(failed)} expectations failed: {failed}')
print(f'the draft covers {len(iatt["conditions"])} conditions, a late January draft matches the filed one or January has its correction, '
      'the filed summaries and corrections pass, and 14 broken filings are rejected')
