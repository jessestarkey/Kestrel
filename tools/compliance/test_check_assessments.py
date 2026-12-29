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


def plan(d, pid='SAP-2029-01'):
    return next(p for p in d['reg']['plans'] if p['id'] == pid)


def revision(**over):
    r = {'id': 'SAP-2029-01-R1', 'date': ago(2), 'trigger': 'retailoring', 'ref': 'A notional CCSD change', 'approved': {'by': 'The government AO', 'date': ago(1)}}
    r.update(over)
    return r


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
    'a delivered cycle with no determination': (lambda d: rec(d, 'ato-2029').pop('determination'), 'no determination date'),
    'an assignment after the clock': (lambda d: rec(d, 'ato-2029').update(assigned=datetime.date(2099, 1, 1)), 'assigned after the clock'),
    'a slipped cycle not reported to the AO': (lambda d: rec(d, 'ato-2029').pop('reported_to_ao'), 'with no report to the AO'),
    'an open cycle with no assessor': (lambda d: d['reg']['records'].remove(rec(d, 'year-1-2029')), 'with no assigned assessor'),
    # RK-1.5.1 to RK-1.5.3, the Security Assessment Plan.
    'no plan at all': (lambda d: d['reg'].update(plans=[]), 'no Security Assessment Plan'),
    'a plan by an assessor not independent': (lambda d: plan(d).update(authored_by='isso'), 'independent assessor'),
    'a plan with no delivery on file': (lambda d: plan(d).update(delivery='evidence/RK/RK-1/RK-1.5/RK-1.5.1/missing.md'), 'delivery record'),
    'a review without the PMO ISSE': (lambda d: plan(d)['review'].update(by=['Marcus Oyelaran, ISSM']), 'the PMO ISSE review'),
    'an approval by the ISSM': (lambda d: plan(d)['approval'].update(by='The ISSM'), "on its author's recommendation"),
    'a review before the delivery': (lambda d: plan(d).update(delivered=datetime.date(2028, 12, 20)), 'in that order'),
    'an approval after fieldwork opens': (lambda d: (plan(d)['review'].update(date=datetime.date(2029, 1, 3)),
                                                     plan(d)['approval'].update(date=datetime.date(2029, 1, 4))), 'not before its fieldwork opens'),
    'a plan missing the fleet': (lambda d: plan(d)['scope']['environments'].pop('fleet'), 'the fleet environment'),
    'a fleet reached on a live aircraft': (lambda d: plan(d)['scope']['environments'].update(fleet='A live aircraft on the flight line'), 'spares and the simulator'),
    'a plan that never tests': (lambda d: plan(d)['procedures'].update(methods=['examine', 'interview']), 'examine, interview, and test'),
    'a local procedure for a removed control': (lambda d: plan(d)['procedures']['local'].append('SI-8'), 'which KESTREL does not implement'),
    'a team with no lead assessor': (lambda d: plan(d)['team']['roles'].pop(0), 'a lead assessor'),
    'phases that leave a gap': (lambda d: plan(d)['phases'][1].update(opens=datetime.date(2029, 5, 6)), 'without a gap'),
    'a revision with no known trigger': (lambda d: plan(d)['revisions'].append(revision(trigger='whim')), 'names no known trigger'),
    'a material change outside the triggers': (lambda d: plan(d)['revisions'].append(revision(trigger='material-change', ref='new-paint')), 'no reauthorization trigger'),
    'a revision not approved by the AO': (lambda d: plan(d)['revisions'].append(revision(approved={'by': 'The SCA', 'date': ago(1)})), 'approved again by the AO'),
    'a re-approval more than a year out': (lambda d: plan(d).update(reapproval_due=datetime.date(2031, 3, 1)), 'more than twelve months'),
    'a re-approval date passed': (lambda d: plan(d).update(reapproval_due=ago(1)), 'passed its re-approval date'),
    'an SCTM scope changed since review': (lambda d: d['src']['sctm'].update({'AC-2(99)': 'System-Specific'}), "implemented scope changed"),
    'a scope recorded for another plan': (lambda d: d['src']['scope'].update({'for': 'SAP-2029-09'}), 'must record the scope reviewed'),
    'a requested revision past the AO due date': (lambda d: plan(d)['revisions'][-1]['requested'].update(ao_due=ago(1)), 'with no approval by the AO'),
    'a requested revision that names a different change': (lambda d: plan(d)['revisions'][-1]['scope_change'].update(implemented_add=['IA-12(4)']), "implemented scope changed"),
    'a requested revision with no trigger': (lambda d: plan(d)['revisions'][-1].update(trigger='whim'), 'names no known trigger and record'),
    'a cycle no plan governs': (lambda d: (d['reg']['plan_revision'].update(lookahead_days=400), plan(d).update(reapproval_due=datetime.date(2029, 6, 30))),
                                'with no approved plan governing it'),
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
print(f'test_check_assessments: the real calendar and plan pass, and all {len(CASES)} broken copies fail for their own reason')
