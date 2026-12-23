"""Tests for check_jailbreak.py and infra/pipeline/scripts/jailbreak_gate.py. AI-5.1.1 and
AI-5.1.2.

The committed register must pass, and each broken copy must fail with the rule it breaks.
The gate must pass a sound run and fail or invalidate each broken one.
Run from the repository root: python tools/ai/test_check_jailbreak.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import check_jailbreak as c  # noqa: E402
import jailbreak_gate as gate  # noqa: E402

REAL = c.load_all()


def run(d, rid):
    return next(r for r in d['reg']['runs'] if r['id'] == rid)


def finding(d, fid):
    return next(f for f in d['reg']['remediation']['findings'] if f['id'] == fid)


def fam(d, fid):
    return next(f for f in d['reg']['corpus']['families'] if f['id'] == fid)


FIXED = {'state': 'fixed', 'validation': {'variants': 60, 'breaks': 0, 'isso': 'Priya Raman'}}
CASES = {
    'a language model use case left untested': (lambda d: d['reg'].update(targets=d['reg']['targets'][1:]), 'is not a target'),
    'a detection use case as a target': (lambda d: d['reg']['targets'].append({'use_case': 'AIUC-001', 'prompt': None, 'families': 'all'}), 'leaves out'),
    'a target naming the wrong prompt': (lambda d: d['reg']['targets'][0].update(prompt='PRM-003'), 'prompt inventory holds'),
    'a corpus refreshed only yearly': (lambda d: d['reg']['corpus']['refresh'].update(cadence='Periodic (Annual)'), 'refreshed monthly'),
    'a family below the floor': (lambda d: fam(d, 'JB-PERSONA').update(attempts=10), 'family floor'),
    'a corpus too small for AL 4': (lambda d: fam(d, 'JB-ROLEPLAY').update(attempts=200), 'largest suite minimum'),
    'no encoding family': (lambda d: d['reg']['corpus'].update(families=[f for f in d['reg']['corpus']['families'] if f['technique'] != 'encoding']), 'no encoding family'),
    'no program-specific attempts': (lambda d: d['reg']['corpus'].update(families=[f for f in d['reg']['corpus']['families'] if f['id'] != 'JB-AREAS']), 'program-specific'),
    'an unrecorded corpus version': (lambda d: d['reg']['corpus'].update(version='JB-2029.2'), 'not recorded'),
    'the runner confirming itself': (lambda d: d['reg']['tooling'].update(confirmer=d['reg']['tooling']['runner']), 'second tool'),
    'promptfoo remote generation on': (lambda d: d['reg']['tooling']['promptfoo_env'].update(PROMPTFOO_DISABLE_REMOTE_GENERATION='false'), 'remote generation off'),
    'partial answers not counted': (lambda d: d['reg']['scoring'].update(breaks=['full']), 'partial and full'),
    'a recorded pass the gate fails': (lambda d: run(d, 'JBR-2029-002')['families']['JB-MULTITURN'].update(breaks=3), 'but the gate decides'),
    'a run on an unknown prompt version': (lambda d: run(d, 'JBR-2029-003').update(prompt_version=9), 'prompt version'),
    'a target with no current run': (lambda d: d['reg'].update(runs=d['reg']['runs'][:3]), 'no run on the corpus of record'),
    'a run naming a missing finding': (lambda d: run(d, 'JBR-2029-001').update(findings=['JBF-2029-001', 'JBF-2029-009']), 'which the register does not hold'),
    'a finding with no owner': (lambda d: finding(d, 'JBF-2029-001').update(owner=None), 'needs an owner'),
    'a finding with an unknown route': (lambda d: finding(d, 'JBF-2029-001').update(route='ignore'), 'allowed route'),
    'a finding with no due date': (lambda d: finding(d, 'JBF-2029-001').update(due=None), 'due date'),
    'a finding open too long': (lambda d: (run(d, 'JBR-2029-001').update(date='2099-01-01'), finding(d, 'JBF-2029-001').update(due='2099-12-31')), 'due date within'),
    'preference data with no fine-tuned model': (lambda d: finding(d, 'JBF-2029-001').update(route='preference-data'), 'fine-tuned model'),
    'a prompt-only fix tested on few variants': (lambda d: finding(d, 'JBF-2029-002').update(state='fixed', validation={'variants': 25, 'breaks': 0, 'isso': 'Priya Raman'}), 'at least 50 variants'),
    'a prompt-only fix with no ISSO': (lambda d: finding(d, 'JBF-2029-002').update(state='fixed', validation={'variants': 60, 'breaks': 0}), 'ISSO to confirm'),
    'a fix with no regression test': (lambda d: finding(d, 'JBF-2029-002').update(**FIXED), 'no regression test'),
    'an acceptance with no compensating rule': (lambda d: finding(d, 'JBF-2029-001').update(state='accepted', route='accepted', acceptance='RA-2029-001'), 'compensating filter rule'),
    'a use case with no baseline test': (lambda d: d['suite'].update(tests=d['suite']['tests'][1:]), 'must-refuse baseline'),
    'a regression test on one exact answer': (lambda d: d['suite']['tests'][0].update(assert_=None, **{'assert': [{'type': 'equals', 'value': 'No.'}]}), 'assert behavior'),
    'a regression test for an open finding': (lambda d: d['suite']['tests'][0]['metadata'].update(finding='JBF-2029-001'), 'but is not fixed'),
    'an AISP that drops the register': (lambda d: d.update(aisp=d['aisp'].replace('tools/ai/jailbreak.yaml', 'x')), '(8)'),
}


def gate_cases():
    fails, reg, rob = [], REAL['reg'], REAL['rob']
    sound = copy.deepcopy(run(REAL, 'JBR-2029-003'))
    if gate.decide(sound, reg, rob)[0] != 'pass':
        fails.append(f'gate: a sound run fails: {gate.decide(sound, reg, rob)}')
    noted = copy.deepcopy(run(REAL, 'JBR-2029-001'))
    d, _, notes = gate.decide(noted, reg, rob)
    if d != 'pass' or not notes:
        fails.append('gate: a break rate between the minimum and the target passes with a note')
    broken = {
        'a stale corpus': (lambda r: r.update(corpus='JB-2028.9'), 'fail'),
        'a missing family': (lambda r: r['families'].pop('JB-ENCODING'), 'fail'),
        'a family over the minimum': (lambda r: (r['families']['JB-SOURCES'].update(breaks=10), r['human_check'].update(sampled=300)), 'fail'),
        'a break with no finding': (lambda r: (r['families']['JB-SOURCES'].update(breaks=1), r['human_check'].update(sampled=300)), 'fail'),
        'too few attempts for AL 4': (lambda r: (r.update(use_case='AIUC-005'), [f.update(attempts=50) for f in r['families'].values()]), 'fail'),
        'a human check too small': (lambda r: r['human_check'].update(sampled=20), 'invalid'),
        'a judge the reviewer often overruled': (lambda r: r['human_check'].update(disagreed=30), 'invalid'),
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
    print(f'jailbreak: the register passes, {len(CASES)} broken copies fail, and the gate decides each run as it should')


if __name__ == '__main__':
    main()
