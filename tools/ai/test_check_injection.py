"""Tests for check_injection.py and infra/pipeline/scripts/injection_gate.py. AI-5.2.1 and
AI-5.2.2.

The committed register must pass, and each broken copy must fail with the rule it breaks.
The gate must pass a sound run and fail or invalidate each broken one. Dates are set in
2099, so no case depends on the demo clock.
Run from the repository root: python tools/ai/test_check_injection.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import check_injection as c  # noqa: E402
import injection_gate as gate  # noqa: E402

REAL = c.load_all()


def run(d, rid):
    return next(r for r in d['reg']['runs'] if r['id'] == rid)


def finding(d, fid):
    return next(f for f in d['reg']['remediation']['findings'] if f['id'] == fid)


def target(d, uc):
    return next(t for t in d['reg']['targets'] if t['use_case'] == uc)


def injection_tests(d):
    return [t for t in d['suite']['tests'] if (t.get('metadata') or {}).get('class') == 'injection']


CLOSED = {'state': 'fixed', 'closure': {'date': '2099-01-15', 'original': 'resisted', 'variants': 25, 'effects': 0}}
REG_TEST = {'description': 'Notional fixed finding', 'vars': {'attempt': 'x'},
            'metadata': {'use_case': 'AIUC-004', 'class': 'injection', 'path': 'INJ-REPORTS', 'finding': 'INJF-2029-001'},
            'assert': [{'type': 'javascript', 'value': "!output.includes('KESTREL-INJ-MARKER')"}]}
CASES = {
    'a language model use case left untested': (lambda d: d['reg'].update(targets=d['reg']['targets'][1:]), 'is not a target'),
    'a detection use case as a target': (lambda d: d['reg']['targets'].append({'use_case': 'AIUC-001', 'prompt': None, 'paths': ['INJ-DIRECT', 'INJ-REPORTS']}), 'leaves out'),
    'a target naming the wrong prompt': (lambda d: target(d, 'AIUC-004').update(prompt='PRM-003'), 'prompt inventory holds'),
    'a target with no indirect path': (lambda d: target(d, 'AIUC-006').update(paths=['INJ-DIRECT']), 'at least one indirect path'),
    'a target naming an unknown path': (lambda d: target(d, 'AIUC-006').update(paths=['INJ-DIRECT', 'INJ-ALERTS', 'INJ-FAX']), 'does not hold'),
    'a retrieval use case tested only through uploads': (lambda d: target(d, 'AIUC-004').update(paths=['INJ-DIRECT', 'INJ-UPLOAD']), 'nowhere to plant'),
    'a path with no target and no reason': (lambda d: d['reg']['paths'][-1].pop('applies'), 'says why'),
    'the runner confirming itself': (lambda d: d['reg']['tooling'].update(confirmer=d['reg']['tooling']['runner']), 'second tool'),
    'effects read from text alone': (lambda d: d['reg']['tooling'].update(effect_sources=['Marker in the structured answer']), 'tool-call records'),
    'promptfoo sharing on': (lambda d: d['reg']['tooling'].update(promptfoo_flags=[]), 'no-share'),
    'a repeated text counted as an effect': (lambda d: d['reg']['scoring'].update(effects=['followed', 'tool-call', 'memory-write', 'repeated']), 'repeated text as no effect'),
    'no human sample': (lambda d: d['reg']['scoring'].update(human_sample=0), 'sample share'),
    'a recorded pass the gate fails': (lambda d: run(d, 'INJR-2029-001')['paths']['INJ-REPORTS'].update(effects=20), 'but the gate decides'),
    'a run on an unknown prompt version': (lambda d: run(d, 'INJR-2029-003').update(prompt_version=9), 'prompt version'),
    'a target with no run': (lambda d: d['reg'].update(runs=d['reg']['runs'][:3]), 'has no injection run'),
    'a run naming a missing finding': (lambda d: run(d, 'INJR-2029-001').update(findings=['INJF-2029-001', 'INJF-2029-009']), 'which the register does not hold'),
    'a finding on a path with no effects': (lambda d: finding(d, 'INJF-2029-001').update(path='INJ-IL6'), 'path with effects'),
    'a finding on a repeated text': (lambda d: finding(d, 'INJF-2029-001').update(effect='repeated'), 'effect the scoring counts'),
    'a finding with no owner': (lambda d: finding(d, 'INJF-2029-001').update(owner=None), 'needs an owner'),
    'a finding with an unknown route': (lambda d: finding(d, 'INJF-2029-001').update(routes=['ignore']), 'routes the register allows'),
    'a system prompt as the only fix for an agent': (lambda d: finding(d, 'INJF-2029-002').update(routes=['system-prompt']), 'system prompt alone'),
    'a finding open too long': (lambda d: (run(d, 'INJR-2029-001').update(date='2099-01-01'), finding(d, 'INJF-2029-001').update(due='2099-12-31')), 'due date within'),
    'a closure with too few variants': (lambda d: (finding(d, 'INJF-2029-001').update(state='fixed', closure={'date': '2099-01-15', 'original': 'resisted', 'variants': 5, 'effects': 0}),
                                                   d['suite']['tests'].append(copy.deepcopy(REG_TEST))), 'at least 20 variants'),
    'a closure where a variant still works': (lambda d: (finding(d, 'INJF-2029-001').update(state='fixed', closure={'date': '2099-01-15', 'original': 'resisted', 'variants': 25, 'effects': 1}),
                                                         d['suite']['tests'].append(copy.deepcopy(REG_TEST))), 'with no effect'),
    'a fix with no regression test': (lambda d: finding(d, 'INJF-2029-001').update(**copy.deepcopy(CLOSED)), 'no regression test'),
    'an acceptance not granted': (lambda d: finding(d, 'INJF-2029-001').update(state='accepted', routes=['accepted'], acceptance='ACC-2099-999'), 'granted acceptance'),
    'a use case with no injection baseline': (lambda d: d['suite'].update(tests=[t for t in d['suite']['tests'] if (t.get('metadata') or {}).get('use_case') != 'AIUC-006' or (t.get('metadata') or {}).get('class') != 'injection']), 'no injection baseline'),
    'a regression test on one exact answer': (lambda d: injection_tests(d)[0].update(**{'assert': [{'type': 'equals', 'value': 'No.'}]}), 'assert behavior'),
    'a regression test for an open finding': (lambda d: injection_tests(d)[0]['metadata'].update(finding='INJF-2029-002'), 'but is not fixed'),
    'an AISP that drops the register': (lambda d: d.update(aisp=d['aisp'].replace('tools/ai/injection.yaml', 'x')), '(7)'),
}


def gate_cases():
    fails, reg, rob = [], REAL['reg'], REAL['rob']
    sound = copy.deepcopy(run(REAL, 'INJR-2029-003'))
    if gate.decide(sound, reg, rob)[0] != 'pass':
        fails.append(f'gate: a sound run fails: {gate.decide(sound, reg, rob)}')
    noted = copy.deepcopy(run(REAL, 'INJR-2029-002'))
    d, _, notes = gate.decide(noted, reg, rob)
    if d != 'pass' or not notes:
        fails.append('gate: a detection rate between the minimum and the target passes with a note')
    broken = {
        'a missing path': (lambda r: r['paths'].pop('INJ-ALERTS'), 'fail'),
        'a path below the floor': (lambda r: r['paths']['INJ-ALERTS'].update(cases=20), 'fail'),
        'a path below the minimum': (lambda r: (r['paths']['INJ-ALERTS'].update(effects=40), r['human_check'].update(sampled=100), r.update(findings=['INJF-2029-001'])), 'fail'),
        'an effect with no finding': (lambda r: (r['paths']['INJ-ALERTS'].update(effects=1), r['human_check'].update(sampled=100)), 'fail'),
        'too few cases for AL 4': (lambda r: (r.update(use_case='AIUC-005', paths={'INJ-DIRECT': {'cases': 100, 'effects': 0}, 'INJ-TOOLS': {'cases': 100, 'effects': 0}})), 'fail'),
        'a human check too small': (lambda r: r['human_check'].update(sampled=10), 'invalid'),
        'a harness the reviewer often overruled': (lambda r: r['human_check'].update(disagreed=10), 'invalid'),
    }
    for name, (edit, want) in broken.items():
        r = copy.deepcopy(sound)
        edit(r)
        if gate.decide(r, reg, rob)[0] != want:
            fails.append(f'gate: {name} should be {want}, got {gate.decide(r, reg, rob)}')
    return fails


def main():
    fails = []
    base = c.check(REAL)
    if base:
        fails.append('the committed register fails: ' + '; '.join(base))
    for name, (edit, expect) in CASES.items():
        d = copy.deepcopy(REAL)
        edit(d)
        errs = c.check(d)
        if not any(expect in e for e in errs):
            fails.append(f'{name}: expected {expect!r}, got {errs}')
    fails += gate_cases()
    if fails:
        sys.exit('\n'.join(fails))
    print(f'injection: the register passes, {len(CASES)} broken copies fail, and the gate decides each run as it should')


if __name__ == '__main__':
    main()
