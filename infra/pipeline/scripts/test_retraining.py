"""Prove the retraining and model registration scripts refuse what they should.

Covers retraining_scan.py, retraining_patch.py, retraining_live.py, retraining_integrity.py,
eval_partition.py, evaluation_gate.py, register_model.py, retraining_validate.py, and
retraining_screen.py, each with sound input that passes and broken input that fails for
its own reason. AI-6.7.1, AI-7.1 to AI-7.3, and AI-9.3.
Run from the repository root: python infra/pipeline/scripts/test_retraining.py
"""
import copy, datetime as dt, os, shutil, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import eval_partition, evaluation_gate, register_model, retraining_integrity, retraining_live, retraining_patch, retraining_scan  # noqa: E402

failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


# retraining_scan.py
REG = retraining_scan.load()
comps = REG['assessment']['components']
results = [{'component': c['id'], 'scanner': c['scan'], 'scanned_at': '2099-03-01', 'findings': []} for c in comps]
results[2]['findings'] = [{'id': 'CVE-2099-0001', 'package': 'openssl', 'fixed_version': '3.0.99'}]
tickets, problems = retraining_scan.assess(REG, results, '2099-03')
expect('every component scanned passes, with one ticket', not problems and len(tickets) == 1 and 'fix-available' in tickets[0]['labels'])
_, problems = retraining_scan.assess(REG, results[1:], '2099-03')
expect('a component with no result fails', any(comps[0]['id'] in p for p in problems))
stale = copy.deepcopy(results)
stale[0]['scanned_at'] = '2099-01-01'
_, problems = retraining_scan.assess(REG, stale, '2099-03')
expect("last month's result does not count", any(comps[0]['id'] in p for p in problems))
wrong = copy.deepcopy(results)
wrong[2]['scanner'] = 'acas'
_, problems = retraining_scan.assess(REG, wrong, '2099-03')
expect('a result from the wrong scanner fails', any('scanned by acas' in p for p in problems))
_, problems = retraining_scan.assess(REG, results + [{'component': 'mystery', 'scanner': 'xray', 'scanned_at': '2099-03-01'}], '2099-03')
expect('an unlisted component fails', any('mystery' in p for p in problems))

# retraining_patch.py
T = lambda comp, pkg, fixed, opened='2099-03-01', due='2099-03-15': {'key': 'VULN-1', 'component': comp, 'package': pkg, 'fixed_version': fixed, 'discovered': opened, 'due': due}
acts = retraining_patch.decide(REG, [T('training-base', 'openssl', '3.0.99'), T('training-base', 'torch', '2.9'), T('orchestrator', 'x', '1'),
                                     T('build-base', 'zlib', None)], dt.date(2099, 3, 2))
expect('an image finding with a fix is rebuilt in its project', acts[0]['action'] == 'rebuild' and acts[0]['project'] == 'ml/training-images')
expect('a framework fix goes to the dependency policy', acts[1]['action'] == 'dependency')
expect('a managed component waits on its provider', acts[2]['action'] == 'provider')
expect('no fix yet waits', acts[3]['action'] == 'wait')
expect('nothing escalates early', not any(a['escalate'] for a in acts))
late = retraining_patch.decide(REG, [T('training-base', 'openssl', '3.0.99')], dt.date(2099, 3, 9))
expect('half the deadline gone escalates to the ML Team lead and the ISSM', late[0]['escalate'] and 'ISSM' in late[0]['escalate_to'])
rows = [{'key': 'VULN-9', 'summary': 'CVE-2099-0002 in federated-aggregator (flwr)', 'labels': ['retraining', 'retraining-federated-aggregator', 'fix-available'], 'opened': '2099-03-01', 'due': '2099-04-01'},
        {'key': 'VULN-10', 'summary': 'CVE-2099-0003 on host1', 'labels': ['acas'], 'opened': '2099-03-01', 'due': '2099-04-01'}]
conv = retraining_patch.from_rows(rows)
expect('only retraining rows are read, with their component and package', len(conv) == 1 and conv[0]['component'] == 'federated-aggregator' and conv[0]['package'] == 'flwr')

