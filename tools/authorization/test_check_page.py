"""Prove check_page.py rejects an Interim Authorization to Test page that drifts from its record.

Each case edits a copy of the wiki page, runs the check on a record and the copy, and
expects the check to name the broken rule. Each case finds its row by the condition's ID
and the table it sits in, so a new date in the record does not stale it. The committed
page must pass on the committed record. Since the ATO decision of 2030-08-30 closed every
condition, the cases edit the record and page as they stood on 2030-08-29, kept under
fixtures/, so the rules for open conditions and planned steps still have rows to test.
Run from the repository root: python tools/authorization/test_check_page.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
COMMITTED = os.path.join(HERE, 'iatt.yaml')
COMMITTED_PAGE = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Interim-Authorization-to-Test.md'), encoding='utf-8').read()
RECORD = os.path.join(HERE, 'fixtures', 'iatt-2030-08-29.yaml')
PAGE = open(os.path.join(HERE, 'fixtures', 'interim-authorization-page-2030-08-29.md'), encoding='utf-8').read()
CONDS = '| ID | Condition | Owner | Due | POA&M item | Status |'
STEPS = '| Condition | Step | Owner | Due | Done |'


def table(page, header):
    """The line indexes of a table's body rows."""
    lines = page.split('\n')
    start = lines.index(header) + 2
    end = start
    while end < len(lines) and lines[end].startswith('|'):
        end += 1
    return lines, range(start, end)


def cell(header, cid, n, change, nth=0):
    """Change cell n of the nth row for this condition in the table under header."""
    def f(page):
        lines, body = table(page, header)
        i = [i for i in body if lines[i].startswith(f'| {cid} |')][nth]
        cells = lines[i].strip().strip('|').split(' | ')
        cells[n] = change(cells[n].strip())
        lines[i] = '| ' + ' | '.join(c.strip() for c in cells) + ' |'
        return '\n'.join(lines)
    return f


def drop(header, cid, nth=0):
    def f(page):
        lines, body = table(page, header)
        i = [i for i in body if lines[i].startswith(f'| {cid} |')][nth]
        return '\n'.join(lines[:i] + lines[i + 1:])
    return f


def add(header, row):
    def f(page):
        lines, body = table(page, header)
        return '\n'.join(lines[:body.stop] + [row] + lines[body.stop:])
    return f


def ends(page):
    return page.replace('| Ends | 2030-', '| Ends | 2029-', 1)


# Each case: the edit to the page, and what the check must say, or None for a page that passes.
CASES = {
    'a closed condition given in short passes': (cell(CONDS, 'C1', 1, lambda t: 'Give the CSSP\'s VDI pool its own subnet'), None),
    'an Ends row that differs from the record': (ends, '(1)'),
    'a condition with no row': (drop(CONDS, 'C13'), '(2) C13: no row'),
    'a row with no condition in the record': (add(CONDS, '| C99 | A condition | Security Team | 2030-07-31 | None | Open |'), '(2) C99'),
    'an open condition reworded': (cell(CONDS, 'C13', 1, lambda t: t.replace('names the cause', 'gives the cause')), '(3) C13'),
    'an owner the record does not name': (cell(CONDS, 'C13', 2, lambda t: 'Ruth Castellanos, chief engineer'), '(4) C13'),
    'a due date that differs from the record': (cell(CONDS, 'C13', 3, lambda t: '2099-01-01'), '(5) C13'),
    'a POA&M cell that drops the item': (cell(CONDS, 'C2', 4, lambda t: 'None'), '(6) C2'),
    'a watch shown as no item': (cell(CONDS, 'C15', 4, lambda t: 'None'), '(6) C15'),
    'a closed condition shown open': (cell(CONDS, 'C18', 5, lambda t: 'Open'), '(7) C18'),
    'an open condition shown closed': (cell(CONDS, 'C13', 5, lambda t: 'Closed on 2030-06-01'), '(7) C13'),
    'a step left off the table': (drop(STEPS, 'C15'), '(8) the planned steps table'),
    'a step with another owner': (cell(STEPS, 'C13', 2, lambda t: 'Platform Team'), '(8) C13'),
    'an open step shown done': (cell(STEPS, 'C4', 4, lambda t: '2030-06-01', 2), '(8) C4'),
    'a done step shown open': (cell(STEPS, 'C4', 4, lambda t: 'Open'), '(8) C4'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'page.md')

    def run(page, record=RECORD):
        open(path, 'w', encoding='utf-8').write(page)
        return subprocess.run([sys.executable, os.path.join(HERE, 'check_page.py'), record, path], capture_output=True, text=True)

    for label, page, record in (('the committed page', COMMITTED_PAGE, COMMITTED), ('the page of 2030-08-29', PAGE, RECORD)):
        r = run(page, record)
        if r.returncode:
            failed.append(label)
            print(f'REJECTED: {label}\n{r.stdout}')
    for name, (edit, says) in CASES.items():
        page = edit(PAGE)
        assert page != PAGE, f'{name}: the case no longer changes the page'
        r = run(page)
        ok = r.returncode == 0 if says is None else r.returncode != 0 and says in r.stdout
        if not ok:
            failed.append(name)
            print(r.stdout)
        print(f"{'ok' if ok else 'NOT AS EXPECTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} cases failed: {failed}')
print(f'the committed page passes and {len(CASES)} edited pages behave as expected')
