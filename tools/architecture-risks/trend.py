"""Report the architecture risk register's movement for a quarter, and what to escalate. AP-5.1.2.

The PMO ISSE runs this at the end of each quarter, and the report goes to the risk
steering review and the AO with the program risk register. It shows movement rather
than a total: the entries opened and closed in the quarter, and the open entries whose
review date has passed. It then lists every open entry that meets an escalation trigger,
each written in advance here:
  (1) beyond tolerance: its acceptance's rating is outside the band the risk appetite
      lets the program carry for its CCSD rows
  (2) aged: its review date has passed without a review
  (3) expiring: its acceptance expires within 30 days
  (4) extended again: its acceptance has been extended more than once
An escalation goes to the PMO ISSE and the AO. An urgent one, such as an acceptance
lapsing or a rating rising, is raised when it happens, not held for the report.

Run from the repository root:
    python tools/architecture-risks/trend.py <quarter, such as 2028-Q4> [--as-of YYYY-MM-DD] [--out report.md] [--feed rows.json]
The as-of date defaults to the demo clock. --feed writes the open entries as rows for the
program risk register (RK-1.3).
"""
import datetime as dt, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import risks as R  # noqa: E402


def quarter(q):
    year, n = int(q[:4]), int(q[-1])
    start = dt.date(year, 3 * n - 2, 1)
    end = (dt.date(year + (n == 4), 1 if n == 4 else 3 * n + 1, 1)) - dt.timedelta(days=1)
    return start, end


def movement(entries, accs, app, start, end, as_of):
    opened = [e for e in entries if start <= R.day(e['opened']) <= end]
    closed = [e for e in entries if e.get('closed') and start <= R.day(e['closed']['date']) <= end]
    still = [e for e in entries if not e.get('closed') or R.day(e['closed']['date']) > as_of]
    aged = [e for e in still if R.day(e['review_by']) < as_of]
    escalate = []
    for e in still:
        acc = accs.get(e.get('acceptance'))
        why = []
        if acc and R.beyond_tolerance(acc, app):
            why.append(f"rated {acc['rating']}, beyond what the {R.tier(app, acc.get('ccsd_rows') or [])['name']} tier carries")
        if e in aged:
            why.append(f"review was due {e['review_by']}")
        if acc and R.expiry(acc) <= as_of + dt.timedelta(days=30):
            why.append(f"its acceptance expires {R.expiry(acc)}")
        if acc and len(acc.get('extensions') or []) > 1:
            why.append('its acceptance has been extended more than once')
        if why:
            escalate.append((e, why))
    return {'opened': opened, 'closed': closed, 'open': still, 'aged': aged, 'escalate': escalate}


def render(q, m, as_of):
    lines = [f'# Architecture risk movement, {q}', '', f'As of {as_of}. Notional.', '',
             '| Opened | Closed | Open at the end | Past their review date |', '|---|---|---|---|',
             f"| {len(m['opened'])} | {len(m['closed'])} | {len(m['open'])} | {len(m['aged'])} |", '']
    for title, items in (('Opened', m['opened']), ('Closed', m['closed']), ('Past their review date', m['aged'])):
        lines.append(f'## {title}')
        lines += [f"- {e['id']}: {e['component']}, {e['owner']}" for e in items] or ['- None']
        lines.append('')
    lines.append('## To escalate to the PMO ISSE and the AO')
    lines += [f"- {e['id']} ({e['threat_model']}, {e['component']}): {'; '.join(why)}" for e, why in m['escalate']] or ['- None']
    return '\n'.join(lines) + '\n'


def main():
    args = sys.argv[1:]
    q = args[0]
    as_of = R.day(args[args.index('--as-of') + 1]) if '--as-of' in args else R.clock()
    start, end = quarter(q)
    m = movement(R.load()['entries'], R.acceptances(), R.appetite(), start, end, as_of)
    text = render(q, m, as_of)
    if '--out' in args:
        open(args[args.index('--out') + 1], 'w', encoding='utf-8').write(text)
    if '--feed' in args:
        rows = R.feed(R.load()['entries'], R.acceptances())
        json.dump(rows, open(args[args.index('--feed') + 1], 'w', encoding='utf-8'), indent=2)
    print(text)


if __name__ == '__main__':
    main()
