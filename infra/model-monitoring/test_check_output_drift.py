"""Tests for check_output_drift.py and output_drift.py. AI-9.1.1 to AI-9.1.3.

The committed registers must pass, and each broken copy must fail with the rule it
breaks. The drift decision, its actions, and the retraining and kill switch calls are then
exercised on notional windows.
Run from the repository root: python infra/model-monitoring/test_check_output_drift.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_output_drift as c  # noqa: E402
import output_drift as od  # noqa: E402

REAL = c.load_all()
CASES = {
    'a target left unwatched': (lambda d: d['reg']['models'].pop('AIUC-005'), 'must watch the same targets'),
    'a target with no ground truth': (lambda d: d['reg']['models']['cloud-detection'].pop('ground_truth'), 'ground truth'),
    'a card with no limits': (lambda d: d['cards']['cards']['cloud-detection'].pop('drift_limits'), 'sets none'),
    'a first-party model with its own limits': (lambda d: d['reg']['models']['cloud-detection'].update(limits_from='here'), 'takes its limits from its card'),
    'a critical limit inside the alert one': (lambda d: d['cards']['cards']['cloud-detection']['drift_limits']['confidence'].update(critical=0.0), 'further out'),
    'a recall floor upside down': (lambda d: d['cards']['cards']['person-detection']['drift_limits']['recall_floor'].update(critical=0.999), 'further out'),
    'an alert on one window': (lambda d: d['reg']['models']['AIUC-004']['limits'].update(persistence_windows=1), 'two windows'),
    'a reference from recent outputs': (lambda d: d['reg']['reference'].update(changes_only_with=['the last 30 days of outputs']), '(3)'),
    'canary traffic counted': (lambda d: d['reg'].update(excluded_traffic=['kestrel-ai-test']), 'excludes the canary'),
    'a critical level with no kill': (lambda d: d['reg']['actions']['critical'].remove('kill-switch'), 'trips the kill switch'),
    'retraining with a stored token': (lambda d: d['reg']['actions']['retraining'].update(token='RETRAIN_TOKEN'), 'job token'),
    'a retraining project that does not train the model': (lambda d: d['reg']['actions']['retraining']['projects'].update({'cloud-detection': 'ml/person-detection-training'}), 'not a training repository'),
    'a use case retraining outside its rollback project': (lambda d: d['reg']['actions']['retraining']['projects'].update({'AIUC-004': 'ml/other'}), 'canary rollback project'),
    'a kill outside the switch tool': (lambda d: d['reg']['actions']['kill'].update(tool='az rest'), 'kill_switch.py'),
    'a switch register that does not name the monitor': (lambda d: d['ks']['switches'].update(monitor_triggers=[]), 'as a trigger'),
    'an unknown runbook': (lambda d: d['reg']['actions']['security_route'].update(runbook='AR-99'), 'not a runbook'),
    'a correlation no detection raises': (lambda d: d['reg']['actions']['security_route']['with'].append('Nothing raises this'), 'no detection raises'),
    'no job in the template': (lambda d: d.update(template=d['template'].replace('output_drift.py decide', 'true')), 'no output-drift job'),
    'events not kept': (lambda d: d.update(render=d['render'].replace("'output-drift'", "'other'")), 'KEPT_JOBS'),
    'no failed job detection': (lambda d: d.update(detections=[x for x in d['detections'] if 'build_name="output-drift"' not in x['search']]), 'failed output-drift'),
    'an undefined record': (lambda d: d['schema']['classes'].pop('model'), 'does not define the record'),
    'a dashboard any role reads': (lambda d: d['dashboard']['readers'].append('user'), "only its readers' role"),
    'no AISP pointer': (lambda d: d.update(aisp=d['aisp'].replace('infra/model-monitoring/output-drift.yaml', 'x')), '(7)'),
}


def window(reg, digest, **seg):
    return {'serving_digest': digest, 'excluded': list(reg['excluded_traffic']), 'samples': 1000, 'segments': {'all': dict(samples=1000, **seg)}}


def main():
    errs = c.check(REAL)
    assert not errs, errs
    for name, (break_it, want) in CASES.items():
        d = copy.deepcopy(REAL)
        break_it(d)
        got = c.check(d)
        assert any(want in e for e in got), f'{name}: wanted "{want}", got {got}'
    reg, cards = REAL['reg'], REAL['cards']
    dg = 'sha256:' + 'a' * 64
    ref = {'version_digest': dg, 'segments': {'all': {'class_balance': [0.5, 0.5], 'confidence': [0.2, 0.3, 0.5],
                                                      'rejection_rate': 0.02, 'accuracy': 0.91}}}
    same = window(reg, dg, class_balance=[0.5, 0.5], confidence=[0.2, 0.3, 0.5], rejection_rate=0.02, accuracy=0.91)
    level, f, st = od.decide('cloud-detection', ref, same, {}, reg, cards)
    assert level == 'none' and not f, (level, f)
    # A reference from another version, or a window counting canaries, is not decided.
    assert od.decide('cloud-detection', ref, dict(same, serving_digest='sha256:' + 'b' * 64), {}, reg, cards)[0] == 'undecided'
    assert od.decide('cloud-detection', ref, dict(same, excluded=[]), {}, reg, cards)[0] == 'undecided'
    assert od.decide('cloud-detection', ref, dict(same, samples=10), {}, reg, cards)[0] == 'undecided'
    # An accuracy drop past the alert limit alerts only once it persists.
    lim = cards['cards']['cloud-detection']['drift_limits']
    drop = (lim['accuracy_drop_points']['alert'] + lim['accuracy_drop_points']['critical']) / 2 / 100
    slip = window(reg, dg, class_balance=[0.5, 0.5], confidence=[0.2, 0.3, 0.5], rejection_rate=0.02, accuracy=0.91 - drop)
    st = {}
    for i in range(lim['persistence_windows']):
        level, f, st = od.decide('cloud-detection', ref, slip, st, reg, cards)
        assert level == ('alert' if i == lim['persistence_windows'] - 1 else 'none'), (i, level)
    # A recovered window clears the streak.
    assert od.decide('cloud-detection', ref, same, st, reg, cards)[2]['all/accuracy_drop_points'] == 0
    # Past the critical limit is critical at once.
    crash = window(reg, dg, class_balance=[0.5, 0.5], confidence=[0.2, 0.3, 0.5], rejection_rate=0.02, accuracy=0.5)
    assert od.decide('cloud-detection', ref, crash, {}, reg, cards)[0] == 'critical'
    # A recall below its floor is critical for person detection.
    pref = {'version_digest': dg, 'segments': {'all': {'confidence': [0.2, 0.3, 0.5], 'rejection_rate': 0.01}}}
    pwin = window(reg, dg, confidence=[0.2, 0.3, 0.5], rejection_rate=0.01, recall=0.98)
    assert od.decide('person-detection', pref, pwin, {}, reg, cards)[0] == 'critical'
    # A small segment is skipped rather than decided.
    small = dict(crash, segments={'night': dict(crash['segments']['all'], samples=5)})
    assert od.decide('cloud-detection', ref, small, {}, reg, cards)[0] == 'none'
    # Actions: an alert opens retraining, a critical level also kills.
    sw = {'cloud-detection': {'name': 'kill-ai-detection-inference', 'value': 'off'}}
    a = od.act('cloud-detection', 'alert', reg, sw)
    assert [x['action'] for x in a] == reg['actions']['alert'], a
    k = od.act('cloud-detection', 'critical', reg, sw)
    assert any(x['action'] == 'kill-switch' for x in k) and any(x['action'] == 'open-retraining' for x in k), k
    nosw = od.act('cloud-detection', 'critical', reg, {})
    assert not any(x['action'] == 'kill-switch' for x in nosw), nosw
    assert od.act('cloud-detection', 'none', reg, sw) == []
    # start(): retraining posts to the trigger API with the job token, and a kill goes through kill_switch.request.
    sent = []
    tok = 'job-' + 'x' * 8
    od.start(next(x for x in a if x['action'] == 'open-retraining'), 'alert', tok, opener=lambda r: sent.append(r))
    assert sent and '/trigger/pipeline' in sent[0].full_url and tok.encode() in sent[0].data, sent
    ran = []
    real = od.kill_switch.request
    od.kill_switch.request = lambda n, v, why, sub: ({'url': f'https://example.invalid/{n}', 'body': {'value': v}}, None)
    try:
        od.start(next(x for x in k if x['action'] == 'kill-switch'), 'critical', tok, subscription='s', runner=lambda c: ran.append(c))
        od.kill_switch.request = lambda n, v, why, sub: (None, 'refused')
        try:
            od.start(next(x for x in k if x['action'] == 'kill-switch'), 'critical', tok, subscription='s', runner=lambda c: ran.append(c))
            raise AssertionError('a refused switch request must raise')
        except RuntimeError:
            pass
    finally:
        od.kill_switch.request = real
    assert len(ran) == 1 and 'kill-ai-detection-inference' in ran[0][5], ran
    r = od.record('cloud-detection', 'alert', [], same, 'v0')
    assert r['class'] == 'model' and r['action'] == 'output-window' and r['result'] == 'failure'
    print(f'Output drift tests: the registers pass, {len(CASES)} broken copies fail as they should, '
          'and the decision, its streaks, and its actions behave')


if __name__ == '__main__':
    main()
