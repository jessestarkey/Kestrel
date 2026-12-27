"""Hold the risk register, the POA&M, and the SCTM as linked records. RK-1.3.4, under Risk
Register Section 4.

A risk, the remediation that answers it, and the control it bears on are each kept once:
the risk in register.yaml, the remediation in tools/poam/poam.yaml, and the control in the
SCTM. The link between a risk and its POA&M items lives only in the register, so nothing
is synchronized. Every other view is generated from that one link:
  the POA&M page     each item's risk register entry, written by tools/poam/wiki.py
  the OSCAL POA&M    each item's risk register entry as a property, from tools/poam/oscal.py
  this page          each control with an open risk or POA&M item, and its SCTM status
The rules --check holds:
  (1) Every control a risk or an item names is in the SCTM.
  (2) A risk lists every control its linked POA&M items fix, so the register never
      understates what a risk bears on.
  (3) No POA&M item is linked from two open risks, since duplicates merge at intake.
  (4) Every open authorization condition that rests on a POA&M item has an open risk
      linked to that item, since a slip against a condition is a risk beyond the fix.
  (5) A risk still treating whose POA&M items are all complete is re-scored or closed at
      the owner's next update, so one with no update since the last completion fails.
  (6) The control table on the Risk Register page is the one this file writes.

Run from the repository root:
    python tools/risk/links.py            # write the control table on the Risk Register page
    python tools/risk/links.py --check
"""
import collections, datetime as dt, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PAGE = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Risk-Register.md')
START, END = '<!-- risk-controls:start -->', '<!-- risk-controls:end -->'


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def sctm_status(text=None):
    """Each SCTM control's designation and implementation status."""
    text = text if text is not None else open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read()
    out = {}
    for line in text.splitlines():
        cells = [c.strip() for c in re.split(r'(?<!\\)\|', line)]
        if len(cells) > 5 and re.fullmatch(r'[A-Z]{2}-\d+(\(\d+\))?', cells[1]):
            out[cells[1]] = f'{cells[3]}, {cells[4].lower()}'
    return out


def sources():
    return dict(register=y('tools', 'risk', 'register.yaml'), poam=y('tools', 'poam', 'poam.yaml').get('items') or [],
                iatt=y('tools', 'authorization', 'iatt.yaml'), sctm=sctm_status(),
                # The authorization in force: the ATO from 2030-08-30, the interim one before.
                ato=y('tools', 'authorization', 'ato.yaml') if os.path.exists(os.path.join(ROOT, 'tools', 'authorization', 'ato.yaml')) else None,
                clock=dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']))


def risks_of_items(register):
    """Each POA&M item's linked risk register entries, from the register's own links."""
    out = collections.defaultdict(list)
    for r in register.get('risks') or []:
        for p in r.get('poam') or []:
            out[p].append(r['id'])
    return out


def day(v):
    return None if v in (None, 'DATE-PENDING') else v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def check(s):
    errors = []
    items = {i['id']: i for i in s['poam']}
    risks = s['register'].get('risks') or []
    # (1)
    for r in risks:
        for c in r.get('controls') or []:
            if c not in s['sctm']:
                errors.append(f"(1) {r['id']} names {c}, which is not in the SCTM")
    for i in s['poam']:
        for c in i.get('controls') or []:
            if c not in s['sctm']:
                errors.append(f"(1) {i['id']} names {c}, which is not in the SCTM")
    openr = [r for r in risks if r['status'] != 'closed']
    seen = {}
    for r in openr:
        for p in r.get('poam') or []:
            it = items.get(p)
            if not it:
                continue
            # (2)
            missing = sorted(set(it['controls']) - set(r['controls']))
            if missing:
                errors.append(f"(2) {r['id']} does not list {', '.join(missing)}, which {p} fixes")
            # (3)
            if p in seen:
                errors.append(f"(3) {p} is linked from both {seen[p]} and {r['id']}")
            seen[p] = r['id']
        # (5)
        linked = [items[p] for p in r.get('poam') or [] if p in items]
        if r['status'] == 'treating' and linked and all(i['status'] == 'Completed' for i in linked):
            done = max((day((i.get('closure') or {}).get('date')) or s['clock']) for i in linked)
            last = max((day(u.get('date')) or s['clock']) for u in r['updates'])
            if last < done:
                errors.append(f"(5) {r['id']} is still treating, but every POA&M item behind it completed by {done} with no update since")
    # (4)
    for c in (s.get('ato') or s['iatt']).get('conditions') or []:
        if c.get('status') == 'Open' and c.get('poam') and c['poam'] not in seen:
            errors.append(f"(4) condition {c['id']} rests on {c['poam']}, which no open risk links to")
    return errors


def table(s):
    """Each control with an open risk or an open POA&M item, and its SCTM status."""
    by = collections.defaultdict(lambda: {'risks': [], 'items': []})
    for r in s['register'].get('risks') or []:
        if r['status'] != 'closed':
            for c in r['controls']:
                by[c]['risks'].append(r['id'])
    for i in s['poam']:
        if i['status'] != 'Completed':
            for c in i['controls']:
                by[c]['items'].append(i['id'])
    rows = ['| Control | SCTM designation and status | Open risks | Open POA&M items |', '|---|---|---|---|']
    rows += [f"| {c} | {s['sctm'].get(c, 'Not in the SCTM')} | {', '.join(v['risks']) or 'None'} | {', '.join(v['items']) or 'None'} |"
             for c, v in sorted(by.items())]
    return '\n'.join(rows)


def write(s, page_text):
    nl = '\r\n' if '\r\n' in page_text else '\n'
    body = table(s).replace('\n', nl)
    return re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda _: nl.join([START, body, END]), page_text, flags=re.S)


if __name__ == '__main__':
    s = sources()
    old = open(PAGE, encoding='utf-8', newline='').read()
    new = write(s, old)
    if '--check' in sys.argv:
        errs = check(s)
        if START not in old:
            errs.append('(6) the Risk Register page has no control table markers')
        elif new != old:
            errs.append('(6) the control table on the Risk Register page is out of date. Run python tools/risk/links.py')
        if errs:
            sys.exit('Risk register links check failed:\n  ' + '\n  '.join(errs))
        n = sum(len(r.get('poam') or []) for r in s['register'].get('risks') or [])
        print(f"Risk register links: {n} risk-to-POA&M links held once in the register, every control in the SCTM, "
              f"and every open authorization condition's item linked to an open risk")
    else:
        open(PAGE, 'w', encoding='utf-8', newline='').write(new)
        print('Wrote the control table to the Risk Register page')
