"""Prove check_robustness.py passes the real requirements and rejects each broken copy.

Run from the repository root: python tools/ai/test_check_robustness.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_robustness as cr  # noqa: E402

REAL = cr.load_all()


def uc(d, i):
    return next(u for u in d['reg']['use_cases'] if u['id'] == i)


def aisp(old, new):
    def f(d):
        assert old in d['aisp'], old
        d['aisp'] = d['aisp'].replace(old, new)
    return f


CASES = {
    'a use case with no requirements': (lambda d: d['reg']['use_cases'].pop(0), 'has no robustness requirements'),
    'a use case with no properties': (lambda d: uc(d, 'AIUC-002').update(properties=[]), 'names no required properties'),
    'a level the matrix does not give': (lambda d: uc(d, 'AIUC-002').update(level=2), 'the matrix gives level 3'),
    'an unknown criticality': (lambda d: uc(d, 'AIUC-006').update(criticality='Trivial'), 'not a rating'),
    'oversight lowering the level': (lambda d: d['inv']['use_cases'][4]['criteria'].update(acts='none', reviewed=True), "the AISP's table says"),
    'a level outside the tier': (lambda d: d['inv']['use_cases'][1].update(tier='Low'), 'does not agree with its Low tier'),
    'an AISP table that disagrees': (aisp('| Cloud detection | Mission Essential | Advisory | AL 3 |', '| Cloud detection | Mission Essential | Advisory | AL 2 |'), "the AISP's table says"),
    'a foundation model tested below its highest use case': (aisp('so it is tested at AL 4', 'so it is tested at AL 3'), 'the highest of its use cases'),
    'a model with no origin': (lambda d: d['reg']['models'].pop('embedding'), 'no origin recorded'),
    'a threshold that differs from the AISP': (lambda d: d['reg']['thresholds'][2]['evasion'].__setitem__(0, 0.25), 'the AISP says'),
    'a target looser than its minimum': (lambda d: d['reg']['thresholds'][1].update(privacy=[0.60, 0.65]), 'looser than the minimum'),
    'a level looser than the one below': (lambda d: d['reg']['thresholds'][3].update(privacy=[0.65, 0.55]), 'looser than AL 2'),
    'a suite floor the AISP does not state': (lambda d: d['reg'].update(suite_floor=100), 'suite floor'),
    'an AISP without the worked suite size': (aisp('at least 1,500 attempts', 'at least 500 attempts'), '1,500'),
    'a not-applicable class with no record': (lambda d: d['reg']['not_applicable'].pop(0), 'no signed rationale'),
    'a rationale nobody signed': (lambda d: d['reg']['not_applicable'][0].update(signed_by='ML Team lead'), 'PMO ISSE signed'),
    'a rationale not routed to red teaming': (lambda d: d['reg']['not_applicable'][1].pop('routed_to'), 'route to AI-5.7'),
    'an applicable class recorded as not applicable': (lambda d: d['reg']['not_applicable'][0]['use_cases'].append('AIUC-004'), 'cannot be recorded'),
}

failed = []
found = cr.check(REAL)
print(f"{'passed' if not found else 'FAILED'}: the real requirements {found if found else ''}")
failed += ['the real requirements'] if found else []
for label, (change, expect) in CASES.items():
    d = copy.deepcopy(REAL)
    change(d)
    found = cr.check(d)
    ok = any(expect in e for e in found)
    print(f"{'rejected' if ok else 'ACCEPTED'}: {label}{'' if ok else ' ' + str(found[:3])}")
    failed += [] if ok else [label]
if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(CASES) + 1} cases behaved as expected')
