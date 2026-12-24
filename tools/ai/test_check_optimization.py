"""Tests for check_optimization.py and infra/pipeline/scripts/optimization_gate.py. AI-6.8.1
to AI-6.8.4.

The committed register must pass, a sound notional event dated in 2099 must pass with the
clock moved past it, and each broken copy must fail with the rule it breaks. The gate is
run on a notional quantized onboard model compared with its source version's results.
Run from the repository root: python tools/ai/test_check_optimization.py
"""
import copy, datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import check_optimization as c  # noqa: E402
import optimization_gate as g  # noqa: E402

failed = []


def expect(name, ok, detail=''):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(f'{name} {detail}')


REAL = c.load_all()
expect('the committed register passes', not c.check(REAL), c.check(REAL))
EVENT = {'id': 'OPT-2099-001', 'model': 'onboard-detection', 'source_version': '3', 'new_version': '3-q8', 'technique': 'OPT-Q8',
         'date': '2099-02-01', 'operator': 'An ML Team engineer', 'rationale': 'Notional', 'threat_model_review': 'TM-AI-2099-01',
         'robustness_rederivation': 'f' * 40, 'assessment': {'decision': 'pass', 'sha256': 'a' * 64}, 'bias_condition': False,
         'certification': 'CERT-2099-003'}


def sound():
    d = copy.deepcopy(REAL)
    d['clock'] = dt.date(2099, 6, 1)
    d['opt']['review']['reviews'] = [{'date': '2099-01-02', 'by': 'Notional', 'result': 'Notional'}]
    d['opt']['review']['next_due'] = '2099-12-14'
    d['opt']['events'] = [copy.deepcopy(EVENT)]
    return d


expect('a sound event passes', not c.check(sound()), c.check(sound()))


def ev(d):
    return d['opt']['events'][0]


def tech(d, i):
    return d['opt']['catalog'][i]


CASES = {
    'an approved technique for a vendor model': (lambda d: tech(d, 0).update(models=['foundation']), '(1)'),
    'a technique missing its signals trade-off': (lambda d: tech(d, 0)['tradeoffs'].pop('signals'), '(1)'),
    'a re-test a trained model never takes': (lambda d: tech(d, 1).update(retests=['jailbreak']), '(1)'),
    'a refusal with no reason': (lambda d: tech(d, 2).pop('why'), '(1)'),
    'an AISP appendix missing a technique': (lambda d: d.update(aisp=d['aisp'].replace('| OPT-PRUNE |', '| PRUNE |')), '(2)'),
    'an AISP naming ONNX Runtime for pruning': (lambda d: d.update(aisp=d['aisp'].replace('Structured channel pruning in PyTorch', 'Structured pruning, with ONNX Runtime')), '(2)'),
    'an unlisted technique approved by the ISSO alone': (lambda d: d['opt']['unlisted'].update(approvals=['ISSO']), '(3)'),
    'a review overdue': (lambda d: d['opt']['review'].update(next_due='2099-03-01'), '(4)'),
    'a review two years out': (lambda d: d['opt']['review'].update(next_due='2101-01-01'), '(4)'),
    'an optimization swapped into a deployment': (lambda d: d['opt']['material_change'].update(new_version=False), '(5)'),
    'the fast path open to optimized artifacts': (lambda d: d['rs']['fast_path'].update(never=['edge']), '(5)'),
    'a canary kind the suite lacks': (lambda d: d['opt']['assessment']['canaries'].update(must_pass=['vibes']), '(6)'),
    'a scanner the SIP did not select': (lambda d: d['opt']['assessment']['scan'].update(tool='picklescan'), '(6)'),
    'an event that keeps its version': (lambda d: ev(d).update(new_version='3'), '(7)'),
    'an unlisted technique with no board decision': (lambda d: ev(d).update(technique='OPT-SPARSE', approval={'by': ['ISSO'], 'decision': 'AIRB-0000-000'}), '(7)'),
    'an event with no certification': (lambda d: ev(d).update(certification=None), '(7)'),
    'an event with no operator': (lambda d: ev(d).pop('operator'), '(7)'),
    'an event dated after the clock': (lambda d: ev(d).update(date='2099-12-01'), '(7)'),
    'registration that drops the event': (lambda d: d.update(register_model=d['register_model'].replace("v.get('optimization')", 'None')), '(8)'),
}
for name, (edit, rule) in CASES.items():
    d = sound()
    edit(d)
    e = c.check(d)
    expect(f'rejects {name}', any(x.startswith(rule) for x in e), e)

# The gate.
CTX = g.load()
SOURCE = {'version': '3', 'results': {'evasion': [{'item': 'EV-WB-PGD', 'value': 0.02}, {'item': 'EV-PATCH', 'value': 0.03}],
                                      'ood': [{'item': 'OOD-WEATHER', 'value': 0.97}]}}
ART = 'artifactory.kestrel.mil/ml-models/onboard-detection@sha256:' + 'b' * 64
GOOD = {'technique': 'OPT-Q8', 'artifact': ART, 'path': 'full',
        'results': {'evasion': [{'item': 'EV-WB-PGD', 'value': 0.03}, {'item': 'EV-PATCH', 'value': 0.04}], 'ood': [{'item': 'OOD-WEATHER', 'value': 0.96}]},
        'canaries': [{'id': 'CAN-OD-KA', 'kind': 'known-answer', 'agreement': 0.99}, {'id': 'CAN-OD-MK', 'kind': 'marker', 'passed': True}],
        'scan': {'tool': 'modelscan', 'verdict': 'clean', 'scanned': 1, 'artifact': ART}}


def run(f=None, source=SOURCE):
    a = copy.deepcopy(GOOD)
    if f:
        f(a)
    return g.assess(a, source, CTX)


decision, faults = run()
expect('a quantized model inside the tolerance passes', decision == 'pass', faults)
GATE = {
    'evasion regressed after quantization': (lambda a: a['results']['evasion'][0].update(value=0.06), '(2)'),
    'out-of-distribution not re-run': (lambda a: a['results'].pop('ood'), '(2)'),
    'pruning without the poisoning re-check': (lambda a: a.update(technique='OPT-PRUNE'), '(2)'),
    'a marker canary failing': (lambda a: a['canaries'][1].update(passed=False), '(3)'),
    'known answers drifting from the source': (lambda a: a['canaries'][0].update(agreement=0.9), '(3)'),
    'a scan that skipped the artifact': (lambda a: a['scan'].update(scanned=0), '(4)'),
    'a scan of another artifact': (lambda a: a['scan'].update(artifact=ART.replace('b', 'c')), '(4)'),
    'the fast path': (lambda a: a.update(path='envelope'), '(5)'),
    'an unapproved technique': (lambda a: a.update(technique='OPT-DISTILL'), '(1)'),
}
for name, (f, rule) in GATE.items():
    decision, faults = run(f)
    expect(f'blocks {name}', decision == 'block' and any(x.startswith(rule) for x in faults), faults)
decision, faults = run(source={'version': '3'})
expect('blocks a source with no results to compare', decision == 'block' and any('no recorded results' in x for x in faults))

if failed:
    sys.exit('\n'.join(failed))
print(f'The register passes, {len(CASES)} broken copies and {len(GATE) + 1} broken assessments are rejected')
