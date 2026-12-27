"""Prove posture.py reads the authorization's conditions and basis correctly and rejects
broken records. GV-5.10.1.

Each case copies the program's records in memory, breaks one thing, and expects the check
to name it. Dates are built far from the demo clock, so the cases hold as the clock moves.
Run from the repository root: python tools/authorization/test_posture.py
"""
import copy, datetime as dt, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import posture as P  # noqa: E402

base = P.sources()
dash = __import__('yaml').safe_load(open(P.DASH, encoding='utf-8'))
failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


def fresh():
    return json.loads(json.dumps(base, default=str))


expect('the committed records pass', P.check(base, dash) == [])

# A condition resting on an item that finishes late, or is delayed, is at risk.
s = fresh()
s['poam'].append({'id': 'POAM-2099-901', 'controls': ['SC-13'], 'status': 'Ongoing', 'severity': 'Low', 'owner': 'Kendra Voss',
                  'scheduled_completion': '2099-03-31', 'milestones': [{'action': 'Finish', 'due': '2099-03-31'}]})
s['ato']['conditions'].append({'id': 'C99', 'condition': 'A test condition', 'owner': 'Security Team', 'due': '2099-02-28',
                                'poam': 'POAM-2099-901', 'status': 'Open'})
c99 = next(c for c in P.conditions(s) if c['id'] == 'C99')
expect('an item finishing after its condition is due puts the condition at risk', c99['standing'] == 'At risk' and c99['margin_days'] == -31)
s['poam'][-1]['scheduled_completion'] = '2099-02-01'
c99 = next(c for c in P.conditions(s) if c['id'] == 'C99')
expect('an item finishing in time leaves the condition on track', c99['standing'] == 'On track' and c99['margin_days'] == 27)
s['poam'][-1]['status'] = 'Delayed'
expect('a delayed item puts the condition at risk', next(c for c in P.conditions(s) if c['id'] == 'C99')['standing'] == 'At risk')

# A control with an open POA&M item touches the basis.
ctl = next(c for c in P.controls(s) if c['control'] == 'SC-13')
expect('a control with an open POA&M item touches the basis', 'open POA&M item' in ctl['touches'] and 'POAM-2099-901' in ctl['poam'])


def case(name, change, rule, patch=None):
    s = fresh()
    change(s)
    old = P.conditions
    if patch:
        P.conditions = patch(old)
    try:
        errs = P.check(s, copy.deepcopy(dash) if 'dash' not in s else s.pop('dash'))
    finally:
        P.conditions = old
    expect(f'rejected: {name}', any(e.startswith(rule) for e in errs))


case('a condition with no owner', lambda s: s['ato']['conditions'][0].pop('owner'), '(1)')
case('a condition resting on an item the POA&M lacks', lambda s: s['ato']['conditions'][1].update(poam='POAM-2099-999'), '(1)')
# Every condition of the ATO is open, so the case closes A1, whose POAM-2028-004 is not complete.
case('a closed condition whose item is not complete',
     lambda s: s['ato']['conditions'][0].update(status='Closed', closed='2030-08-30'), '(1)')


def mislabel(old):
    def wrong(s):
        rows = old(s)
        for r in rows:
            if r['status'] == 'Open' and r['poam']:
                r.update(item_status='Delayed', standing='On track')
        return rows
    return wrong


# The case rests open condition A8 on delayed POAM-2028-004.
case('a delayed condition shown on track', lambda s: next(c for c in s['ato']['conditions'] if c['id'] == 'A8').update(poam='POAM-2028-004'), '(2)', mislabel)
case('a dashboard that does not read the controls lookup',
     lambda s: s.__setitem__('dash', {'readers': ['admin'], 'rows': [[{'search': '| inputlookup kestrel_authorization_conditions'}]]}), '(4)')
case('a dashboard open to every reader',
     lambda s: s.__setitem__('dash', {k: v for k, v in dash.items() if k != 'readers'}), '(4)')

if failed:
    sys.exit(f'{len(failed)} expectations failed: {failed}')
print('the authorization posture held and 6 broken records were rejected')