# retraining_live.py and retraining_integrity.py
RECORD = {'schedule': {'name': 'retraining', 'trigger': {'type': 'cron', 'expression': '0 2 * * 0'}, 'create_job': 'azureml:detection-retrain', 'enabled': True},
          'datastores': {'training_snapshots': {'account': 'stkestrelmltrain', 'container': 'snapshots'}},
          'feature_store': 'ml-training', 'compute': 'gpu-training',
          'identity': {'type': 'user_assigned', 'user_assigned': '/subscriptions/x/ml-training'},
          'promotion': 'artifactory.kestrel.mil/ml-models/cloud-detection'}
SCHED = {'name': 'retraining', 'is_enabled': True, 'trigger': {'type': 'cron', 'expression': '0 2 * * 0'},
         'create_job': {'id': 'azureml:detection-retrain', 'settings': {'default_compute': 'gpu-training'},
                        'identity': {'type': 'user_assigned', 'user_assigned_identities': [{'resource_id': '/subscriptions/x/ml-training'}]},
                        'tags': {'kestrel.feature_store': 'ml-training', 'kestrel.promotion_target': 'artifactory.kestrel.mil/ml-models/cloud-detection'}},
         'tags': {}}
DS = {'training_snapshots': {'account': 'stkestrelmltrain', 'container': 'snapshots'}}
ACT = [{'operationName': {'value': 'Microsoft.MachineLearningServices/workspaces/datastores/write'}, 'status': {'value': 'Succeeded'},
        'caller': 'someone@kestrel.mil', 'claims': {'appid': 'studio-app'}, 'eventTimestamp': '2099-03-01T00:00:00Z'}]
live = retraining_live.build(SCHED, DS, [], RECORD)
expect('the live state of an unchanged pipeline matches its record', retraining_integrity.compare(RECORD, live, set()) == [])
moved = retraining_live.build(SCHED, {'training_snapshots': {'account': 'stattacker', 'container': 'snapshots'}}, ACT, RECORD)
diffs = retraining_integrity.compare(RECORD, moved, set())
expect('a datastore repointed under its old name is a difference, with who and how', len(diffs) == 1 and diffs[0]['field'] == 'datastores.training_snapshots.account'
       and diffs[0]['identity'] == 'someone@kestrel.mil' and diffs[0]['interface'] == 'studio-app' and not diffs[0]['accounted'])
s2 = copy.deepcopy(SCHED)
s2['trigger']['expression'] = '*/5 * * * *'
s2['tags'] = {'kestrel.request': 'CHG-1234'}
d2 = retraining_integrity.compare(RECORD, retraining_live.build(s2, DS, [], RECORD), {'CHG-1234'})
expect('a change an approved request cites is accounted for', len(d2) == 1 and d2[0]['accounted'])
d3 = retraining_integrity.compare(RECORD, retraining_live.build(s2, DS, [], RECORD), {'CHG-9999'})
expect('a request that is not approved does not account for it', not d3[0]['accounted'])
s4 = copy.deepcopy(SCHED)
s4['create_job']['tags']['kestrel.promotion_target'] = 'artifactory.kestrel.mil/ml-models/other'
expect('a changed promotion target is a difference', any(d['field'] == 'promotion' for d in retraining_integrity.compare(RECORD, retraining_live.build(s4, DS, [], RECORD), set())))
expect('an open difference with no disposition holds the next cycle', retraining_integrity.gate(diffs) != [])
expect('a dispositioned difference releases it', retraining_integrity.gate([dict(diffs[0], disposition='reverted')]) == [])
expect('an invented disposition does not release it', retraining_integrity.gate([dict(diffs[0], disposition='ignored')]) != [])

# eval_partition.py
share = eval_partition.share()
ids = [f'item-{i}' for i in range(4000)]
held = [i for i in ids if eval_partition.assign(i, share) == 'holdout']
expect('the holdout share is close to the register', abs(len(held) / len(ids) - share) < 0.03)
expect('an item keeps its partition', all(eval_partition.assign(i, share) == 'holdout' for i in held[:50]))

