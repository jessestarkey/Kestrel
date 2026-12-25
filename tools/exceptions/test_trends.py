"""Prove trends.py groups exceptions as GV-2.2.3 asks and rejects a lapsed report.

The committed register passes. Each case breaks the reporting record in a copy held in
memory. The grouping cases build exceptions in memory, so they do not depend on what the
registers hold today. Dates come from the clock, never a literal near it.
Run from the repository root: python tools/exceptions/test_trends.py
"""
import copy, datetime as dt, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exceptions as X  # noqa: E402
import trends as T  # noqa: E402

clock = dt.date.fromisoformat(json.load(open(os.path.join(X.ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
base = X.load()
failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


expect('the committed register passes', T.check(base, clock) == [])


def report(when, **over):
    r = {'quarter': 'test', 'date': when, 'delivered_to': ['Steering committee'],
         'feeds': base['trend_reporting']['feeds'], 'counts': {'recorded': 3, 'active': 2}}
    r.update(over)
    return r


def case(name, change, rule):
    reg = copy.deepcopy(base)
    change(reg)
    errs = T.check(reg, clock)
    expect(f'rejected: {name}', any(e.startswith(rule) for e in errs))


past = clock - dt.timedelta(days=400)
case('a first report past its due date', lambda r: (r['trend_reporting'].update(first_due=past), r.update(trend_reports=[])), '(1)')
case('a quarter skipped after the last report', lambda r: r.update(trend_reports=[report(past)]), '(1)')
case('a report the steering committee never received', lambda r: r.update(trend_reports=[report(clock, delivered_to=['ISSM'])]), '(2)')
case('a report dated after the clock', lambda r: r.update(trend_reports=[report(clock + dt.timedelta(days=30))]), '(2)')
case('a report that does not feed the leadership dashboard', lambda r: r.update(trend_reports=[report(clock, feeds='None')]), '(2)')
case('a report counting more active than recorded', lambda r: r.update(trend_reports=[report(clock, counts={'recorded': 1, 'active': 2})]), '(2)')
case('no signal threshold', lambda r: r['trend_reporting'].pop('signal'), 'trend_reporting')


def item(n, register='hardening-waivers', outcome='AP-2.16', title='Hardening waivers', owner='Platform Team', renewals=0, approved=None):
    return {'id': f'X-{n}', 'register': register, 'outcome': outcome, 'title': title, 'owner': owner,
            'renewals': renewals, 'approved': approved or clock - dt.timedelta(days=10 * n), 'active': True}


fam = {'AP-2.16': {'CM'}, 'DA-1.5': {'AC', 'SC'}}
three = [item(1), item(2), item(3, owner='Data Team')]
g = T.groups(three, fam)
expect('three exceptions to one requirement are grouped under it', g['requirement']['AP-2.16, Hardening waivers']['count'] == 3)
expect('the family comes from the outcome the requirement belongs to', list(g['family']) == ['CM'])
expect('the owners are counted apart', g['owner'] == {'Data Team': {'count': 1, 'renewals': 0, 'earliest': str(clock - dt.timedelta(days=30))},
                                                     'Platform Team': {'count': 2, 'renewals': 0, 'earliest': str(clock - dt.timedelta(days=20))}})
expect('a requirement holding three exceptions is a design signal', any('requirement AP-2.16' in s for s in T.signals(g, three, 3)))
two = [item(1), item(2, register='dlp', outcome='DA-1.5', title='DLP rule exceptions', renewals=3)]
s = T.signals(T.groups(two, fam), two, 3)
expect('an exception renewed three times is a design signal', any('X-2 has been renewed 3 times' in x for x in s))
expect('two exceptions to different requirements raise no requirement signal', not any(x.startswith('requirement') for x in s))
text = T.report(three, fam, clock, 3)
expect('the quarterly report counts ages from the clock', '    Under 90 days: 3' in text)

if failed:
    sys.exit(f'{len(failed)} expectations failed: {failed}')
print('the trend report held and 7 broken records were rejected')
