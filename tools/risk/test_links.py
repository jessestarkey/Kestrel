"""Prove links.py holds the register, the POA&M, and the SCTM together. RK-1.3.4.

Each case copies the three stores in memory, breaks one link, and expects the check to
name the rule. Dates are far from the demo clock, so the cases hold as it moves.
Run from the repository root: python tools/risk/test_links.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import links as L  # noqa: E402

base = L.sources()
failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


def fresh():
    s = json.loads(json.dumps(base, default=str))
    s['clock'] = base['clock']
    return s


def linked(s):
    """The first open risk with a POA&M link, and its first item."""
    r = next(r for r in s['register']['risks'] if r['status'] != 'closed' and r.get('poam'))
    return r, next(i for i in s['poam'] if i['id'] == r['poam'][0])


expect('the committed stores pass', L.check(base) == [])
expect('each linked item maps back to its risk', all(r['id'] in L.risks_of_items(base['register'])[p]
                                                     for r in base['register']['risks'] for p in r.get('poam') or []))
table = L.table(base)
expect('the control table lists every open risk', all(r['id'] in table for r in base['register']['risks'] if r['status'] != 'closed'))


def case(name, change, rule):
    s = fresh()
    change(s)
    expect(f'rejected: {name}', any(e.startswith(rule) for e in L.check(s)))


case('a risk naming a control the SCTM lacks', lambda s: linked(s)[0]['controls'].append('ZZ-99'), '(1)')
case('a POA&M item naming a control the SCTM lacks', lambda s: linked(s)[1]['controls'].append('ZZ-98'), '(1)')


def understate(s):
    r, i = linked(s)
    i['controls'].append(next(c for c in s['sctm'] if c not in r['controls']))


case('a risk that does not list a control its item fixes', understate, '(2)')


def duplicate(s):
    r, i = linked(s)
    other = next(x for x in s['register']['risks'] if x['status'] != 'closed' and x['id'] != r['id'])
    other['poam'] = (other.get('poam') or []) + [i['id']]
    other['controls'] = sorted(set(other['controls']) | set(i['controls']))


case('one POA&M item linked from two open risks', duplicate, '(3)')


def unlinked_condition(s):
    # Every condition with an item has closed, so the case rests open condition C4 on POAM-2028-004.
    c = next(c for c in s['iatt']['conditions'] if c['id'] == 'C4')
    c['poam'] = 'POAM-2028-004'
    for r in s['register']['risks']:
        if c['poam'] in (r.get('poam') or []):
            r['poam'].remove(c['poam'])


case('an open authorization condition whose item no open risk links', unlinked_condition, '(4)')


def stale_treating(s):
    r, i = linked(s)
    r['status'] = 'treating'
    for p in r['poam']:
        item = next(x for x in s['poam'] if x['id'] == p)
        item.update(status='Completed', closure={'date': '2099-01-31'})
    for u in r['updates']:
        u['date'] = '2099-01-01'


case('a risk still treating after every item behind it completed, with no update since', stale_treating, '(5)')

if failed:
    sys.exit(f'{len(failed)} expectations failed: {failed}')
print('the risk, POA&M, and SCTM links held and 6 broken copies were rejected')