# evaluation_gate.py
tmp = tempfile.mkdtemp()
try:
    os.makedirs(os.path.join(tmp, 'src'))
    os.makedirs(os.path.join(tmp, 'definitions', 'jobs'))
    open(os.path.join(tmp, 'src', 'evaluate.py'), 'w').write('print(1)\n')
    for f in ('environment-baseline.json', 'hyperparameter-baseline.json'):
        open(os.path.join(tmp, 'definitions', f), 'w').write('{}\n')
    D = 'sha256:' + 'a' * 64
    IMG = f'artifactory.kestrel.mil/ml/training-base@{D}'
    JOB = {'code': '../../src', 'command': 'kestrel-train --baseline ${{inputs.environment_baseline}} --hyperparameters ${{inputs.hyperparameter_baseline}} -- python evaluate.py',
           'identity': {'type': 'managed'}, 'compute': 'azureml:gpu-evaluation', 'environment': {'image': IMG},
           'environment_variables': {'KESTREL_IMAGE_DIGEST': IMG},
           'inputs': {'environment_baseline': {'type': 'uri_file', 'path': '../environment-baseline.json'},
                      'hyperparameter_baseline': {'type': 'uri_file', 'path': '../hyperparameter-baseline.json'},
                      'holdout': {'type': 'uri_folder', 'path': 'azureml://datastores/evaluation_holdout/paths/cycle-1/', 'mode': 'ro_mount'}},
           'outputs': {'metrics': {'type': 'uri_folder', 'path': 'azureml://datastores/evaluation_results/paths/evaluations/${{name}}/'}},
           'tags': {'kestrel.candidate': f'artifactory.kestrel.mil/ml-models/cloud-detection@{D}'}}
    path = os.path.join(tmp, 'definitions', 'jobs', 'evaluate.yml')

    def gate(change=None):
        j = copy.deepcopy(JOB)
        if change:
            change(j)
        yaml.safe_dump(j, open(path, 'w'))
        return evaluation_gate.check(tmp, path)

    expect('a sound evaluation job passes', gate() == [])
    expect('an evaluation on the training cluster is refused', any('gpu-evaluation' in p for p in gate(lambda j: j.update(compute='azureml:gpu-training'))))
    expect('an evaluation reading a training snapshot is refused', any('input train' in p for p in gate(lambda j: j['inputs'].update(train={'type': 'uri_folder', 'path': 'azureml://datastores/training_snapshots/paths/x/'}))))
    expect('an evaluation writing a model is refused', any('is a model' in p for p in gate(lambda j: j['outputs'].update(weights={'type': 'mlflow_model', 'path': 'azureml://datastores/evaluation_results/paths/evaluations/${{name}}/w'}))))
    expect('a candidate named by tag is refused', any('kestrel.candidate' in p for p in gate(lambda j: j['tags'].update({'kestrel.candidate': 'artifactory.kestrel.mil/ml-models/cloud-detection:1.0'}))))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# register_model.py
models = yaml.safe_load(open(os.path.join(os.path.dirname(os.path.dirname(HERE)), 'inventory', 'applications.yaml'), encoding='utf-8'))['models']
REC = dict(models['onboard-detection'], versions=[])
CERT = {'version': '1.0.0', 'artifact': 'artifactory.kestrel.mil/ml-models/onboard-detection@sha256:' + 'b' * 64, 'run_id': 'detection-train-0001',
        'snapshots': ['c' * 64], 'definition_sha384': 'd' * 96,
        'serving_config': {'kind': 'offline-package', 'path': 'packages/onboard-detection/1.0.0/manifest.json', 'sha256': 'e' * 64},
        'environments': ['edge'], 'use_cases': ['AIUC-001'], 'aircraft': ['SPARE-01'], 'certification': 'CERT-2099-001', 'acceptance_passed': ['AIUC-001'], 'card_sha256': 'c' * 64,
        'release_score': {'decision': 'promote', 'path': 'full', 'inputs_sha256': 'f' * 64, 'results': {'evasion': []}},
        'optimization': {'id': 'OPT-2099-001', 'technique': 'OPT-Q8', 'source_version': '0.9.0'}}
