"""Report patch compliance against the VPMP's deadlines. DI-4.8.6, under VPMP Section 7.

The Security Team runs this each day against two exports: the VULN project's tickets
from Jira Service Management, and ACAS's open findings from its latest credentialed
scans. ACAS determines whether each update is installed, and each ticket carries the
deadline the tiering job set. The report sorts every ticket into one of four states, by
asset class:
  on time      closed on or before its deadline
  late         closed after its deadline
  open         open, with its deadline still ahead
  past due     open past its deadline. A past-due finding names the exception that
               covers it from exceptions.yaml, or is flagged as uncovered
It also lists each directive in directives.yaml with its status. An ACAS finding with
no open ticket for the same host and CVE is untracked, which means the intake from scan
to ticket has failed, so the script exits 1 when it finds one.

Run: python infra/vpmp/compliance.py TICKETS.json SCAN.json [--as-of YYYY-MM-DD] [--out report.md]
"""
import argparse, collections, datetime as dt, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
STATES = ['on time', 'late', 'open', 'past due']


def day(v):
    return dt.date.fromisoformat(str(v))


def state(t, on):
    if t['status'] == 'Done':
        return 'on time' if day(t['resolved']) <= day(t['due']) else 'late'
    return 'open' if on <= day(t['due']) else 'past due'


def report(tickets, scan, exceptions, directives, on):
    covered = {e['ticket']: e['id'] for e in exceptions}
    open_keys = {(t['asset'], t['cve']) for t in tickets if t['status'] != 'Done'}
    counts = collections.defaultdict(collections.Counter)
    past_due = []
    for t in tickets:
        s = state(t, on)
        counts[t['asset_class']][s] += 1
        if s == 'past due':
            past_due.append((t, covered.get(t['key'])))
    untracked = [f for f in scan if (f['host'], f['cve']) not in open_keys]
    lines = [f'# Patch compliance on {on}', '', '| Asset class | ' + ' | '.join(s.capitalize() for s in STATES) + ' |',
             '|---|' + '---|' * len(STATES)]
    for cls in sorted(counts):
        lines.append(f'| {cls} | ' + ' | '.join(str(counts[cls][s]) for s in STATES) + ' |')
    lines += ['', '## Past due', '']
    lines += [f"- {t['key']}: {t['cve']} on {t['asset']}, due {t['due']}, "
              + (f'covered by {x}' if x else 'not covered by an exception') for t, x in past_due] or ['None.']
    lines += ['', '## Untracked scan findings', '']
    lines += [f"- {f['cve']} on {f['host']}, first seen {f['first_seen']}, with no open ticket" for f in untracked] or ['None.']
    lines += ['', '## Directives', '']
    lines += [f"- {d['id']} ({d['kind']}): {d['status']}, due {d['compliance_date']}" for d in directives] or ['None.']
    return '\n'.join(lines) + '\n', counts, past_due, untracked


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('tickets')
    ap.add_argument('scan')
    ap.add_argument('--as-of')
    ap.add_argument('--out')
    args = ap.parse_args(argv)
    on = day(args.as_of or json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    tickets = json.load(open(args.tickets, encoding='utf-8'))
    scan = json.load(open(args.scan, encoding='utf-8'))
    exceptions = yaml.safe_load(open(os.path.join(HERE, 'exceptions.yaml'), encoding='utf-8'))['exceptions'] or []
    directives = yaml.safe_load(open(os.path.join(HERE, 'directives.yaml'), encoding='utf-8'))['directives'] or []
    text, _, _, untracked = report(tickets, scan, exceptions, directives, on)
    if args.out:
        open(args.out, 'w', encoding='utf-8').write(text)
    else:
        print(text, end='')
    return 1 if untracked else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
