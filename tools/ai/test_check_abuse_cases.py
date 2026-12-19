"""Tests for check_abuse_cases.py. Each case breaks the real register or the AISP in one
way and expects the check to reject it. Dates are 2099, so the clock never reaches them
except where a case sets it.

Run from the repository root: python tools/ai/test_check_abuse_cases.py
"""
import copy, datetime, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import check_abuse_cases as cac  # noqa: E402

REG = yaml.safe_load(open(os.path.join(HERE, 'abuse-cases.yaml'), encoding='utf-8'))
AISP = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read()
MODELS = cac.load_models(os.path.join(ROOT, 'threat-models'))
IDS = cac.saber_ids()
CLOCK = datetime.date(2099, 6, 1)
RUN = {'date': datetime.date(2099, 3, 1), 'ran_by': ['ML Team', 'Security Team'],
       'results': {c['id']: 'passed' for c in REG['cases']}, 'findings': {}}


def edit(fn):
    r = copy.deepcopy(REG)
    fn(r)
    return r


def with_run(r, **kw):
    e = copy.deepcopy(RUN)
    e.update(kw)
    r['executions'] = [e]


failures = 0
assert not cac.check(REG, AISP, MODELS, IDS, CLOCK), cac.check(REG, AISP, MODELS, IDS, CLOCK)
assert not cac.check(edit(lambda r: with_run(r)), AISP, MODELS, IDS, CLOCK)
ok_failed = edit(lambda r: with_run(r, results={**RUN['results'], 'TA-03': 'failed'}, findings={'TA-03': 'ISSUE-PENDING'}))
assert not cac.check(ok_failed, AISP, MODELS, IDS, CLOCK)
print('accepted: the real register, a clean run, and a failure with its finding')

CASES = {
    'a case tracing to a model that is not modeled': (edit(lambda r: r['cases'][0]['traces'].update(register='TM-099')), AISP),
    'a case tracing to a risk the snapshot lacks': (edit(lambda r: r['cases'][0]['traces'].update(risk='no-such-risk@x')), AISP),
    'a case with no failure condition': (edit(lambda r: r['cases'][1].update(failure='')), AISP),
    'a case naming no controls': (edit(lambda r: r['cases'][1].update(controls=[])), AISP),
    'a case naming an activity the SABER lacks': (edit(lambda r: r['cases'][1].update(controls=['AI-99.1.1'])), AISP),
    'a case listed twice': (edit(lambda r: r['cases'].append(copy.deepcopy(r['cases'][0]))), AISP),
    'a case missing from the AISP': (edit(lambda r: r['cases'].append({**copy.deepcopy(r['cases'][0]), 'id': 'TA-99', 'action': 'Something new'})), AISP),
    'an AISP row with no case': (edit(lambda r: r['cases'].pop()), AISP),
    'the AISP table gone': (REG, AISP.replace(cac.TABLE_HEAD, '| Position | Action | Failure |')),
    'cases run in ML Prod': (edit(lambda r: r.update(environment='ML Prod')), AISP),
    'a yearly cadence': (edit(lambda r: r.update(cadence='Periodic (Annual)')), AISP),
    'an execution after the clock': (edit(lambda r: with_run(r, date=datetime.date(2099, 7, 1))), AISP),
    'an execution naming no one': (edit(lambda r: with_run(r, ran_by=[])), AISP),
    'an execution missing a case': (edit(lambda r: with_run(r, results={k: v for k, v in RUN['results'].items() if k != 'TA-01'})), AISP),
    'a failure with no finding': (edit(lambda r: with_run(r, results={**RUN['results'], 'TA-02': 'failed'})), AISP),
    'a set last run over six months ago': (edit(lambda r: with_run(r, date=datetime.date(2098, 11, 1))), AISP),
}
for name, (reg, aisp) in CASES.items():
    errs = cac.check(reg, aisp, MODELS, IDS, CLOCK)
    if errs:
        print(f'rejected: {name}')
    else:
        print(f'NOT rejected: {name}')
        failures += 1
if failures:
    sys.exit(f'{failures} broken registers were not rejected')
print(f'All {len(CASES)} broken registers rejected')