TODAY = dt.date(2099, 3, 1)
entry = register_model.decide(REC, CERT, TODAY)
expect('a complete certification registers a version', entry['registered'] == '2099-03-01' and entry['aircraft'] == ['SPARE-01'])
REFUSE = {
    'no record': (None, CERT),
    'a retired record': (dict(REC, lifecycle='retired'), CERT),
    'a record with no accountable owner': (dict(REC, accountable_owner=None), CERT),
    'a model outside the model registry': (REC, dict(CERT, artifact='artifactory.kestrel.mil/platform/x@sha256:' + 'b' * 64)),
    'a model by tag': (REC, dict(CERT, artifact='artifactory.kestrel.mil/ml-models/onboard-detection:1.0.0')),
    'no serving configuration digest': (REC, dict(CERT, serving_config={'kind': 'offline-package', 'path': 'x'})),
    'a use case the model does not serve': (REC, dict(CERT, use_cases=['AIUC-002'], acceptance_passed=['AIUC-002'])),
    'a use case that has not passed acceptance': (REC, dict(CERT, acceptance_passed=[])),
    'an edge version with no aircraft': (REC, dict(CERT, aircraft=[])),
    'a cloud version on aircraft': (REC, dict(CERT, environments=['cloud'])),
    'a snapshot named by tag': (REC, dict(CERT, snapshots=['latest'])),
    'a version registered twice': (dict(REC, versions=[entry]), CERT),
    'a first-party model with no accepted card': (REC, dict(CERT, card_sha256=None)),
    'a candidate with no release score': (REC, dict(CERT, release_score=None)),
    'a blocked release score': (REC, dict(CERT, release_score=dict(CERT['release_score'], decision='block'))),
    'a release score with no inputs digest': (REC, dict(CERT, release_score=dict(CERT['release_score'], inputs_sha256='x'))),
    'an optimized version on the fast path': (REC, dict(CERT, release_score=dict(CERT['release_score'], path='envelope'))),
    'an optimized version naming no event': (REC, dict(CERT, optimization={'technique': 'OPT-Q8', 'source_version': '0.9.0'})),
}
for name, (rec, cert) in REFUSE.items():
    try:
        register_model.decide(rec, cert, TODAY)
        expect(f'refuses {name}', False)
    except ValueError:
        expect(f'refuses {name}', True)

# retraining_validate.py. AI-7.2.1.
import retraining_validate, retraining_screen  # noqa: E402
VREG = retraining_validate.load()
CLOUD = retraining_validate.schema(VREG, 'cloud-detection-corrections')
FED = retraining_validate.schema(VREG, 'onboard-detection-updates')
GOOD = {'id': 'fb-1', 'format': 'correction-v1', 'model': 'cloud-detection', 'model_version': CLOUD['model_version'],
        'inference_id': 'inf-00a1', 'modality': 'eoir', 'label': 'vessel', 'previous_label': 'no-object',
        'bbox': [0.1, 0.2, 0.3, 0.3], 'gsd_m': 0.5, 'submitted_by': '0' * 8 + '-0000-0000-0000-' + '0' * 12}
expect('a sound correction is admitted', retraining_validate.validate(CLOUD, GOOD) == [])
BAD = {
    'a label outside the vocabulary': (dict(GOOD, label='tank'), 'label vocabulary'),
    'another model version': (dict(GOOD, model_version='9.9.9'), 'model version'),
    'a box outside the frame': (dict(GOOD, bbox=[0.9, 0.2, 0.3, 0.3]), 'inside the frame'),
    'a ground sample distance out of range': (dict(GOOD, gsd_m=50), 'outside'),
    'a value that is not finite': (dict(GOOD, gsd_m=float('nan')), 'outside'),
    'a missing field': ({k: v for k, v in GOOD.items() if k != 'previous_label'}, 'previous_label is missing'),
    'a field the schema does not name': (dict(GOOD, confidence=0.9), 'does not name'),
    'an unapproved format': (dict(GOOD, format='free-text'), 'format'),
    'an unknown modality': (dict(GOOD, modality='lidar'), 'modality'),
}
for name, (rec, want) in BAD.items():
    got = retraining_validate.validate(CLOUD, rec)
    expect(f'rejects {name}', any(want in p for p in got))
res = retraining_validate.run(CLOUD, [GOOD, dict(GOOD, id='fb-2', gsd_m=50)])
expect('a rejected record is never repaired into the admitted set', len(res['admitted']) == 1 and res['admitted'][0] is GOOD and res['rejected'][0]['record'] == 'fb-2')
MAN = {'head.weight': {'shape': [8, 256], 'dtype': 'float32'}, 'head.bias': {'shape': [8], 'dtype': 'float32'}}
UPD = {'format': 'federated-update-safetensors', 'model': 'onboard-detection', 'model_version': FED['model_version'], 'tail_number': 'KS-04',
       'round': 'r-0012', 'examples': 900, 'tensors': {'head.weight': {'shape': [8, 256], 'dtype': 'float32', 'finite': True},
                                                         'head.bias': {'shape': [8], 'dtype': 'float32', 'finite': True}}}
