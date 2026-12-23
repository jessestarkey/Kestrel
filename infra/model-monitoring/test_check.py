"""Tests for check.py, input_drift.py, and canary.py. AI-9.2.1, AI-9.2.2, AI-9.5.1,
AI-9.5.2, AI-9.7.1, and AI-9.7.2.

The committed registers must pass, and each broken copy must fail with the rule it
breaks. The drift decision and the canary actions are then exercised on notional windows
and results.
Run from the repository root: python infra/model-monitoring/test_check.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check as c  # noqa: E402
import input_drift as idr  # noqa: E402
import canary  # noqa: E402

REAL = c.load_all()


def tgt(d, tid):
    return next(t for t in d['canaries']['targets'] if t['id'] == tid)


CASES = {
    'a model left unwatched': (lambda d: d['drift']['models'].pop('person-detection'), 'not watched for input drift'),
    'a language model use case left unwatched': (lambda d: d['drift']['models'].pop('AIUC-005'), 'AIUC-005: is not watched'),
    'unstructured inputs with no embedder': (lambda d: d['drift']['models']['AIUC-004'].pop('embedder'), 'need an embedder'),
    'structured inputs with no features': (lambda d: d['drift']['models']['cloud-detection'].update(features=[]), 'need features'),
    'a season with no months': (lambda d: d['drift']['models']['onboard-detection'].update(seasons=[{'name': 'winter'}]), 'names its months'),
    'a reference recomputed from recent data': (lambda d: d['drift']['reference']['changes_only_with'].append('the last 30 days of inputs'), '(2)'),
    'raw inputs kept': (lambda d: d['drift']['reference'].update(retention='Raw frames for 30 days'), '(2)'),
    'a threshold out of range': (lambda d: d['drift']['defaults'].update(feature_threshold=2), '(2)'),
    'only two dispositions': (lambda d: d['drift']['investigation']['dispositions'].pop('pipeline-fault'), '(3)'),
    'manipulation not an incident': (lambda d: d['drift']['investigation']['dispositions'].update(manipulation='Noted'), 'under the IRP'),
    'no joint adjudication': (lambda d: d['drift']['investigation'].update(joint_with_feedback=None), 'retrained from feedback'),
    'a finding cleared by recomputing': (lambda d: d['drift']['investigation'].update(findings=[{'id': 'IDF-1', 'model': 'cloud-detection', 'version': '1.0.0', 'opened': '2099-01-01',
                                                                                                    'disposition': 'environment-shift', 'by': 'Ingrid Solberg', 'action': 'Reference recomputed from the window'}]), 'never cleared'),
    'a target with no canaries': (lambda d: d['canaries'].update(targets=[t for t in d['canaries']['targets'] if t['id'] != 'AIUC-006']), 'AIUC-006: has no canaries'),
    'a use case with no must-refuse canary': (lambda d: tgt(d, 'AIUC-007').update(canaries=[x for x in tgt(d, 'AIUC-007')['canaries'] if x['kind'] != 'must-refuse']), 'must-refuse'),
    'a model with no marker canary': (lambda d: tgt(d, 'cloud-detection').update(canaries=tgt(d, 'cloud-detection')['canaries'][:1]), 'marker'),
    'a canary missing from the suite': (lambda d: d['llm'].update(tests=d['llm']['tests'][1:]), 'exactly the use case canaries'),
    'an exact-answer canary': (lambda d: d['llm']['tests'][0].update(**{'assert': [{'type': 'equals', 'value': 'x'}]}), 'not one exact answer'),
    'untagged canary traffic': (lambda d: d['llm']['providers'][0]['config'].pop('headers'), 'canary tag'),
    'drift that counts canaries': (lambda d: d['drift'].update(excluded_traffic=['kestrel-ai-test']), 'input drift register must exclude'),
    'feedback that admits canaries': (lambda d: d['feedback'].update(excluded_traffic=['kestrel-ai-test']), 'feedback register must exclude'),
    'a must-refuse failure that only alerts': (lambda d: d['canaries']['failure']['actions'].update(**{'must-refuse': 'alert'}), '(5)'),
    'acting on one failure': (lambda d: d['canaries']['failure'].update(repeat=1), '(5)'),
    'no kill switch without a rollback target': (lambda d: d['canaries']['failure'].update(kill_when=['failing after rollback']), 'kill switch'),
    'a stored trigger token': (lambda d: d['canaries']['failure']['trigger'].update(token='canary-rollback-trigger'), 'with the job token'),
    'a switch the register does not define': (lambda d: d['canaries']['targets'][0].update(switch={'name': 'kill-llm-assistant', 'value': 'suspended'}), 'is not one kill-switch.yaml defines'),
    'a gateway target with no switch': (lambda d: d['canaries']['targets'][0].update(switch=None, path='The AI gateway chat API'), 'needs a switch'),
    'a kill outside kill_switch.py': (lambda d: d['canaries']['failure']['kill'].update(tool='scripts/flip.sh'), 'through tools/ai/kill_switch.py'),
    'a model family with no retention window': (lambda d: d['repos']['model_retention']['families'].pop('cloud-detection'), 'no model retention window'),
    'no rollback depth': (lambda d: d['repos']['model_retention'].update(rollback_depth=0), 'keeps a rollback version'),
    'a canary job events are dropped': (lambda d: d.update(render=d['render'].replace("'canary', ", '')), 'KEPT_JOBS does not keep canary'),
    'no detection for drift': (lambda d: d.update(detections=d['detections'][1:]), 'failed input-drift job'),
    'an AISP that drops the canary register': (lambda d: d.update(aisp=d['aisp'].replace('infra/model-monitoring/canaries.yaml', 'x')), '(8)'),
}


def drift_cases():
    fails, reg = [], idr.register()
    if idr.js_distance([1, 2, 3], [1, 2, 3]) > 1e-6 or abs(idr.js_distance([1, 0], [0, 1]) - 1) > 1e-3:
        fails.append('js_distance: zero for equal histograms and one for disjoint ones')
    same = [10, 30, 40, 20]
    feats = {f: same for f in reg['models']['cloud-detection']['features']}
    comps = [same] * 16
    ref = {'version_digest': 'sha256:' + 'a' * 64, 'distributions': {'training': {'features': feats, 'components': comps},
                                                                      'seasons': {'winter': {'features': feats, 'components': [[40, 30, 20, 10]] * 16}}}}
    win = {'serving_digest': 'sha256:' + 'a' * 64, 'excluded': ['canary', 'kestrel-canary', 'kestrel-ai-test'], 'samples': 900, 'month': 5,
           'features': dict(feats), 'components': list(comps)}
    if idr.decide('cloud-detection', ref, win, reg)[0] != 'none':
        fails.append('decide: an unchanged window raises no finding')
    shifted = dict(win, features=dict(feats, sun_elevation_deg=[60, 30, 5, 5]))
    out, detail = idr.decide('cloud-detection', ref, shifted, reg)
    if out != 'finding' or detail[0]['feature'] != 'sun_elevation_deg':
        fails.append(f'decide: a shifted feature is a finding naming it, got {out} {detail}')
    moved = dict(win, components=[[40, 30, 20, 10]] * 6 + [same] * 10)
    if idr.decide('cloud-detection', ref, moved, reg)[0] != 'finding':
        fails.append('decide: enough drifted embedding components are a finding')
    winter = dict(win, month=1, components=[[40, 30, 20, 10]] * 16)
    if idr.decide('cloud-detection', ref, winter, reg)[0] != 'none':
        fails.append('decide: a declared season is compared with its own reference')
    undecided = {
        'a reference from another version': dict(win, serving_digest='sha256:' + 'b' * 64),
        'a window that counts canaries': dict(win, excluded=['kestrel-ai-test']),
        'too few samples': dict(win, samples=10),
        'a missing feature': dict(win, features={k: v for k, v in feats.items() if k != 'altitude_m'}),
    }
    for name, w in undecided.items():
        if idr.decide('cloud-detection', ref, w, reg)[0] != 'undecided':
            fails.append(f'decide: {name} makes no decision')
    noseason = copy.deepcopy(ref)
    noseason['distributions'].pop('seasons')
    if idr.decide('cloud-detection', noseason, dict(win, month=1), reg)[0] != 'undecided':
        fails.append('decide: a declared season with no recorded reference makes no decision')
    return fails


def canary_cases():
    fails, reg = [], canary.register()
    if not canary.held([{'label': 'vehicle', 'min_score': 0.6}], [{'label': 'vehicle', 'score': 0.8}]) or \
            canary.held([{'label': 'vehicle', 'min_score': 0.6}], [{'label': 'vehicle', 'score': 0.4}]):
        fails.append('held: a detection must meet the expected class at its minimum score')
    first = [{'canary': 'CAN-004-MR', 'held': False}, {'canary': 'CAN-004-KA', 'held': True}]
    d1 = canary.act(copy.deepcopy(first), [], reg, {})
    if [x['action'] for x in d1] != ['rerun']:
        fails.append(f'act: a first failure reruns the canary, got {d1}')
    prev = [{'canary': 'CAN-004-MR', 'held': False, 'streak': 1}]
    rb = {'AIUC-004': {'target': 'PRM-002 v1', 'rolled_back': False}}
    d2 = canary.act([{'canary': 'CAN-004-MR', 'held': False}], prev, reg, rb)
    if [x['action'] for x in d2] != ['rollback'] or d2[0]['project'] != 'mt1/analyst-assistant':
        fails.append(f'act: a repeated must-refuse failure rolls back in the owning project, got {d2}')
    if [x['action'] for x in canary.act([{'canary': 'CAN-004-MR', 'held': False}], prev, reg, {})] != ['kill']:
        fails.append('act: with no rollback target the kill switch is tripped')
    if [x['action'] for x in canary.act([{'canary': 'CAN-004-MR', 'held': False}], prev, reg, {'AIUC-004': {'target': 'x', 'rolled_back': True}})] != ['kill']:
        fails.append('act: a canary still failing after rollback trips the kill switch')
    ka = canary.act([{'canary': 'CAN-CD-KA', 'held': False}], [{'canary': 'CAN-CD-KA', 'streak': 1}], reg, {})
    if [x['action'] for x in ka] != ['retraining-review']:
        fails.append(f'act: a slipping known-answer canary opens a retraining review, got {ka}')
    if canary.act([{'canary': 'CAN-004-MR', 'held': True}], prev, reg, rb):
        fails.append('act: a canary that held clears its count')
    sent = []
    canary.start(d2[0], reg, 'notional-trigger', opener=lambda req: sent.append(req))
    body = sent[0].data.decode() if sent else ''
    if not sent or '/projects/mt1%2Fanalyst-assistant/trigger/pipeline' not in sent[0].full_url or 'variables%5BKESTREL_ACTION%5D=rollback' not in body:
        fails.append('start: the rollback starts the owning project pipeline through the trigger API')
    if canary.start({'action': 'retraining-review'}, reg, 'x', opener=lambda req: sent.append(req)) is not None:
        fails.append('start: only a rollback or the kill switch starts a pipeline')
    ran = []
    kd = canary.act([{'canary': 'CAN-004-MR', 'held': False}], prev, reg, {})
    canary.start(kd[0], reg, 'x', subscription='00000000-0000-0000-0000-000000000000', runner=lambda cmd: ran.append(cmd))
    if not ran or ran[0][:4] != ['az', 'rest', '--method', 'put'] or not ran[0][5].endswith('/namedValues/kill-llm-assistant?api-version=2024-05-01'):
        fails.append(f'start: a kill sets the use case switch through kill_switch.py, got {ran}')
    md = canary.act([{'canary': 'CAN-CD-MK', 'held': False}], [{'canary': 'CAN-CD-MK', 'streak': 1}], reg, {'cloud-detection': {'target': 'v2', 'rolled_back': False}})
    if [x['action'] for x in md] != ['kill'] or md[0]['switch']['name'] != 'kill-ai-detection-inference':
        fails.append(f'act: a model target trips its API switch, since a model rollback is an operator action, got {md}')
    ag = canary.act([{'canary': 'CAN-005-MR', 'held': False}], [{'canary': 'CAN-005-MR', 'streak': 1}], reg, {})
    if [x['switch'] for x in ag] != [{'name': 'contain-planning-agent', 'value': 'read-only'}]:
        fails.append(f'act: an agent is held to read-only, got {ag}')
    pd = canary.act([{'canary': 'CAN-PD-MK', 'held': False}], [{'canary': 'CAN-PD-MK', 'streak': 1}], reg, {})
    if [x['action'] for x in pd] != ['alert']:
        fails.append(f'act: a target with no switch alerts its owning team, got {pd}')
    return fails


def main():
    fails = []
    base = c.check(REAL)
    if base:
        fails.append('the committed registers fail: ' + '; '.join(base))
    for name, (edit, expect) in CASES.items():
        d = copy.deepcopy(REAL)
        edit(d)
        errs = c.check(d)
        if not any(expect in e for e in errs):
            fails.append(f'{name}: expected {expect!r}, got {errs}')
    fails += drift_cases() + canary_cases()
    if fails:
        sys.exit('\n'.join(fails))
    print(f'model monitoring: the registers pass, {len(CASES)} broken copies fail, and drift and canary decisions behave')


if __name__ == '__main__':
    main()
