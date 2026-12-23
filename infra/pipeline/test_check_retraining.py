"""Prove check_retraining.py passes the real register and rejects each broken copy.

Each case changes one thing in a deep copy of infra/pipeline/retraining.yaml and must fail
for its own reason. AI-7.1 to AI-7.3, and AI-9.3.
Run from the repository root: python infra/pipeline/test_check_retraining.py
"""
import copy, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_retraining as cr  # noqa: E402

REG = yaml.safe_load(open(os.path.join(HERE, 'retraining.yaml'), encoding='utf-8'))


def comp(r, cid):
    return next(c for c in r['assessment']['components'] if c['id'] == cid)


CASES = {
    'no feature store component': (lambda r: r['assessment']['components'].remove(comp(r, 'snapshot-store')), 'feature-store role'),
    'an unknown scanner': (lambda r: comp(r, 'training-base').update(scan='manual'), 'not xray, acas, or provider'),
    'an Xray image outside Artifactory': (lambda r: comp(r, 'training-base').update(image='docker.io/x/y'), 'image in Artifactory'),
    'a provider the register does not hold': (lambda r: comp(r, 'orchestrator').update(provider='aws'), 'which tools/inherited/providers.yaml'),
    'only components the program wrote': (lambda r: [c.update(authored=True) for c in r['assessment']['components']], 'did not author'),
    'a quarterly scan': (lambda r: r['assessment'].update(cadence='Periodic (Quarterly)'), 'monthly'),
    'a vendor component rebuilt': (lambda r: r['patching']['rebuilds'].append('model-registry'), 'model-registry is rebuilt'),
    'a rebuild with no project': (lambda r: r['patching']['projects'].pop(0), 'names no project'),
    'torch patched automatically': (lambda r: r['patching']['framework_packages'].remove('torch'), 'torch is a framework package'),
    'escalation at the deadline': (lambda r: r['patching'].update(escalate_at=1), 'escalate before'),
    'evaluation on the training cluster': (lambda r: r['evaluation'].update(cluster='gpu-training'), 'own cluster'),
    'evaluation as the training identity': (lambda r: r['evaluation'].update(identity='ml-training'), 'own identity'),
    'an identity the workload register lacks': (lambda r: r['evaluation'].update(identity='ml-eval-2'), 'user-assigned managed identity'),
    'an unapproved evaluation image': (lambda r: r['evaluation']['images'].append('artifactory.kestrel.mil/ml/other'), 'approved training images'),
    'a standing evaluation node': (lambda r: r['evaluation'].update(min_nodes=1), 'scale to zero'),
    'a partition that is a training store': (lambda r: r['evaluation']['partitions'].append({'datastore': 'training_snapshots', 'holds': 'x'}), 'must not be training datastores'),
    'no holdout share': (lambda r: r['evaluation']['assignment'].update(holdout_share=0), 'holdout share'),
    'a yearly re-attestation': (lambda r: r['evaluation']['attestation'].update(cadence='Periodic (Annual)'), 're-attested quarterly'),
    'no promotion target in the surface': (lambda r: r['integrity']['surface'].remove('promotion target'), 'promotion target'),
    'no check at cycle start': (lambda r: r['integrity'].update(at_cycle_start=False), 'every cycle start'),
    'records coerced instead of rejected': (lambda r: r['content_validation'].update(on_failure='clip'), 'never coerced'),
    'a schema with no model version': (lambda r: r['content_validation']['schemas'][0].update(model_version='latest'), 'one model version'),
    'a feedback format no schema validates': (lambda r: r['content_validation']['schemas'][0]['formats'].remove('il6-correction-v1'), 'which no schema validates'),
    'a label vocabulary with a repeat': (lambda r: r['content_validation']['schemas'][0]['labels'].append('vessel'), 'without repeats'),
    'an unknown field type': (lambda r: r['content_validation']['schemas'][0]['fields']['gsd_m'].update(type='float'), 'unknown type'),
    'a screen looser than the poisoning screen': (lambda r: r['poisoning_screen'].update(max_class_shift=0.3), 'no looser'),
    'a screen with its own quarantine': (lambda r: r['poisoning_screen'].update(quarantine='infra/pipeline/held.yaml'), 'its quarantine'),
    'a screen not adjudicated with drift': (lambda r: r['poisoning_screen'].update(adjudicated_with=None), 'AI-9.2.2'),
    'a monthly screen': (lambda r: r['poisoning_screen'].update(cadence='Periodic (Monthly)'), 'close of each retraining window'),
    'a missing detection file': (lambda r: r['integrity'].update(detections='infra/splunk/detections/none.yaml'), 'does not exist'),
}

errors = cr.check(REG)
if errors:
    sys.exit('the real register fails: ' + '; '.join(errors))
failed = []
for name, (change, want) in CASES.items():
    r = copy.deepcopy(REG)
    change(r)
    got = cr.check(r)
    if not any(want in e for e in got):
        failed.append(name)
        print(f'NOT REJECTED as expected: {name}: {got}')
    else:
        print(f'rejected: {name}')
if failed:
    sys.exit(f'{len(failed)} cases went wrong')
print(f'{len(CASES)} broken registers rejected')
