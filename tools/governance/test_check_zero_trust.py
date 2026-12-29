"""Prove check_zero_trust.py passes the real register and rejects each broken copy.

Each case changes one thing in a deep copy of the register or its sources, and must fail
for its own reason. Entries are found by ID, and dates are built from tools/clock.json.
Run from the repository root: python tools/governance/test_check_zero_trust.py
"""
import copy, datetime, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_zero_trust as zt  # noqa: E402

REG = yaml.safe_load(open(os.path.join(HERE, 'zero-trust.yaml'), encoding='utf-8'))
SRC = zt.load_sources()
CLOCK = SRC['clock']


def ago(days):
    return CLOCK - datetime.timedelta(days=days)


def cap(d, cid):
    return next(c for p in d['reg']['pillars'] for c in p['capabilities'] if c['id'] == cid)


def entry(d, eid):
    return next(e for e in d['reg']['roadmap'] if e['id'] == eid)


def reopen(d):
    """Put capability 7.2 back below target, with ZT-02 open, as it stood before DE-3.1 was Done."""
    d['src']['board'].update({'DE-3.1': 'In Progress'})
    d['reg']['assessment']['ratings'].update({'7.2': 'partial'})
    entry(d, 'ZT-02').pop('closed', None)


CASES = {
    'a missing pillar': (lambda d: d['reg']['pillars'].pop(), '(1) the seven pillars'),
    'a capability under the wrong pillar': (lambda d: cap(d, '1.1').update(id='2.9'), 'is not numbered under pillar 1'),
    'a capability with no target outcome': (lambda d: cap(d, '4.6').update(target=[]), 'names no target outcome'),
    'a rating resting on a Manage outcome': (lambda d: cap(d, '3.5')['target'].append('CO-2.1'), 'not a Protect or Operate outcome'),
    'a rating resting on no SADD outcome': (lambda d: cap(d, '5.2')['target'].append('NE-9.9'), 'not a Protect or Operate outcome'),
    'an assessment not run this year': (lambda d: d['reg']['assessment'].update(date=ago(400)), '(2) the assessment names no assessor'),
    'an assessment in a later phase': (lambda d: d['reg']['assessment'].update(phase=max(SRC['phases']) + 1), '(2) the assessment names no assessor'),
    'an unrated capability': (lambda d: d['reg']['assessment']['ratings'].pop('4.7'), '(2) capability 4.7 has no rating'),
    'a rating above the board': (lambda d: d['src']['board'].update({'DE-1.3': 'In Progress'}), "rated target, but ['DE-1.3']"),
    'advanced with nothing advanced': (lambda d: d['reg']['assessment']['ratings'].update({'1.3': 'advanced'}), 'rated advanced'),
    'advanced on an unbuilt outcome': (lambda d: d['src']['board'].update({'ID-4.2': 'In Progress'}), 'rated advanced'),
    'an unhostable capability with no reason': (lambda d: d['reg']['not_hostable'][0].pop('why'), '(3) the capability 2.6'),
    'an unhostable capability in an unknown scope': (lambda d: d['reg']['not_hostable'][1].update(scope='The aircraft'), '(3) the capability 5.2'),
    'a gap with no roadmap entry': (lambda d: (reopen(d), d['reg']['roadmap'].remove(entry(d, 'ZT-02'))), '(4) capability 7.2 is below target and has 0'),
    'a gap with two entries': (lambda d: (reopen(d), d['reg']['roadmap'].append(dict(entry(d, 'ZT-02'), id='ZT-11', rank=11))), 'has 2 roadmap entries'),
    'an entry for a capability at target': (lambda d: (entry(d, 'ZT-02').pop('closed'), entry(d, 'ZT-02').update(capability='1.1', outcomes=['ID-1.1'])), 'which is not rated below target'),
    'an entry naming another capability\'s outcome': (lambda d: entry(d, 'ZT-04').update(outcomes=['DE-3.1']), 'must name target outcomes'),
    'an entry owned by the wrong team': (lambda d: entry(d, 'ZT-05').update(owner='Data Team'), 'not the SIP team'),
    'an entry due before the SIP finishes it': (lambda d: entry(d, 'ZT-07').update(target=datetime.date(2029, 6, 30)), 'but the SIP finishes'),
    'an unfunded entry with no risk': (lambda d: entry(d, 'ZT-08').update(funded=False), 'names no risk register entry'),
    'a broken rank': (lambda d: entry(d, 'ZT-10').update(rank=12), 'ranks must run from 1'),
    # Only open entries are ordered, so the case reopens the two it swaps.
    'a dependent ranked first': (lambda d: (entry(d, 'ZT-02').update(rank=3), entry(d, 'ZT-03').update(rank=2),
                                            entry(d, 'ZT-02').pop('closed'), entry(d, 'ZT-03').pop('closed')), 'ZT-03 ranks before ZT-02'),
    'a delivered entry left open': (lambda d: entry(d, 'ZT-02').pop('closed'), "ZT-02's outcomes are all Done"),
    'tracking with no committee': (lambda d: d['reg']['tracking'].pop('report_to'), '(5) the tracking names no committee'),
    'a SIP record missing an entry': (lambda d: d['src'].update(sip=d['src']['sip'].replace('| ZT-09 |', '| ZT-9 |')), "does not carry ZT-09"),
}

failed = []
found = zt.check(REG, SRC)
if found:
    failed.append(f'the real register should pass, but: {found}')
for name, (mutate, expect) in CASES.items():
    d = {'reg': copy.deepcopy(REG), 'src': copy.deepcopy(SRC)}
    mutate(d)
    errs = zt.check(d['reg'], d['src'])
    if not any(expect in e for e in errs):
        failed.append(f'{name}: expected {expect!r}, got {errs}')
if failed:
    sys.exit('test_check_zero_trust failed:\n  ' + '\n  '.join(failed))
print(f'test_check_zero_trust: the real register passes, and all {len(CASES)} broken copies fail for their own reason')
