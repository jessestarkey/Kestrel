"""Prove prerequisites.py makes each decision Governance Program Charter Section 7 requires.

Each case builds a small notional directory, runs the decider, and checks the decision the
case is about. The dates are fixed, so no case depends on the day it runs.
Run from the repository root: python infra/identity/test_prerequisites.py
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prerequisites import decide

NOW = '2028-07-01'
CURRENT = {'rules-of-behavior': {'version': '1.0', 'effective': '2028-06-30'}}


SEQ = iter(range(1000000000, 2000000000))


def acct(sam, signed=None, version='1.0', holds='', **kw):
    a = {'sam': sam, 'dod_id': str(next(SEQ)), 'enabled': True, 'tier0': False,
         'records': {'rules-of-behavior': f'{version};{signed};KSD-100'} if signed else {}, 'holds': holds}
    a.update(kw)
    return a


def run(accounts, now=NOW, current=CURRENT):
    return decide({'now': now, 'current': current, 'accounts': accounts})


failed = []


def case(name, ok):
    print(f"{'ok' if ok else 'FAILED'}: {name}")
    if not ok:
        failed.append(name)


r = run([acct('ana', '2028-06-20')])
case('a current record needs nothing', not any(r.values()))

r = run([acct('ben', '2027-08-01')])
case('a record due in 30 days is reminded', [x['days_left'] for x in r['remind']] == [30] and not r['hold'])

r = run([acct('cal', '2027-07-15')])
case('a record due in 13 days is not reminded again', not r['remind'] and not r['hold'])

r = run([acct('dee', '2027-07-01')])
case('a record a year and a day old is held', [x['hold'] for x in r['hold']] == ['rules-of-behavior'])

r = run([acct('eve')])
case('an enabled account with no record is held', len(r['hold']) == 1 and 'no rules of behavior' in r['hold'][0]['reason'])

r = run([acct('fay', enabled=False)])
case('a staged account is left alone', not any(r.values()))

v2 = {'rules-of-behavior': {'version': '2.0', 'effective': '2028-05-31'}}
r = run([acct('gus', '2028-05-20')], current=v2)
case('a superseded version is held 30 days after the new one takes effect', len(r['hold']) == 1)

r = run([acct('hal', '2028-06-10', version='2.0')], current=v2)
case('the new version clears the revision window', not r['hold'])

pending = {'rules-of-behavior': {'version': '2.0', 'effective': 'DATE-PENDING'}}
r = run([acct('ida', '2028-05-20')], current=pending)
case('a version not yet in effect starts no revision window', not r['hold'])

r = run([acct('jon', '2028-06-25', enabled=False, holds='rules-of-behavior:2028-06-20')])
case('a signed record releases its hold and re-enables the account',
     r['release'] == [{'sam': 'jon', 'person': r['release'][0]['person'], 'tier0': False, 'cleared': ['rules-of-behavior'],
                       'remaining': '', 'enable': True}])

r = run([acct('kim', '2028-06-25', enabled=False, holds='rules-of-behavior:2028-06-20 rules-of-behavior-violation:2028-06-21')])
case('a violation hold keeps the account disabled after a release', len(r['release']) == 1 and not r['release'][0]['enable']
     and r['release'][0]['remaining'] == 'rules-of-behavior-violation:2028-06-21')

r = run([acct('lou', '2027-01-01', enabled=False, holds='rules-of-behavior:2028-06-01')])
case('a hold 30 days old is referred', [x['sam'] for x in r['refer']] == ['lou'] and not r['hold'])

user = acct('max', '2027-06-01', dod_id='1234567890')
tier0 = acct('t0-max', None, dod_id='1234567890', tier0=True)
r = run([user, tier0])
case('a lapse holds the tier account too, marked for a Tier 0 task',
     sorted((x['sam'], x['tier0']) for x in r['hold']) == [('max', False), ('t0-max', True)])

r = run([acct('ned', '2028-06-20', dod_id='1234567891'), acct('t0-ned', None, dod_id='1234567891', tier0=True)])
case("a tier account follows its person's record", not r['hold'])

bad = acct('oli')
bad['records'] = {'rules-of-behavior': 'signed it'}
r = run([bad])
case('an unreadable record is reported and held', len(r['invalid']) == 1 and len(r['hold']) == 1)

r = run([acct('pat', None, enabled=False, holds='rules-of-behavior-violation:2028-06-20')])
case('a violation hold alone is never released by the sweep', not r['release'])

if failed:
    sys.exit(f'{len(failed)} cases failed: {", ".join(failed)}')
print('every prerequisite decision matched')
