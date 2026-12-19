"""Write the risk register's report and table on the Risk Register wiki page. RK-1.3.3.

The procedure on the page is written by hand. Only the parts between the report and
register markers are generated, so the page and the register cannot disagree. The report
shows the population's shape rather than a list: open entries by rating band and age,
the load on each owner, and every entry above its tolerance tier's carried bands, shown
as treated, accepted, or neither. Ages count to the register's latest recorded date, and
an entry whose opening date is not yet recorded counts as new.

Run from the repository root: python tools/risk/register_report.py
With --check, it fails if the committed page differs from what it would write.
"""
import collections, datetime as dt, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PAGE = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Risk-Register.md')
reg = yaml.safe_load(open(os.path.join(HERE, 'register.yaml'), encoding='utf-8'))
tiers = yaml.safe_load(open(os.path.join(HERE, 'appetite.yaml'), encoding='utf-8'))['tiers']
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
BANDS = ['Very High', 'High', 'Moderate', 'Low', 'Very Low']
AGES = [('Under 90 days', 0, 89), ('90 to 179 days', 90, 179), ('180 days or more', 180, 10 ** 6)]
risks = [e for e in reg.get('risks') or [] if e['status'] != 'closed']


def recorded():
    """Every date the register records, other than review dates set in advance."""
    for e in reg.get('risks') or []:
        yield e.get('opened')
        for u in e.get('updates') or []:
            yield u.get('date')
    for r in reg.get('reviews') or []:
        yield r.get('date')


# The report is as of the register's latest recorded date, so it changes only when the
# register does. The demo clock is used only while no date is recorded yet.
dates = [dt.date.fromisoformat(str(d)) for d in recorded() if d not in (None, 'DATE-PENDING')]
as_of = max(dates) if dates else clock


def age(e):
    o = e.get('opened')
    return 0 if o in (None, 'DATE-PENDING') else (as_of - dt.date.fromisoformat(str(o))).days


def tier(e):
    """The strictest tolerance tier among the entry's CCSD rows."""
    hits = [t for t in tiers if set(t['ccsd_rows']) & set(e['ccsd_rows'])]
    return hits[0] if hits else tiers[-1]


def report():
    out = [f'**Open entries by rating and age** (as of {as_of}):', '', '| Rating | ' + ' | '.join(a[0] for a in AGES) + ' |',
           '|---|' + '---|' * len(AGES)]
    for b in BANDS:
        n = [sum(e['rating'] == b and lo <= age(e) <= hi for e in risks) for _, lo, hi in AGES]
        out.append(f'| {b} | ' + ' | '.join(map(str, n)) + ' |')
    out += ['', '**Open entries by owner:**', '', '| Owner | Treating | Accepted | Escalated or open | Highest rating |', '|---|---|---|---|---|']
    by = collections.defaultdict(list)
    for e in risks:
        by[e['owner']].append(e)
    for o in sorted(by):
        es = by[o]
        out.append(f"| {o} | {sum(e['status'] == 'treating' for e in es)} | {sum(e['status'] == 'accepted' for e in es)} | "
                   f"{sum(e['status'] in ('escalated', 'open') for e in es)} | {min((e['rating'] for e in es), key=BANDS.index)} |")
    above = [e for e in risks if e['rating'] not in tier(e)['carried']]
    out += ['', '**Above tolerance:**', '']
    if above:
        out += ['| Entry | Rating | Tier | Held as |', '|---|---|---|---|']
        for e in above:
            held = {'treating': 'Treated', 'accepted': f"Accepted under {e.get('acceptance')}"}.get(e['status'], 'Neither')
            out.append(f"| {e['id']} | {e['rating']} | {tier(e)['name']} | {held} |")
    else:
        out.append('No open entry sits above its tier\'s carried bands.')
    return '\n'.join(out)


def table():
    rows = ['| Entry | Risk | Source | Rating | Treatment | Owner | Links | Review date | Status |', '|---|---|---|---|---|---|---|---|---|']
    for e in reg.get('risks') or []:
        links = ', '.join((e.get('poam') or []) + ([e['acceptance']] if e.get('acceptance') else [])) or 'None'
        rows.append(f"| {e['id']} | {e['risk']} | {e['source']['route']}, {e['source']['ref']} | {e['likelihood']} x {e['impact']}, {e['rating']} | "
                    f"{e['treatment']} | {e['owner']}, {e['owner_role']} | {links} | {e['review_date']} | {e['status']} |")
    return '\n'.join(rows)


old = open(PAGE, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in old else '\n'
new = old
for name, body in (('report', report()), ('register', table())):
    s, t = f'<!-- {name}:start -->', f'<!-- {name}:end -->'
    new = re.sub(re.escape(s) + r'.*?' + re.escape(t), lambda _: nl.join([s, body.replace('\n', nl), t]), new, flags=re.S)
if '--check' in sys.argv:
    if new != old:
        sys.exit('The Risk Register page differs from register.yaml. Run python tools/risk/register_report.py.')
    print(f'The page reports the register\'s {len(risks)} open entries')
else:
    open(PAGE, 'w', encoding='utf-8', newline='').write(new)
    print(f'Wrote the report and {len(reg.get("risks") or [])} entries to the page')
