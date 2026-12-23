"""Tests for check_ai_abuse.py. AI-9.4.1 and AI-9.4.2.

The committed registers must pass, and each broken copy must fail with the rule it breaks.
Run from the repository root: python infra/detection/test_check_ai_abuse.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_ai_abuse as c  # noqa: E402

REAL = c.load_all()


def det(d, did):
    return next(x for x in d['reg']['detectors'] if x['id'] == did)


CASES = {
    'a detector left out': (lambda d: d['reg']['detectors'].remove(det(d, 'output-guard')), 'output-guard detector'),
    'a detector with no owner': (lambda d: det(d, 'quota').pop('owner'), 'names its owning outcome'),
    'a marker the gateway never writes': (lambda d: det(d, 'extraction').update(marker='extraction score for'), 'writes no'),
    'verdicts keyed to the API alone': (lambda d: d['reg'].update(keys=['ApiId']), 'keyed to the principal'),
    'an escalation with no detection': (lambda d: d['reg']['escalation'][0].update(detection='Nothing raises this'), 'which no detection raises'),
    'a severity that differs': (lambda d: d['reg']['escalation'][0].update(severity='low'), 'severity is'),
    'an unknown runbook': (lambda d: d['reg']['escalation'][0]['runbooks'].update(default='AR-99'), 'the IRP does not hold'),
    'a pattern not written down': (lambda d: d['reg']['escalation'][0].pop('pattern'), 'writes its pattern down'),
    'a detection the register lacks': (lambda d: d['reg']['escalation'].pop(), 'is not an escalation'),
    'a detection missing a verdict': (lambda d: d['dets'][0].update(search=d['dets'][0]['search'].replace('output caller', 'x')), 'does not read output caller'),
    'a detection naming no runbook': (lambda d: d['dets'][0].update(search=d['dets'][0]['search'].replace('runbook=', 'book=')), 'names no runbook'),
    'a drilldown with no records': (lambda d: d['dets'][0].update(drilldown={'name': 'x', 'search': 'index=app'}), 'drilldown'),
    'a handoff to no queue': (lambda d: d['reg']['handoff'].update(queue='nobody'), 'defined queue'),
    'evidence with no query history': (lambda d: d['reg'].update(evidence=['Notes']), 'query history'),
    'no AISP pointer': (lambda d: d.update(aisp=d['aisp'].replace('infra/detection/ai-abuse.yaml', 'x')), '(6)'),
}


def main():
    errs = c.check(REAL)
    assert not errs, errs
    for name, (break_it, want) in CASES.items():
        d = copy.deepcopy(REAL)
        break_it(d)
        got = c.check(d)
        assert any(want in e for e in got), f'{name}: wanted "{want}", got {got}'
    print(f'Production abuse monitoring tests: the registers pass, and {len(CASES)} broken copies fail as they should')


if __name__ == '__main__':
    main()
