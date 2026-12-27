"""Draft and check the monthly continuous monitoring summary to the AO. RK-1.8.2, under
condition C5 of the government AO's decision on IATT-2028-EXT.

The Continuous Monitoring Plan, Section 3, sends the AO a summary each month. From
2030-01 condition C5 requires each one filed as its own eMASS record, stating which
components carry test traffic and that none has an open live confirmation. The ISSM
drafts it at the month's POA&M review, adds the determination, and files it beside that
review as evidence/RK/RK-1/RK-1.8/RK-1.8.2/summary-YYYY-MM.md. The draft gathers its figures from the
program's records, so none is typed by hand:
  (1) The authorization's standing and any lapse, from iatt.yaml.
  (2) The metrics breached that the records show, namely overdue POA&M milestones and
      risk acceptances near expiry with no renewal. The other metrics come from the
      posture dashboard export the ISSM attaches in eMASS.
  (3) Open POA&M items by severity, from tools/poam/poam.yaml.
  (4) Granted risk acceptances, from tools/risk/acceptances.yaml.
  (5) Each condition and its next planned step, from iatt.yaml.
  (6) The test traffic standing of every open board condition, from board-conditions.yaml.

Every figure is as the records stood on the month's last day, so a summary drafted late
reads the same as one drafted on time. A POA&M item opened later is left out, a milestone
or closure done later is still open, and a rebaseline made later is undone. A condition,
plan step, or acceptance closed, done, or granted later is still open, and a board
condition standing a later data call established is read as not shown. A condition an
AO decision set later is left out, and one reopened later still reads closed.

A record entered late can still make a sent summary wrong. Condition C5, as the decision
on IATT-2028-EXT2 amended it, keeps the summary as sent and files a correction beside it
as evidence/RK/RK-1/RK-1.8/RK-1.8.2/summary-YYYY-MM-correction.md, with its own date.

The rules --check holds:
  (a) Every month from 2030-01 whose last day the clock has reached has its summary filed.
  (b) Each summary names its month, is filed within that month and on or before the
      clock, names its eMASS record, and carries the ISSM's determination.
  (c) Each correction names the month it corrects, whose summary is filed, and links that
      summary. It is filed after the summary and on or before the clock, names its own
      eMASS record, and lists at least one thing the summary got wrong.

Run from the repository root:
    python tools/authorization/monthly_summary.py 2030-01 [--out FILE]
    python tools/authorization/monthly_summary.py --check [evidence-dir]
"""
import datetime as dt, glob, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FIRST = (2030, 1)    # the first month condition C5 requires filed
DRAFT = 'Written by the ISSM before filing.'
sys.path.insert(0, HERE)
import board_conditions as B  # noqa: E402


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def day(v):
    return None if v in (None, '', 'DATE-PENDING') else v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def month(cycle):
    m = re.fullmatch(r'(\d{4})-(\d{2})', cycle)
    if not m or not 1 <= int(m.group(2)) <= 12:
        sys.exit('The cycle is a month, such as 2030-01')
    first = dt.date(int(m.group(1)), int(m.group(2)), 1)
    last = dt.date(first.year + first.month // 12, first.month % 12 + 1, 1) - dt.timedelta(days=1)
    return first, last


def later(v, last):
    return day(v) is not None and day(v) > last


def poam_as_of(items, last):
    out = []
    for i in items:
        if later(i.get('opened'), last):
            continue
        i = dict(i, milestones=[dict(m) for m in i['milestones']])
        for r in sorted(i.get('rebaselines') or [], key=lambda r: day(r['date']), reverse=True):
            if later(r['date'], last):
                f = str(r['field'])
                if f == 'scheduled_completion':
                    i['scheduled_completion'] = r['from']
                elif f.startswith('milestone '):
                    i['milestones'][int(f.split()[1]) - 1]['due'] = r['from']
        for m in i['milestones']:
            if later(m.get('done'), last):
                m.pop('done')
        if i['status'] == 'Completed' and later((i.get('closure') or {}).get('date'), last):
            i['status'] = 'Ongoing'
        # A status corrected later, such as a closure withdrawn, reads as it stood.
        for r in sorted(i.get('corrections') or [], key=lambda r: day(r['date']), reverse=True):
            if later(r['date'], last) and r.get('field') == 'status':
                i['status'] = str(r['from']).split(',')[0].split()[0]
        out.append(i)
    return out


def decided_on(iatt):
    """The date of each AO decision the authorization record names."""
    out = {e['id']: e['determined'] for e in iatt.get('extended_by') or []}
    df = iatt['decision'].get('ato_deferred')
    if df:
        out[df['decision']] = df['decided']
    return out


def iatt_as_of(iatt, last):
    when, conds = decided_on(iatt), []
    d = dict(iatt['decision'])
    for e in iatt.get('extended_by') or []:
        if later(e['determined'], last):
            d['ends'] = min(day(d['ends']), day(e['from_end']))
    for c in iatt['conditions']:
        if later(when.get(c.get('set_by')), last):
            continue
        c = dict(c, plan=[dict(s) for s in c.get('plan') or []])
        ro = c.get('reopened')
        if ro and later(ro.get('decided'), last):
            c.update(status='Closed', closed=ro['closure_withdrawn'], due=ro.get('due_was', c['due']))
        for a in reversed(c.get('amended_by') or []):
            if isinstance(a, dict) and later(when.get(a.get('by')), last) and a.get('due_was'):
                c['due'] = a['due_was']
        if c['status'] == 'Closed' and later(c.get('closed'), last):
            c['status'] = 'Open'
        for s in c['plan']:
            if s.get('status') == 'done' and later(s.get('done'), last):
                s['status'] = 'open'
        # A condition sent to the AO after the month awaited no answer in it.
        if c.get('awaiting_ao') and later(c['awaiting_ao'].get('sent'), last):
            c.pop('awaiting_ao')
        conds.append(c)
    return dict(iatt, decision=d, conditions=conds)


def board_as_of(reg, last):
    call = reg.get('data_call') or {}
    if not later(call.get('date'), last):
        return reg
    return dict(reg, conditions=[dict(e, test_traffic='not shown') if e.get('record') == call.get('record') else e
                                 for e in reg.get('conditions') or []])


def summary(cycle):
    first, last = month(cycle)
    iatt = iatt_as_of(y('tools', 'authorization', 'iatt.yaml'), last)
    poam = poam_as_of(y('tools', 'poam', 'poam.yaml')['items'], last)
    acc = []
    for a in y('tools', 'risk', 'acceptances.yaml').get('acceptances') or []:
        every = a.get('extensions') or []
        a = dict(a, extensions=[x for x in every if not later(x.get('date'), last)])
        if a.get('status') in ('granted', 'refused') and later(a.get('decided'), last):
            a['status'] = 'requested'
        # An acceptance granted again by a later extension read expired before it.
        ends = day(((a['extensions'] or [{}])[-1]).get('expires') or a.get('expires'))
        if a.get('status') == 'granted' and ends and ends < last and len(a['extensions']) < len(every):
            a['status'] = 'expired'
        acc.append(a)
    reg = board_as_of(B.yaml.safe_load(open(B.REGISTER, encoding='utf-8')), last)
    rows = B.open_conditions(open(B.LOG, encoding='utf-8').read())
    d = iatt['decision']
    when = decided_on(iatt)
    under = ' and '.join(x for x in ('IATT-2028-EXT', 'IATT-2028-EXT2') if x in when and not later(when[x], last))
    under = f"C5 of the decision{'s' if ' and ' in under else ''} on {under or 'IATT-2028-EXT'}"
    L = [f'# RK-1.8.2 Summary {cycle}: Monthly Continuous Monitoring Summary to the AO', '',
         '> **Notional system.** KESTREL is fictional. This record shows what a monthly continuous monitoring summary holds.', '',
         '| Field | Value |', '|---|---|', f'| Month | {cycle}, due {last} |', '| Filed | Not yet filed |',
         '| Filed by | Marcus Oyelaran, ISSM |', '| Sent to | The government AO |',
         f'| eMASS record | KESTREL monthly continuous monitoring summary, {cycle} (Notional) |',
         f'| Condition | {under} |',
         '| Procedure | [Continuous Monitoring Plan, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Continuous-Monitoring-Plan#3-security-status-reporting) |',
         '', '## Authorization Standing', '',
         f"The {d['type'].lower()} was granted on {d['granted']} and ends on {d['ends']}, or at the ATO decision if it comes first. "
         f"At the month's end, {(day(d['ends']) - last).days} days remain."]
    for x in iatt.get('lapses') or []:
        L.append(f"The record holds a lapse from {x['from']} to {x['to']}, ratified by {x['ratified_by']} on {x['ratified']}.")
    df = d.get('ato_deferred')
    if df and not later(df['decided'], last):
        L.append(f"The government AO deferred the ATO decision on {df['decided']}, under {df['decision']}, and decides it by "
                 f"{d['ato_decision']} on an addendum due {df['addendum_due']}.")
    # (2)
    overdue = [(i['id'], m['action'], m['due']) for i in poam if i['status'] != 'Completed'
               for m in i['milestones'] if not m.get('done') and day(m['due']) < last]
    near = []
    for a in acc:
        if a.get('status') != 'granted':
            continue
        ends = day(((a.get('extensions') or [{}])[-1]).get('expires') or a.get('expires'))
        if ends and (ends - last).days <= 30:
            near.append((a['id'], ends))
    L += ['', '## Metrics Against Thresholds', '',
          '| Metric | Threshold | This month |', '|---|---|---|',
          f"| POA&M milestones overdue | Any | {', '.join(f'{i} due {u}' for i, _, u in overdue) or 'None'} |",
          f"| Risk acceptances within 30 days of expiry | Any without a renewal decision | {', '.join(f'{i} ends {e}' for i, e in near) or 'None'} |",
          '', 'The other metrics in the plan come from the Splunk posture dashboard, whose export for the month is attached to the eMASS record (Notional).']
    # (3)
    sev = {}
    for i in poam:
        if i['status'] != 'Completed':
            sev[i['severity']] = sev.get(i['severity'], 0) + 1
    L += ['', '## Open POA&M Items by Severity', '', '| Severity | Open |', '|---|---|']
    L += [f'| {s} | {sev.get(s, 0)} |' for s in ('Very High', 'High', 'Medium', 'Low')]
    # (4)
    L += ['', '## Accepted Risks', '']
    granted = [a for a in acc if a.get('status') == 'granted']
    if granted:
        L += ['| Acceptance | Rating | Granted by | Ends |', '|---|---|---|---|']
        for a in granted:
            # An extension is a fresh grant by its own authority, so the last one names who
            # holds the acceptance open and to when.
            last_ext = (a.get('extensions') or [{}])[-1]
            ends = last_ext.get('expires') or a.get('expires')
            by = last_ext.get('by') or a.get('granted_by')
            L.append(f"| {a['id']} | {a.get('rating')} | {by} | {ends} |")
    else:
        L.append('No risk acceptance is granted.')
    # (5)
    L += ['', '## Conditions', '', '| Condition | Due | Status | Next step |', '|---|---|---|---|']
    for c in iatt['conditions']:
        nxt = next((s for s in c.get('plan') or [] if s.get('status') == 'open'), None)
        status = f"Closed {c['closed']}" if c['status'] == 'Closed' else 'Open'
        aw = c.get('awaiting_ao') if c['status'] == 'Open' else None
        if nxt and c['status'] == 'Open':
            step = f"{nxt['action']}, by {nxt['due']}"
        elif aw:
            status = f"Open, awaiting the AO since {aw['sent']}"
            step = f"Every step is done. The program awaits {aw['awaits'][0].lower() + aw['awaits'][1:]}"
        else:
            step = 'None'
        L.append(f"| {c['id']} | {c['due']} | {status} | {step} |")
    # (6)
    by_key = {e['key']: e for e in reg.get('conditions') or []}
    st = [(r, by_key.get(r['key']) or {}) for r in rows]
    carrying = [(r, e) for r, e in st if e.get('test_traffic') == 'carries']
    unknown = sum(e.get('test_traffic') == 'not shown' for _, e in st)
    L += ['', '## Test Traffic', '']
    if carrying:
        L += ['| From | Component | Kind | Stopped | Reported |', '|---|---|---|---|---|']
        L += [f"| {r['from']} | {e['component']} | {e['kind']} | {e.get('stopped', 'Not stopped')} | {e.get('reported', 'Not reported')} |"
              for r, e in carrying]
    else:
        L.append(f'No record shows a component carrying test traffic under any of the {len(rows)} open board conditions.')
    page = 'The [Open Board Conditions](https://github.com/jessestarkey/Kestrel/wiki/Open-Board-Conditions) page lists each one.'
    if unknown:
        L.append(f'For {unknown} of them, no record shows the component\'s standing either way, so this summary cannot state that none of '
                 'those components carries test traffic. ' + page)
    else:
        L.append('A record shows the standing of every component these conditions name, so none of them carries test traffic '
                 'with its condition open. ' + page)
    L += ['', '## Determination', '', DRAFT]
    return '\n'.join(L) + '\n'


def filed_date(t):
    f = re.search(r'^\| Filed \| (\d{4}-\d{2}-\d{2})', t, re.M)
    return day(f.group(1)) if f else None


def check(evidence, clock):
    errors = []
    found = glob.glob(os.path.join(evidence, 'RK', 'RK-1', 'RK-1.8', 'RK-1.8.2', 'summary-*.md'))
    filed = {os.path.basename(p)[8:15]: p for p in found if re.fullmatch(r'summary-\d{4}-\d{2}\.md', os.path.basename(p))}
    fixes = {os.path.basename(p)[8:15]: p for p in found if re.fullmatch(r'summary-\d{4}-\d{2}-correction\.md', os.path.basename(p))}
    for p in sorted(set(found) - set(filed.values()) - set(fixes.values())):
        errors.append(f'(c) {os.path.basename(p)}: a filed summary is summary-YYYY-MM.md, and a correction summary-YYYY-MM-correction.md')
    y_, m_ = FIRST
    while True:
        first, last = month(f'{y_}-{m_:02d}')
        if last > clock:
            break
        if f'{y_}-{m_:02d}' not in filed:
            errors.append(f'(a) {y_}-{m_:02d}: no summary filed, though the month ended on {last}')
        y_, m_ = (y_ + 1, 1) if m_ == 12 else (y_, m_ + 1)
    for cyc, p in sorted(filed.items()):
        t = open(p, encoding='utf-8').read()
        first, last = month(cyc)
        f = re.search(r'^\| Filed \| (\d{4}-\d{2}-\d{2})', t, re.M)
        if not re.search(rf'^\| Month \| {cyc},', t, re.M):
            errors.append(f'(b) {cyc}: the summary does not name its month')
        if not f or not first <= day(f.group(1)) <= min(last, clock):
            errors.append(f'(b) {cyc}: the summary must be filed within its month and on or before the clock')
        if not re.search(r'^\| eMASS record \| \S', t, re.M):
            errors.append(f'(b) {cyc}: the summary names no eMASS record')
        det = re.search(r'^## Determination\n\n(.+)', t.replace('\r\n', '\n'), re.M)
        if not det or det.group(1).strip() == DRAFT:
            errors.append(f"(b) {cyc}: the summary carries no determination from the ISSM")
    # (c)
    for cyc, p in sorted(fixes.items()):
        t = open(p, encoding='utf-8').read().replace('\r\n', '\n')
        sent = filed.get(cyc)
        f, s = filed_date(t), filed_date(open(sent, encoding='utf-8').read()) if sent else None
        if not sent or not re.search(rf'^\| Month \| {cyc},', t, re.M) or f'(summary-{cyc}.md)' not in t:
            errors.append(f'(c) {cyc}: a correction names its month and links the filed summary it corrects')
        if not f or not s or not s < f <= clock:
            errors.append(f'(c) {cyc}: a correction is filed after the summary it corrects and on or before the clock')
        if not re.search(r'^\| eMASS record \| \S', t, re.M):
            errors.append(f'(c) {cyc}: the correction names no eMASS record')
        wrong = re.search(r'^## What the Summary Got Wrong\n\n(.*?)(?=^## |\Z)', t, re.M | re.S)
        if not wrong or not re.search(r'^\| [^-|]', wrong.group(1).split('|---', 1)[-1], re.M):
            errors.append(f'(c) {cyc}: the correction lists nothing the summary got wrong')
    return errors, len(filed)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--check' in sys.argv:
        clock = day(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
        errs, n = check(args[0] if args else os.path.join(ROOT, 'evidence'), clock)
        if errs:
            sys.exit('Monthly summary check failed:\n  ' + '\n  '.join(errs))
        fixes = len(glob.glob(os.path.join(args[0] if args else os.path.join(ROOT, 'evidence'), 'RK', 'RK-1', 'RK-1.8', 'RK-1.8.2', 'summary-*-correction.md')))
        print(f'Monthly AO summaries: {n} filed, one for each month from {FIRST[0]}-{FIRST[1]:02d} that has ended, '
              f'and {fixes} corrections filed beside the summaries they correct')
        sys.exit(0)
    if not args:
        sys.exit(__doc__)
    text = summary(args[0])
    if '--out' in sys.argv:
        open(sys.argv[sys.argv.index('--out') + 1], 'w', encoding='utf-8', newline='\n').write(text)
    else:
        sys.stdout.write(text)