expect('a sound federated update is admitted', retraining_validate.validate(FED, UPD, MAN) == [])
odd = copy.deepcopy(UPD)
odd['tensors']['head.bias'] = {'shape': [9], 'dtype': 'float32', 'finite': True}
expect('rejects an update whose layer shape differs', any('head.bias' in p for p in retraining_validate.validate(FED, odd, MAN)))
odd = copy.deepcopy(UPD)
odd['tensors']['head.weight']['finite'] = False
expect('rejects an update holding a value that is not finite', any('not finite' in p for p in retraining_validate.validate(FED, odd, MAN)))
odd = copy.deepcopy(UPD)
odd['tensors']['backbone.extra'] = {'shape': [1], 'dtype': 'float32', 'finite': True}
expect('rejects an update with an extra layer', any('extra' in p for p in retraining_validate.validate(FED, odd, MAN)))
expect('rejects an update checked without the manifest', any('manifest' in p for p in retraining_validate.validate(FED, UPD, None)))

# retraining_screen.py. AI-7.2.2.
EDGES = [1, 2, 3, 4, 5, 6, 7, 8, 9]
PROFILE = {'model': 'cloud-detection', 'model_version': '1.0.0', 'snapshot': 'snap-1',
           'classes': {'vessel': 0.5, 'aircraft': 0.5},
           'features': {'gsd': {'edges': EDGES, 'by_label': {'vessel': {'mean': 5.0, 'std': 3.0}, 'aircraft': {'mean': 5.0, 'std': 3.0}}}}}


def rset(n=40, **over):
    recs = []
    for i in range(n):
        recs.append({'id': f'r{i}', 'sha256': f'{i:064x}', 'label': 'vessel' if i % 2 else 'aircraft',
                     'submitted_by': f'u{i % 8}', 'features': {'gsd': 0.5 + (i % 10)}})
    out = {'id': 'WIN-1', 'model': 'cloud-detection', 'model_version': '1.0.0', 'records': recs}
    out.update(over)
    return out


def clean(n):
    return [{} for _ in range(n)]


r = retraining_screen.screen(PROFILE, rset(), clean(40))
expect('a set matching its training profile passes', r['status'] == 'passed' and not r['flagged'])
s = rset()
for x in s['records'][:20]:
    x['label'] = 'vessel'
r = retraining_screen.screen(PROFILE, s, clean(40))
expect('a class that grew past its shift is held', r['status'] == 'held' and 'class vessel' in r['movement'])
s = rset()
for x in s['records'][:24]:
    x['features']['gsd'] = 9.5
r = retraining_screen.screen(PROFILE, s, clean(40))
expect('a feature decile that filled up is held by its PSI', 'feature gsd' in r['movement'] and any('decile 10' in why for f in r['flagged'] for why in f['reasons']))
s = rset()
s['records'][3]['features']['gsd'] = 40
r = retraining_screen.screen(PROFILE, s, clean(40))
expect("a record unusual for its own label is held", [f['id'] for f in r['flagged']] == ['r3'])
s = rset()
issues = clean(40)
for i in range(5):
    issues[i] = {'is_near_duplicate_issue': True, 'near_duplicate_sets': [j for j in range(5) if j != i]}
r = retraining_screen.screen(PROFILE, s, issues)
expect('a near-duplicate cluster is held through the poisoning screen', {f['id'] for f in r['flagged']} >= {'r0', 'r1', 'r2', 'r3', 'r4'})
r = retraining_screen.screen(PROFILE, rset(model_version='2.0.0'), clean(40))
expect('a set for another model version is held whole', r['status'] == 'held' and r['corpus_problems'])
r = retraining_screen.screen(PROFILE, rset(), clean(39))
expect('a screen that did not cover every record is held whole', r['status'] == 'held' and r['corpus_problems'])

built = retraining_screen.profile('cloud-detection', '1.0.0', 'snap-1', rset()['records'])
r = retraining_screen.screen(built, rset(), clean(40))
expect('a profile built from the training records passes those records', r['status'] == 'passed' and len(built['features']['gsd']['edges']) == 9)

if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print('the retraining and model registration scripts pass sound input and refuse each broken case')
