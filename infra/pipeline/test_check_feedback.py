"""Tests for check_feedback.py and scripts/feedback_ingest.py. AI-7.4.1 and AI-7.4.2.

The committed register must pass, and each broken copy must fail with the rule it breaks.
The ingest decision must admit a sound correction and refuse each broken submission.
Run from the repository root: python infra/pipeline/test_check_feedback.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'scripts'))
import check_feedback as c  # noqa: E402
import feedback_ingest as fi  # noqa: E402

REAL = c.load_all()


def sub(d, sid):
    return next(s for s in d['reg']['submitters'] if s['id'] == sid)


def det(d, name):
    return next(x for x in d['detections'] if x['name'] == name)


SHARE = "One submitter holds a large share of a model's retraining window"
CASES = {
    'anonymous feedback routed to adjudication': (lambda d: d['reg'].update(anonymous='adjudicated'), '(1)'),
    'clicks feeding retraining': (lambda d: d['reg'].update(application_signals='ratings'), '(1)'),
    'a person class with an unknown bundle': (lambda d: sub(d, 'analyst-corrections').update(bundles=['any-user']), 'existing bundles'),
    'a correction not bound to its session': (lambda d: sub(d, 'analyst-corrections').update(binds=['inference_id']), 'binds the inference and the session'),
    'a system class with no release record': (lambda d: sub(d, 'il6-model-corrections').update(binds=['inference_id']), 'release record'),
    'an aircraft with an unknown certificate profile': (lambda d: sub(d, 'federated-clients').update(certificate_profile='vendor-default'), 'certificate profile'),
    'plain federated averaging': (lambda d: sub(d, 'federated-clients').update(aggregation={'strategy': 'FedAvg'}), 'robust'),
    'onboard training on the live model': (lambda d: sub(d, 'federated-clients').update(onboard='In place'), 'against a copy'),
    'a client with no certificate': (lambda d: sub(d, 'federated-clients').update(clients=[{'tail_number': 'KS-01'}]), 'tail number and certificate'),
    'a class naming a missing annotation source': (lambda d: sub(d, 'analyst-corrections').update(source='portal-thumbs'), 'does not exist'),
    'a corrections source with no class': (lambda d: d['reg'].update(submitters=[s for s in d['reg']['submitters'] if s['id'] != 'il6-model-corrections']), 'has no submitter class'),
    'canary traffic admitted': (lambda d: d['reg'].update(excluded_traffic=['kestrel-ai-test']), '(4)'),
    'a cap that differs from the screen': (lambda d: d['reg']['monitoring'].update(cap=0.5), "max_submitter_share"),
    'a share alert above the cap': (lambda d: d['reg']['monitoring']['submitter_share'].update(alert_at=0.3), 'below the cap'),
    'a detection with a looser share': (lambda d: det(d, SHARE).update(search=det(d, SHARE)['search'].replace('share >= 0.10', 'share >= 0.15')), 'does not use share >= 0.10'),
    'a missing cohort detection': (lambda d: d.update(detections=[x for x in d['detections'] if not x['name'].startswith('New submitters')]), 'missing the detection'),
    'an AISP that drops the register': (lambda d: d.update(aisp=d['aisp'].replace('infra/pipeline/feedback.yaml', 'x')), '(6)'),
}

INF = {'inference_id': 'inf-0001', 'model': 'cloud-detection', 'model_version': '1.0.0', 'session_id': 's' * 64, 'zone': 'kestrel-mt1-data-lake', 'user': 'analyst-oid'}
SUB = {'source': 'analyst-corrections', 'auth': {'validated': True, 'bundles': ['imagery-analyst'], 'principal': 'analyst-oid'},
       'format': 'correction-v1', 'model': 'cloud-detection', 'model_version': '1.0.0', 'inference_id': 'inf-0001',
       'session_id': 's' * 64, 'zone': 'kestrel-mt1-data-lake'}
INGEST = {
    'an unregistered class': (dict(SUB, source='thumbs-up'), INF),
    'an unauthenticated submission': (dict(SUB, auth={'validated': False}), INF),
    'a person outside the bundles': (dict(SUB, auth={'validated': True, 'bundles': ['developer']}), INF),
    'an unapproved format': (dict(SUB, format='free-text'), INF),
    'a model the class may not correct': (dict(SUB, model='person-detection'), INF),
    'an inference the log does not hold': (SUB, None),
    'another model version': (SUB, dict(INF, model_version='0.9.0')),
    'another session': (SUB, dict(INF, session_id='t' * 64)),
    'another zone': (SUB, dict(INF, zone='kestrel-mt2-data-lake')),
    'a canary inference': (SUB, dict(INF, traffic='canary')),
    'test identity traffic': (SUB, dict(INF, user='kestrel-ai-test')),
    'an IL6 correction with no release record': ({**SUB, 'source': 'il6-model-corrections', 'format': 'il6-correction-v1', 'auth': {'validated': True, 'workload': 'transfer-gateway'}}, INF),
    'an unregistered aircraft': ({'source': 'federated-clients', 'auth': {'validated': True, 'certificate_profile': 'aircraft-station'}, 'tail_number': 'KS-99',
                                  'format': 'federated-update-safetensors', 'model': 'onboard-detection'}, None),
}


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
    reg = REAL['reg']
    ok, why = fi.decide(SUB, INF, reg)
    if not ok:
        fails.append(f'a sound correction is refused: {why}')
    rec = fi.record(SUB, ok, why, 'v1.0.0')
    if rec['class'] != 'feedback' or rec['action'] != 'accepted' or set(REAL['schema']['class_fields']['feedback']) - set(rec):
        fails.append('the decision is written as a feedback record with the schema\'s fields')
    il6 = {**SUB, 'source': 'il6-model-corrections', 'format': 'il6-correction-v1', 'release_record': 'REL-2099-001',
           'auth': {'validated': True, 'workload': 'transfer-gateway', 'principal': 'transfer-gateway'}}
    if not fi.decide(il6, INF, reg)[0]:
        fails.append(f'a sound IL6 correction is refused: {fi.decide(il6, INF, reg)[1]}')
    fed = copy.deepcopy(reg)
    next(s for s in fed['submitters'] if s['id'] == 'federated-clients')['clients'] = [{'tail_number': 'KS-01', 'certificate': 'aircraft-station serial 01'}]
    upd = {'source': 'federated-clients', 'auth': {'validated': True, 'certificate_profile': 'aircraft-station'}, 'tail_number': 'KS-01',
           'format': 'federated-update-safetensors', 'model': 'onboard-detection', 'round': 'r-001'}
    if not fi.decide(upd, None, fed)[0]:
        fails.append(f'a registered aircraft update is refused: {fi.decide(upd, None, fed)[1]}')
    for name, (s, inf) in INGEST.items():
        if fi.decide(s, inf, reg)[0]:
            fails.append(f'ingest admits {name}')
    if fails:
        sys.exit('\n'.join(fails))
    print(f'feedback channel: the register passes, {len(CASES)} broken copies fail, and ingest refuses {len(INGEST)} broken submissions')


if __name__ == '__main__':
    main()
