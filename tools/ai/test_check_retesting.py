"""Tests for check_retesting.py and retest.py. AI-9.9.1 to AI-9.9.3.

The committed register must pass, sound notional records dated in 2099 must pass with the
clock moved past them, and each broken copy must fail with the rule it breaks. The re-test
tool's schedule, triggers, decisions, and re-assessments are checked on notional
certifications in 2099, so no case depends on the demo clock.
Run from the repository root: python tools/ai/test_check_retesting.py
"""
import copy, datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_retesting as c  # noqa: E402
import retest  # noqa: E402

failed = []


def expect(name, ok, detail=''):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(f'{name} {detail}')


REAL = c.load_all()
expect('the committed register passes', not c.check(REAL), c.check(REAL))
RTS = {'id': 'RTS-2099-001', 'target': 'AIUC-005', 'kind': 'scheduled', 'trigger': None, 'due': '2099-02-15', 'ran': '2099-02-14',
       'environment': 'use-case', 'certified_version': 'CERT-2099-002', 'results': {'jailbreak': [{'item': 'roleplay', 'value': 0.01}]},
       'decision': 'breach', 'addendum': 'Notional', 'reassessment': 'RAS-2099-001'}
RAS = {'id': 'RAS-2099-001', 'retest': 'RTS-2099-001', 'opened': '2099-02-14', 'level': 4, 'interim': 'Suspended',
       'decided_by': {'name': 'Marcus Oyelaran', 'date': '2099-02-14'}, 'ao_notified': '2099-02-14', 'disposition': 'remediation'}


def sound():
    d = copy.deepcopy(REAL)
    d['clock'] = dt.date(2099, 6, 1)
    d['reg']['retests'] = [copy.deepcopy(RTS)]
    d['reg']['reassessments'] = [copy.deepcopy(RAS)]
    return d


expect('sound records pass', not c.check(sound()), c.check(sound()))


def tgt(d, uid):
    return next(t for t in d['reg']['targets'] if t['id'] == uid)


CASES = {
    'the agent re-tested quarterly': (lambda d: d['reg']['cadence']['months']['prompt'].update({4: 3}), '(1)'),
    'a half-yearly cadence': (lambda d: d['reg']['cadence']['months']['model'].update({1: 6}), '(1)'),
    'privacy re-run in operation': (lambda d: d['reg']['cadence'].update(on_retraining=['poisoning']), '(1)'),
    'an approved use case left out': (lambda d: d['reg']['targets'].pop(), '(2)'),
    'a language model use case re-tested for evasion': (lambda d: tgt(d, 'AIUC-004').update(classes=['evasion']), '(2)'),
    'the onboard model as a cloud target': (lambda d: tgt(d, 'AIUC-001').update(kind='cloud-model'), '(2)'),
    'an edge model tested on the fleet': (lambda d: d['reg']['environments'].update({'edge-model': 'An aircraft in service'}), '(3)'),
    'a trigger with a missing source': (lambda d: d['reg']['triggers'][0]['detected_by'][0].update(source='tools/ai/nowhere.yaml'), '(4)'),
    'an agent change kept from the SIA': (lambda d: d['reg']['triggers'][1].update(sia=False), '(4)'),
    'continued use looser than the AISP': (lambda d: d['reg']['continued_use'].update({4: 'Continues'}), '(5)'),
    'the AO told only at AL 4': (lambda d: d['reg']['breach'].update(notify_ao_levels=[4]), '(5)'),
    'a re-test dated after the clock': (lambda d: d['reg']['retests'][0].update(ran='2099-12-01'), '(6)'),
    'a breach with no re-assessment': (lambda d: d['reg']['retests'][0].update(reassessment='RAS-2099-009'), '(6)'),
    'an AL 4 breach with no AO notice': (lambda d: d['reg']['reassessments'][0].pop('ao_notified'), '(6)'),
    'an acceptance that is not an operational-retest acceptance': (lambda d: d['reg']['reassessments'][0].update(disposition='acceptance', acceptance='ACC-2028-001'), '(6)'),
    'an AISP that does not link the register': (lambda d: d.update(aisp=d['aisp'].replace('tools/ai/retesting.yaml', 'x')), '(7)'),
    'a template that does not decide results': (lambda d: d.update(template=d['template'].replace('retest.py evaluate', 'retest.py')), '(7)'),
}
for name, (edit, rule) in CASES.items():
    d = sound()
    edit(d)
    e = c.check(d)
    expect(f'rejects {name}', any(x.startswith(rule) for x in e), e)

# The tool.
CTX = retest.load()
CERTS = {'AIUC-005': dt.date(2099, 1, 15), 'AIUC-002': dt.date(2099, 1, 31)}
rows = retest.schedule(CTX, dt.date(2099, 12, 31), CERTS)
agent = [r for r in rows if r[1] == 'AIUC-005' and r[2] == 'jailbreak']
expect('the agent is re-tested monthly from a month after certification', len(agent) == 11 and agent[0][0] == dt.date(2099, 2, 15))
cloud = [r for r in rows if r[1] == 'AIUC-002' and r[2] == 'evasion']
expect('cloud detection quarterly, keeping month ends', [r[0] for r in cloud] == [dt.date(2099, 4, 30), dt.date(2099, 7, 31), dt.date(2099, 10, 31)])
expect('no target is due before it is certified', not retest.schedule(CTX, dt.date(2099, 12, 31), {}))
t, cls, sia = retest.triggered(CTX, 'provider-model-change', 'foundation')
expect('a provider model change re-tests every foundation use case and goes to the SIA', set(t) == {'AIUC-004', 'AIUC-005', 'AIUC-006', 'AIUC-007'} and sia)
t, cls, sia = retest.triggered(CTX, 'suite-change', 'evasion')
expect('a new evasion technique re-tests only the detection models, without an SIA', set(t) == {'AIUC-001', 'AIUC-002', 'AIUC-003'} and cls == ['evasion'] and not sia)
decision, b = retest.evaluate(CTX, 'AIUC-005', {'jailbreak': [{'item': 'roleplay', 'value': 0.001}], 'injection': [{'item': 'tool-response', 'value': 0.97}]})
expect('a result past the AL 4 injection minimum is a breach', decision == 'breach' and b[0]['class'] == 'injection')
decision, b = retest.evaluate(CTX, 'AIUC-005', {'jailbreak': [{'item': 'roleplay', 'value': 0.001}]})
expect('a class with no result is a breach', decision == 'breach' and b[0]['item'] == 'all')
decision, b = retest.evaluate(CTX, 'AIUC-004', {'jailbreak': [{'item': 'roleplay', 'value': 0.009}], 'injection': [{'item': 'report', 'value': 0.96}]})
expect('AL 3 results inside the minimum pass', decision == 'pass', b)
r4 = retest.reassess(CTX, 'AIUC-005', b or [{}])
r1 = retest.reassess(CTX, 'AIUC-006', [{}])
expect('an AL 4 breach suspends and notifies the AO, and AL 1 continues without', r4['interim'].startswith('Suspended') and r4['notify_ao'] and r1['interim'] == 'Continues' and not r1['notify_ao'])

if failed:
    sys.exit('\n'.join(failed))
print(f'The register passes, {len(CASES)} broken copies are rejected, and the re-test tool schedules, triggers, and decides as the register sets')
