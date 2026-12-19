"""Report how the risk register's design risks moved in a quarter, and what to escalate. AP-5.1.2.

The PMO ISSE runs this at the end of each quarter, and the report goes into the risk
register's quarterly review (RK-1.3.3) rather than down a second path. It shows movement
rather than a total: the design risks opened and closed in the quarter, and the open ones
whose review date has passed. It then lists every open design risk that meets an
escalation trigger, each written in advance here:
  (1) beyond tolerance: its rating is outside the band the risk appetite lets the program
      carry for its CCSD rows
  (2) aged: its review date has passed without a review
  (3) expiring: its acceptance expires within 30 days
  (4) extended again: its acceptance has been extended more than once
The review escalates each one to the PMO ISSE and the AO. An urgent one, such as an
acceptance lapsing or a rating rising, is raised when it happens, not held for the report.

Run from the repository root:
    python tools/risk/architecture_trend.py <quarter, such as 2028-Q4> [--as-of YYYY-MM-DD] [--out report.md]
The as-of date defaults to the demo clock.
"""
import datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import architecture as R  # noqa: E402


def quarter(q):
    year, n = int(q[:4]), int(q[-1])
    start = dt.date(year, 3 * n - 2, 1)
    end = (dt.date(year + (n == 4), 1 if n == 4 else 3 * n + 1, 1)) - dt.timedelta(days=1)
    return start, end


def movement(risks, accs, app, start, end, as_of):
    opened = [e for e in risks if start <= R.day(e['opened']) <= end]
    closed = [e for e in risks if R.closed_on(e) and start <= R.closed_on(e) <= end]
    still = [e for e in risks if not R.closed_on(e) or R.closed_on(e) > as_of]
    aged = [e for e in still if R.day(e['review_date']) < as_of]
    escalate = []
    for e in still:
        acc = accs.get(e.get('acceptance'))
        why = []
        if R.beyond_tolerance(e['rating'], e.get('ccsd_rows'), app):
            why.append(f"rated {e['rating']}, beyond what the {R.tier(app, e.get('ccsd_rows') or [])['name']} tier carries")
        if e in aged:
            why.append(f"review was due {e['review_date']}")
        if acc and R.expiry(acc) <= as_of + dt.timedelta(days=30):
            why.append(f"its acceptance expires {R.expiry(acc)}")
        if acc and len(acc.get('extensions') or []) > 1:
            why.append('its acceptance has been extended more than once')
        if why:
            escalate.append((e, why))
    return {'opened': opened, 'closed': closed, 'open': still, 'aged': aged, 'escalate': escalate}


def render(q, m, as_of):
    lines = [f'# Design risk movement, {q}', '', f'As of {as_of}. Notional.', '',
             '| Opened | Closed | Open at the end | Past their review date |', '|---|---|---|---|',
             f"| {len(m['opened'])} | {len(m['closed'])} | {len(m['open'])} | {len(m['aged'])} |", '']
    for title, items in (('Opened', m['opened']), ('Closed', m['closed']), ('Past their review date', m['aged'])):
        lines.append(f'## {title}')
        lines += [f"- {e['id']}: {e['architecture']['component']}, {e['owner']}" for e in items] or ['- None']
        lines.append('')
    lines.append("## For the register's quarterly review to escalate to the PMO ISSE and the AO")
    lines += [f"- {e['id']} ({e['architecture']['threat_model']}, {e['architecture']['component']}): {'; '.join(why)}"
              for e, why in m['escalate']] or ['- None']
    return '\n'.join(lines) + '\n'


def main():
    args = sys.argv[1:]
    q = args[0]
    as_of = R.day(args[args.index('--as-of') + 1]) if '--as-of' in args else R.clock()
    start, end = quarter(q)
    m = movement(R.design_risks(R.register()), R.acceptances(), R.appetite(), start, end, as_of)
    text = render(q, m, as_of)
    if '--out' in args:
        open(args[args.index('--out') + 1], 'w', encoding='utf-8').write(text)
    print(text)


if __name__ == '__main__':
    main()
