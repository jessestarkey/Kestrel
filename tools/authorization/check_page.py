"""Check the Interim Authorization to Test wiki page against its record. GV-5.7.3, POAM-2030-025.

The page is written by hand, since the AO and inspectors read it first and its prose
explains each decision. Its tables restate the record, so they can drift from it, as the
conditions table did before CRI-2030-014-F05. The rules:
  (1) The Ends row begins with the record's end date.
  (2) The conditions table has one row for each condition in the record, and no other.
  (3) An open condition's row gives the condition word for word. A closed condition may
      be shortened, since its text no longer governs.
  (4) Each row names the record's owner, or its named owner where the record has one.
  (5) The Due cell begins with the condition's due date, or its interim date where it has
      one, and names the due date.
  (6) The POA&M cell names the condition's item, or reads Watches for a watch, or None.
  (7) The Status cell begins with the record's status, and a closed condition's names
      its closing date.
  (8) The planned steps table lists every step of every open condition, in the record's
      order, with its action, owner, and due date, and no other step. A done step's Done
      cell begins with its date, and an open step's reads Open.

Run from the repository root: python tools/authorization/check_page.py [iatt.yaml [page.md]]
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:]
rec = yaml.safe_load(open(args[0] if args else os.path.join(HERE, 'iatt.yaml'), encoding='utf-8'))
page = open(args[1] if len(args) > 1 else os.path.join(ROOT, 'tools', 'github', 'wiki', 'Interim-Authorization-to-Test.md'),
            encoding='utf-8').read().replace('\r\n', '\n')
errors = []


def rows(header):
    """The body rows of the table whose header row starts with this text, as lists of cells."""
    lines = page.split('\n')
    start = next((i for i, l in enumerate(lines) if l.startswith(header)), None)
    if start is None:
        errors.append(f'the page has no table headed {header!r}')
        return []
    out = []
    for l in lines[start + 2:]:
        if not l.startswith('|'):
            break
        out.append([c.strip() for c in l.strip().strip('|').split(' | ')])
    return out


# (1)
ends = re.search(r'^\| Ends \| (.+) \|$', page, re.M)
if not ends or not ends.group(1).startswith(str(rec['decision']['ends'])):
    errors.append(f"(1) the Ends row must begin with the record's end date, {rec['decision']['ends']}")

# (2) to (7)
table = {r[0]: r for r in rows('| ID | Condition | Owner | Due | POA&M item | Status |')}
conds = {c['id']: c for c in rec['conditions']}
for cid in sorted(set(table) - set(conds)):
    errors.append(f'(2) {cid}: a row on the page with no condition in the record')
for cid, c in conds.items():
    r = table.get(cid)
    if not r:
        errors.append(f'(2) {cid}: no row on the page')
        continue
    if len(r) != 6:
        errors.append(f'(2) {cid}: the row needs six cells')
        continue
    _, text, owner, due, item, status = r
    if c['status'] == 'Open' and text != c['condition']:
        errors.append(f'(3) {cid}: the page does not give the open condition as the record states it')
    if (c.get('named') or c['owner']) not in owner:
        errors.append(f"(4) {cid}: the owner must name {c.get('named') or c['owner']}")
    first = str(c.get('interim_due') or c['due'])
    if not due.startswith(first) or str(c['due']) not in due:
        errors.append(f"(5) {cid}: the Due cell must begin with {first} and name {c['due']}")
    want = c['poam'] if c.get('poam') else 'Watches' if c.get('watch') else 'None'
    if not item.startswith(want):
        errors.append(f'(6) {cid}: the POA&M cell must begin with {want}')
    if not status.startswith(c['status']) or (c['status'] == 'Closed' and str(c.get('closed')) not in status):
        errors.append(f"(7) {cid}: the Status cell must begin with {c['status']}" + (f" and name {c.get('closed')}" if c['status'] == 'Closed' else ''))

# (8)
want = [(c['id'], s) for c in rec['conditions'] if c['status'] == 'Open' for s in c.get('plan') or []]
have = rows('| Condition | Step | Owner | Due | Done |')
if [h[:2] for h in have] != [[cid, s['action']] for cid, s in want]:
    errors.append('(8) the planned steps table must list each open condition\'s steps, in the record\'s order, and no other')
for h, (cid, s) in zip(have, want):
    if len(h) != 5 or h[2] != s['owner'] or h[3] != str(s['due']):
        errors.append(f"(8) {cid}: the step due {s['due']} must give its owner and due date as the record does")
    elif s.get('status') == 'done' and not h[4].startswith(str(s.get('done'))):
        errors.append(f"(8) {cid}: the step due {s['due']} is done, so its Done cell must begin with {s.get('done')}")
    elif s.get('status') == 'open' and h[4] != 'Open':
        errors.append(f"(8) {cid}: the step due {s['due']} is open, so its Done cell must read Open")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Interim Authorization to Test page: {len(conds)} conditions and {len(want)} planned steps of the open conditions, "
      'each as the record states it')
