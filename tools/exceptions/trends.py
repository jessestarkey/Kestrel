"""Report the exception population's trends, and check the quarterly report is made. GV-2.2.3,
under Governance Program Charter Section 5.

The report groups every exception KESTREL holds, from every register register.yaml
indexes, five ways: by the requirement it departs from, by control family, by owning
team, by age, and by renewal count. It groups by requirement rather than requester,
since repeated exceptions to one requirement point at the requirement. A requirement or
family holding trend_reporting.signal's count of exceptions, or an exception renewed
that many times, is listed as a design signal for the steering committee to send to the
requirement's owner.

A register relaxes one requirement, so its exceptions share it, named by the register's
outcome and title. An exception in the policy register names its own requirement. The
families are the ones the SADD's control coverage gives the requirement's outcome.

The rules --check holds:
  (1) The first report is made by trend_reporting.first_due, and each later one within
      cadence_months of the last, while the clock runs.
  (2) Every report is dated on or before the clock, goes to the steering committee, and
      names the dashboard it feeds, and its counts add up.

Run from the repository root:
    python tools/exceptions/trends.py            # the quarterly report as of the clock
    python tools/exceptions/trends.py --check [register.yaml]
"""
import collections, datetime as dt, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exceptions as X  # noqa: E402

ROOT = X.ROOT
AGES = [('Under 90 days', 0, 89), ('90 to 179 days', 90, 179), ('180 to 365 days', 180, 365), ('Over a year', 366, 10 ** 6)]


def claims():
    """Each outcome's claimed control families, from the SADD's control coverage table."""
    out = collections.defaultdict(set)
    for line in open(os.path.join(ROOT, 'docs', '03-sadd', 'control-coverage.md'), encoding='utf-8'):
        m = re.match(r'\| ([A-Z]{2})-\d+(?:\(\d+\))? \| (?:Full|Partial) \| ([^|]+) \|', line)
        if m:
            for o in m[2].split(','):
                out[o.strip()].add(m[1])
    return out


def requirement(e):
    if e['register'] == 'policy':
        r = (e.get('entry') or {}).get('requirement') or {}
        return f"{r.get('document', '?')}, {r.get('section', '?')}" if isinstance(r, dict) else str(r)
    return f"{e['outcome']}, {e['title']}"


def groups(items, fam):
    """The clock-free groupings: requirement, family, and owner, each with its count,
    its highest renewal count, and its earliest approval date."""
    out = {}
    for name, key in (('requirement', lambda e: [requirement(e)]),
                      ('family', lambda e: sorted(fam.get(e['outcome'], ())) or ['None']),
                      ('owner', lambda e: [str(e['owner'] or 'None')])):
        g = collections.defaultdict(list)
        for e in items:
            for k in key(e):
                g[k].append(e)
        out[name] = {k: {'count': len(v), 'renewals': max(int(x['renewals'] or 0) for x in v),
                         'earliest': min((str(x['approved']) for x in v if x['approved']), default='None')}
                     for k, v in sorted(g.items())}
    return out


def signals(grouped, items, limit):
    out = [f'{kind} {k} holds {v["count"]} exceptions' for kind in ('requirement', 'family')
           for k, v in grouped[kind].items() if v['count'] >= limit]
    out += [f"{e['title']} {e['id']} has been renewed {e['renewals']} times" for e in items if int(e['renewals'] or 0) >= limit]
    return out


def report(items, fam, as_of, limit):
    active = [e for e in items if e['active']]
    lines = [f'Exception trends as of {as_of}: {len(active)} active of {len(items)} recorded']
    g = groups(active, fam)
    for kind in ('requirement', 'family', 'owner'):
        lines.append(f'  by {kind}:')
        lines += [f"    {k}: {v['count']}, most renewals {v['renewals']}, earliest approved {v['earliest']}" for k, v in g[kind].items()]
    lines.append('  by age:')
    for label, lo, hi in AGES:
        n = sum(1 for e in active if X.day(e['approved']) and lo <= (as_of - X.day(e['approved'])).days <= hi)
        lines.append(f'    {label}: {n}')
    lines.append(f"    No approval date recorded: {sum(1 for e in active if not X.day(e['approved']))}")
    lines.append('  by renewal count:')
    for n, c in sorted(collections.Counter(int(e['renewals'] or 0) for e in active).items()):
        lines.append(f'    {n}: {c}')
    sig = signals(g, active, limit)
    lines.append(f"  design signals: {'; '.join(sig) if sig else 'none'}")
    return '\n'.join(lines)


def months(d, n):
    m = d.month - 1 + n
    return dt.date(d.year + m // 12, m % 12 + 1, min(d.day, 28))


def check(reg, clock):
    errors = []
    t = reg.get('trend_reporting') or {}
    for k in ('cadence_months', 'first_due', 'to', 'feeds', 'signal'):
        if not t.get(k):
            errors.append(f'trend_reporting names no {k}')
    if errors:
        return errors
    dated = []
    for r in reg.get('trend_reports') or []:
        d = clock if r.get('date') == 'DATE-PENDING' else X.day(r.get('date'))
        if not d or d > clock:
            errors.append(f"(2) the report for {r.get('quarter')} is dated after the clock or not at all")
            continue
        dated.append(d)
        if t['to'] not in (r.get('delivered_to') or []):
            errors.append(f"(2) the report for {r.get('quarter')} did not go to the {t['to']}")
        if r.get('feeds') != t['feeds']:
            errors.append(f"(2) the report for {r.get('quarter')} does not name the dashboard it feeds")
        c = r.get('counts') or {}
        if c.get('active', 0) > c.get('recorded', -1):
            errors.append(f"(2) the report for {r.get('quarter')} counts more active exceptions than it records")
    first = X.day(t['first_due'])
    if not dated and first < clock:
        errors.append(f'(1) the first trend report was due {first}')
    dated.sort()
    for a, b in zip(dated, dated[1:] + [clock]):
        if months(a, t['cadence_months']) < b:
            errors.append(f"(1) no trend report followed the one on {a} within {t['cadence_months']} months")
    return errors


if __name__ == '__main__':
    argv = sys.argv[1:]
    path = next((a for a in argv if a.endswith('.yaml')), None)
    reg = X.load(path)
    clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    if '--check' in argv:
        errs = check(reg, clock)
        if errs:
            sys.exit('Exception trend reporting check failed:\n  ' + '\n  '.join(errs))
        t = reg['trend_reporting']
        print(f"Exception trend reporting: {len(reg.get('trend_reports') or [])} reports filed, the first due {t['first_due']}, "
              f"each quarter to the {t['to']}")
    else:
        print(report(X.entries(reg), claims(), clock, reg['trend_reporting']['signal']))
