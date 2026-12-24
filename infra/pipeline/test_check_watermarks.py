"""Prove check_watermarks.py passes the real register and rejects each broken copy. AI-8.11.2.

Releases and candidates in the cases are invented, with versions dated 2099.
Run from the repository root: python infra/pipeline/test_check_watermarks.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_watermarks as cw  # noqa: E402

REAL = cw.load()
GOOD = {'model': 'onboard-detection', 'version': '2099.1', 'artifact': 'sha256:' + 'a' * 64, 'recipient': 'kestrel-fleet',
        'mark': '0123456789abcdef', 'durability': {d['id']: 0.9 for d in REAL['reg']['durability']},
        'clean_accuracy_loss_points': 0.2, 'issued': '2099-01-01'}


def release(**kw):
    return lambda d: d['reg'].update(releases=[{**GOOD, **kw}])


CASES = {
    'an onboard model left unmarked': (lambda d: d['reg'].update(models=[]), 'not watermarked'),
    'a model the register does not know': (lambda d: d['reg']['models'].append('ghost-model'), 'not in the model register'),
    'a recipient nobody approved': (lambda d: d['reg']['recipients'].append({'id': 'partner-x', 'approved_by': 'AIRB-2099-999'}), 'names no review board decision'),
    'a weight-space mark': (lambda d: d['reg']['method'].update(kind='weight-space low bits'), 'output-space trigger set'),
    'a ceiling above the attribution share': (lambda d: d['reg']['method'].update(others_at_most=0.9), 'above the ceiling'),
    'too few triggers': (lambda d: d['reg']['method'].update(triggers_per_recipient=10), 'cannot beat chance'),
    'no quantization test': (lambda d: d['reg'].update(durability=[x for x in d['reg']['durability'] if x['id'] != 'WM-QUANT']), 'quantization'),
    'paraphrase dropped without a reason': (lambda d: d['reg'].update(not_applicable=[]), 'paraphrase'),
    'a release to an unapproved recipient': (release(recipient='partner-y'), 'approved recipient'),
    'a release named by tag': (release(artifact='latest'), 'by digest'),
    'two releases with one mark': (lambda d: d['reg'].update(releases=[GOOD, {**GOOD, 'version': '2099.2'}]), 'unique mark'),
    'a release that lost its mark to pruning': (release(durability={**GOOD['durability'], 'WM-PRUNE': 0.5}), 'every durability change'),
    'a release that costs accuracy': (release(clean_accuracy_loss_points=2), 'clean accuracy'),
    'a certified edge model with no release': (lambda d: d['certification'].update(candidates=[{'id': 'CERT-2099-001', 'status': 'certified',
                                                'candidate': {'model': 'onboard-detection', 'version': '2099.3'}}]), 'no watermark release'),
    'an AISP without the trigger set': (lambda d: d.update(aisp=d['aisp'].replace('output-space trigger set', 'output mark')), 'trigger set'),
}

failed = []
found = cw.check(REAL)
print(f"{'passed' if not found else 'FAILED'}: the real register {found if found else ''}")
failed += ['the real register'] if found else []
ok_release = copy.deepcopy(REAL)
release()(ok_release)
found = cw.check(ok_release)
print(f"{'passed' if not found else 'FAILED'}: a good release {found if found else ''}")
failed += ['a good release'] if found else []
for label, (change, expect) in CASES.items():
    d = copy.deepcopy(REAL)
    change(d)
    found = cw.check(d)
    ok = any(expect in e for e in found)
    print(f"{'rejected' if ok else 'ACCEPTED'}: {label}{'' if ok else ' ' + str(found[:3])}")
    failed += [] if ok else [label]
if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(CASES) + 2} cases behaved as expected')
