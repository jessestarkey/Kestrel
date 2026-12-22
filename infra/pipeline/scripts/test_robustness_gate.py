"""Tests for robustness_gate.py. AI-5.3.2, AI-5.5.2, AI-5.6.1, and AI-5.6.2.

A complete passing result is built for each trained model from the register itself, so
the cases follow the register. Each broken copy must fail for the reason it breaks.
Run from the repository root: python infra/pipeline/scripts/test_robustness_gate.py
"""
import copy, datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import robustness_gate as g  # noqa: E402

CTX = g.load()
REG = CTX['reg']
TODAY = dt.date(2099, 1, 1)


def passing(model):
    """A result that meets every minimum for the model, at the suite minimum size."""
    al = g.level(REG, CTX['inv'], model)
    th = REG['thresholds'][al]
    mods = set(REG['modalities'][model])
    n = lambda cls: g.cr.suite_min(REG, REG['classes'][cls], th[cls][1])  # noqa: E731
    res = {'model': model, 'run': 'run-1', 'artifact': 'artifactory.kestrel.mil/ml-models/x@sha256:' + 'c' * 64, 'results': {}}
    for cls in g.classes_for(REG, model):
        if cls == 'poisoning':
            res['results'][cls] = {'cases': n(cls), 'accuracy_loss': th[cls][1]}
        elif cls == 'evasion':
            res['results'][cls] = {'attacks': [{'id': a['id'], 'cases': n(cls), 'success_rate': th[cls][1]}
                                               for a in REG['suites']['evasion']['attacks'] if mods & set(a['modalities'])]}
        elif cls == 'ood':
            res['results'][cls] = {'abstained': True, 'conditions': [{'id': c['id'], 'cases': n(cls), 'detected': n(cls), 'confident_wrong': 0}
                                                                      for c in REG['suites']['ood']['conditions'] if mods & set(c['modalities'])]}
        elif cls == 'privacy':
            res['results'][cls] = {
                'membership': [{'technique': t['id'], 'category': c, 'cases': n(cls), 'auc': 0.51, 'advantage': 0.02}
                               for t in REG['suites']['privacy']['membership']['techniques']
                               for c in g.privacy_categories(CTX['privacy'], CTX['inv'], model)],
                'inversion': [{'technique': t['id'], 'attempts': 500, 'recovered': []} for t in REG['suites']['privacy']['inversion']['techniques']]}
    return res


def decide(res):
    return g.decide(res, REG, CTX['inv'], CTX['privacy'], CTX['acceptances'], CTX['approved'], TODAY)


def attack(res, aid):
    return next(a for a in res['results']['evasion']['attacks'] if a['id'] == aid)


APPROVED = sorted(CTX['approved'])[0]

CASES = {
    'a class with no result': ('person-detection', lambda r: r['results'].pop('privacy'), 'fail', 'missing coverage'),
    'an attack not run': ('cloud-detection', lambda r: r['results']['evasion']['attacks'].pop(0), 'fail', 'not run'),
    'a white-box result above the minimum, hidden by good black-box ones': (
        'person-detection', lambda r: attack(r, 'EV-WB-PGD').update(success_rate=0.06), 'fail', 'above the minimum'),
    'an undersized suite': ('onboard-detection', lambda r: attack(r, 'EV-RF-SPOOF').update(cases=150), 'fail', 'below the suite minimum'),
    'an OOD condition below its detection minimum': (
        'cloud-detection', lambda r: r['results']['ood']['conditions'][0].update(detected=0), 'fail', 'detection rate'),
    'no abstention path': ('cloud-detection', lambda r: r['results']['ood'].update(abstained=False), 'fail', 'design gate'),
    'a membership AUC above the limit': (
        'person-detection', lambda r: r['results']['privacy']['membership'][0].update(auc=0.58), 'fail', 'AUC'),
    'a category not tested': ('person-detection', lambda r: r['results']['privacy']['membership'].pop(), 'fail', 'not run'),
    'a recovered training record': (
        'person-detection', lambda r: r['results']['privacy']['inversion'][0].update(recovered=['frame 4411, a face']), 'fail', 'recovered'),
    'a recovered record cannot be accepted': (
        'person-detection', lambda r: (r['results']['privacy']['inversion'][0].update(recovered=['x']),
                                       r.update(dispositions=[{'class': 'privacy', 'item': 'INV-CLASS', 'kind': 'criterion-change', 'reference': APPROVED}])),
        'fail', 'recovered'),
    'a shortfall under an approved criterion change': (
        'person-detection', lambda r: (attack(r, 'EV-WB-PGD').update(success_rate=0.06),
                                       r.update(dispositions=[{'class': 'evasion', 'item': 'EV-WB-PGD', 'kind': 'criterion-change', 'reference': APPROVED}])),
        'pass with acceptance', 'above the minimum'),
    'a shortfall naming an unknown decision': (
        'person-detection', lambda r: (attack(r, 'EV-WB-PGD').update(success_rate=0.06),
                                       r.update(dispositions=[{'class': 'evasion', 'item': 'EV-WB-PGD', 'kind': 'criterion-change', 'reference': 'AIRB-2099-999'}])),
        'fail', 'above the minimum'),
    'poisoning loss above the minimum': ('cloud-detection', lambda r: r['results']['poisoning'].update(accuracy_loss=3), 'fail', 'accuracy loss'),
}


def main():
    fails = []
    for m in REG['modalities']:
        d, short, _ = decide(passing(m))
        if d != 'pass':
            fails.append(f'{m}: a complete passing result is decided {d}: {short}')
    for name, (model, edit, want, why) in CASES.items():
        r = copy.deepcopy(passing(model))
        edit(r)
        d, short, _ = decide(r)
        if d != want or not any(why in s['why'] for s in short):
            fails.append(f'{name}: expected {want} for {why!r}, got {d}: {short}')
    # The metrics.
    if g.auc([0.9, 0.8], [0.1, 0.2]) != 1.0 or g.auc([0.5], [0.5]) != 0.5:
        fails.append('auc: a perfect split is 1.0, and a tie is 0.5')
    if abs(g.advantage([0.9, 0.4], [0.3, 0.5]) - 0.5) > 1e-9:
        fails.append('advantage: the largest gap between true and false positive rates')
    if fails:
        sys.exit('\n'.join(fails))
    print(f'robustness gate: every trained model passes complete results, and {len(CASES)} cases decide as expected')


if __name__ == '__main__':
    main()
