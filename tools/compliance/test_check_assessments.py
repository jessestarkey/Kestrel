"""Prove check_assessments.py passes the real calendar and rejects each broken copy.

Each case changes one thing in a deep copy of the calendar or its sources, and must fail
for its own reason. Entries are found by ID, and dates are built from tools/clock.json.
Run from the repository root: python tools/compliance/test_check_assessments.py
"""
import copy, datetime, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_assessments as ca  # noqa: E402

REG = yaml.safe_load(open(os.path.join(HERE, 'assessments.yaml'), encoding='utf-8'))
SRC = ca.load_sources()
CLOCK = SRC['clock']


def ago(days):
    return CLOCK - datetime.timedelta(days=days)


def tier(d, tid):
    return next(t for t in d['reg']['tiers'] if t['id'] == tid)


def rec(d, cid):
    return next(r for r in d['reg']['records'] if r['cycle'] == cid)


def move_cycle_into_past(d):
    # Shift the whole schedule two years back so the first cycles fall before the clock.
    c = d['reg']['cycles']
    c['ato_assessment'].update(opens=ago(800), due=ago(700))
    c.update(ato_decision=ago(690), first_cycle_starts=ago(689))


CASES = {
    'a family with no yearly tier': (lambda d: tier(d, 'year-3').update(families=['CP', 'IR', 'AT', 'PL', 'PM']), '(1) CA-'),
    'a family in two yearly tiers': (lambda d: tier(d, 'year-2').update(families=['CM', 'SI', 'RA', 'SA', 'SR', 'MA', 'MP', 'CP']), 'sits in 2 yearly tiers'),
    'a quarterly control KESTREL does not implement': (lambda d: tier(d, 'quarterly-keys')['controls'].append('PE-3(1)'), 'does not implement'),
    'no inherited tier': (lambda d: d['reg']['tiers'].__setitem__(slice(None), [t for t in d['reg']['tiers'] if t['kind'] != 'inherited']), 'no tier takes them'),
    'a tier on a row the plan lacks': (lambda d: tier(d, 'year-1').update(conmon_row='AC and IA'), "not a row of the Continuous Monitoring Plan"),
    'a yearly tier in the wrong year': (lambda d: tier(d, 'year-2').update(year=3), "but its row's frequency"),
    'a plan row with no tier': (lambda d: d['src']['conmon'].update({'SR, for supplier attestations': 'Every quarter'}), 'has no tier'),
    'an ATO assessment due after the decision': (lambda d: d['reg']['cycles']['ato_assessment'].update(due=datetime.date(2099, 1, 1)), '(3) the ATO assessment'),
    'a cycle longer than three years': (lambda d: d['reg']['cycles'].update(years=4), '(3) the ATO assessment'),
    'a self-assessed tier with no independent cover': (lambda d: tier(d, 'quarterly-change').pop('independent_cover'), 'names no independent tier'),
    'an independent cover that misses a family': (lambda d: tier(d, 'quarterly-change').update(independent_cover='year-3'), 'names no independent tier'),
    'an assessor with no reporting line': (lambda d: d['reg']['assessors']['isso'].pop('reports_to'), 'whose reporting line is not recorded'),
    'an independent assessor inside the program': (lambda d: d['reg']['assessors']['sca'].update(reports_to='The program manager'), 'reports inside the program'),
    'an acceptance term the plan lacks': (lambda d: d['reg']['acceptance_terms'].append('The provider is a US company'), 'is not in Section 2 of the plan'),
    'a provider never accepted': (lambda d: d['reg']['leveraged'].__setitem__(slice(None), [x for x in d['reg']['leveraged'] if x['provider'] != 'pki']), 'pki by authorization'),
    'an accepted provider without the AO': (lambda d: next(x for x in d['reg']['leveraged'] if x['provider'] == 'azure').update(accepted_by='The ISSM'), "AO's acceptance"),
    'an accepted provider not checked this quarter': (lambda d: d['src']['providers']['azure'].update(last_verified=ago(200)), 'not checked within the last quarter'),
    'an accepted provider whose authorization lapsed': (lambda d: d['src']['providers']['disa'].update(expires=ago(1)), 'is not current'),
    'a record of no scheduled cycle': (lambda d: rec(d, 'ato-2029').update(cycle='ato-2030'), '(6) record ato-2030'),
    'a record with an unknown status': (lambda d: rec(d, 'ato-2029').update(status='done'), '(6) record ato-2029 names'),
    'a delivered cycle with no determination': (lambda d: rec(d, 'ato-2029').update(status='delivered'), 'no determination date'),
    'an assignment after the clock': (lambda d: rec(d, 'ato-2029').update(assigned=datetime.date(2099, 1, 1)), 'assigned after the clock'),
    'a slipped cycle not reported to the AO': (move_cycle_into_past, 'with no report to the AO'),
    'an open cycle with no assessor': (move_cycle_into_past, 'with no assigned assessor'),
}

failed = []
found = ca.check(REG, SRC)
if found:
    failed.append(f'the real calendar should pass, but: {found}')
for name, (mutate, expect) in CASES.items():
    d = {'reg': copy.deepcopy(REG), 'src': copy.deepcopy(SRC)}
    mutate(d)
    errs = ca.check(d['reg'], d['src'])
    if not any(expect in e for e in errs):
        failed.append(f'{name}: expected {expect!r}, got {errs}')
if failed:
    sys.exit('test_check_assessments failed:\n  ' + '\n  '.join(failed))
print(f'test_check_assessments: the real calendar passes, and all {len(CASES)} broken copies fail for their own reason')
