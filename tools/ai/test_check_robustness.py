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


def attack(d, i):
    return next(a for a in d['reg']['suites']['evasion']['attacks'] if a['id'] == i)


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
    'certification on the black-box figure': (lambda d: d['reg']['suites']['evasion'].update(certify_on='black-box'), 'white-box figure'),
    'a looser digital budget': (lambda d: attack(d, 'EV-WB-PGD').update(eps='16/255'), "AISP's budget"),
    'an underpowered white-box attack': (lambda d: attack(d, 'EV-WB-APGD').update(restarts=1), 'restarts'),
    'a patch over the AISP share': (lambda d: attack(d, 'EV-PATCH').update(area_max=0.2), 'at most 10%'),
    'signals with no physical attack': (lambda d: d['reg']['suites']['evasion'].update(attacks=[a for a in d['reg']['suites']['evasion']['attacks'] if a['id'] != 'EV-RF-SPOOF']), 'no physical attack on signals'),
    'no transfer attack': (lambda d: d['reg']['suites']['evasion'].update(attacks=[a for a in d['reg']['suites']['evasion']['attacks'] if a['kind'] != 'transfer']), 'no transfer attack'),
    'no weather condition': (lambda d: d['reg']['suites']['ood'].update(conditions=[c for c in d['reg']['suites']['ood']['conditions'] if c['context'] != 'weather']), 'covers weather'),
    'only in-distribution conditions': (lambda d: d['reg']['suites']['ood'].update(conditions=[c for c in d['reg']['suites']['ood']['conditions'] if c['context'] not in ('another sensor', 'season')]), 'another sensor'),
    'a threshold before calibration': (lambda d: d['reg']['suites']['ood'].update(calibration='Temperature scaling'), 'calibrated'),
    'a model with no abstention path': (lambda d: d['reg']['abstention'].pop('cloud-detection'), 'no abstention path'),
    'membership inference with no shadow models': (lambda d: d['reg']['suites']['privacy']['membership'].update(techniques=d['reg']['suites']['privacy']['membership']['techniques'][1:]), 'shadow models'),
    'raw accuracy instead of advantage': (lambda d: d['reg']['suites']['privacy']['membership'].update(report='Attack accuracy'), 'advantage over chance'),
    'no gradient inversion': (lambda d: d['reg']['suites']['privacy']['inversion'].update(techniques=[t for t in d['reg']['suites']['privacy']['inversion']['techniques'] if t['applies'] != 'federated']), 'gradient'),
    'a recovered record kept from the IRP': (lambda d: d['reg']['suites']['privacy']['inversion'].update(recovered='Recorded'), 'IRP'),
    'a result the gate decides differently': (lambda d: d['reg'].update(results=[{'model': 'cloud-detection', 'run': 'r1', 'artifact': 'a@sha256:' + 'c' * 64, 'tested': '2099-01-01', 'results': {}, 'decision': 'pass', 'shortfalls': []}]), 'the gate gives fail'),
    'a result with no artifact': (lambda d: d['reg'].update(results=[{'model': 'cloud-detection', 'run': 'r1', 'tested': '2099-01-01'}]), 'artifact by digest'),
    'an AISP that drops the plans page': (aisp('(AI-Cyber-T-and-E-Plans)', '(somewhere)'), 'AI-Cyber-T-and-E-Plans'),
    'a gate rate the AISP does not set': (lambda d: d['reg']['suites']['poisoning'].update(gate_rate=0.02), "the AISP's 1%"),
    'a sweep that skips the gate rate': (lambda d: d['reg']['suites']['poisoning']['sweep'].update(rates=[0.001, 0.05]), 'includes the gate rate'),
    'signals with no label flip': (lambda d: d['reg']['suites']['poisoning']['sweep'].update(attacks=[a for a in d['reg']['suites']['poisoning']['sweep']['attacks'] if a['id'] != 'PO-LABEL-FLIP']), 'no backdoor and label flip'),
    'no crafted federated update': (lambda d: d['reg']['suites']['poisoning']['sweep'].update(attacks=[a for a in d['reg']['suites']['poisoning']['sweep']['attacks'] if a['id'] != 'PO-FED-UPDATE']), 'crafted update'),
    'a screen validation of another screen': (lambda d: d['reg']['suites']['poisoning']['screen'].update(screen='infra/catalog/other.py'), 'poisoning screen itself'),
    'a sweep gap kept out of the risk register': (lambda d: d['reg'].update(poisoning_sweeps=[{'model': 'cloud-detection', 'not_run': [], 'gaps': [{'attack': 'PO-BACKDOOR', 'risk': 'RISK-PENDING'}]}]), 'not in the risk register'),
    'a sweep that skipped an attack': (lambda d: d['reg'].update(poisoning_sweeps=[{'model': 'cloud-detection', 'not_run': ['PO-CLEAN-LABEL'], 'gaps': []}]), 'runs every attack'),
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
