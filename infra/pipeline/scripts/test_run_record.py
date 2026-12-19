"""Prove run_record.py assembles a complete record from a run, and refuses an incomplete one.

The test builds a notional job as Azure Machine Learning accepts it, the entry point's
environment record, the run's metrics, the snapshots' provenance entries, a lock file, and
a weights file. The assembled record must pass and must feed ai_bom.py unchanged. Each
broken copy must be refused for its own reason.
Run from the repository root: python infra/pipeline/scripts/test_run_record.py
"""
import copy, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ai_bom  # noqa: E402
import run_record as rr  # noqa: E402

IMAGE = 'artifactory.kestrel.mil/ml/detection-train@sha256:' + '8' * 64
BASE = 'artifactory.kestrel.mil/ml-models/torchvision-detection-checkpoint@sha256:' + '5' * 64
JOB = {
    'name': 'cloud-detection-train-0142', 'experiment_name': 'cloud-detection',
    'tags': {'kestrel.commit': 'a' * 40, 'kestrel.definition_sha384': '6' * 96, 'kestrel.pipeline': '88123',
             'kestrel.base_model': BASE, 'kestrel.approach': 'supervised', 'kestrel.task': 'object detection'},
    'inputs': {'snapshot': {'type': 'uri_folder', 'mode': 'ro_mount', 'path': 'azureml://datastores/training_snapshots/paths/cloud-detection/4f2a/'},
               'environment_baseline': {'type': 'uri_file', 'path': '../environment-baseline.json'},
               'learning_rate': 0.001, 'epochs': 40, 'optimizer': 'adamw'},
    'creation_context': {'created_by': 'ml-training-submit'},
}
HPDIFF = {'baseline_sha256': '8' * 64, 'pipeline': 'cloud-detection', 'changed': {}, 'added': {}, 'removed': [],
          'decision': {'deviations': [], 'accounted_by': None, 'alert': False, 'halt': False, 'halt_reasons': []}}
ENV = {'environment_sha256': '7' * 64, 'verified': True, 'image': IMAGE, 'started': '2028-09-02T09:00:00Z', 'ended': '2028-09-02T14:05:00Z', 'exit_code': 0,
       'hyperparameter_diff': HPDIFF}
METRICS = {'map50': 0.812, 'loss': 0.231}
SNAPS = [{'input': 'snapshot', 'id': 'lakefs://ml-training/eoir-2028q3@4f2a', 'content_hash': '4' * 64, 'zone': 'ML training zone',
          'vendor_terms': ['Payload Vendor A, government purpose rights']}]

d = tempfile.mkdtemp()
lock = os.path.join(d, 'requirements.lock')
weights = os.path.join(d, 'model.safetensors')
open(lock, 'w', encoding='utf-8').write('torch==2.5.1 \\\n    --hash=sha256:' + '1' * 64 + '\n')
open(weights, 'wb').write(b'notional weights')


def build(job=JOB, env=ENV, mets=METRICS, snaps=SNAPS, requester='ingrid.solberg'):
    return rr.assemble(copy.deepcopy(job), copy.deepcopy(env), copy.deepcopy(mets), copy.deepcopy(snaps), lock, weights, 'cloud-detection', requester)


failed = []
good = build()
problems = rr.check(good)
checks = {
    'a complete run passes': not problems,
    'the hyperparameters are the literal inputs only': good['hyperparameters'] == {'learning_rate': 0.001, 'epochs': 40, 'optimizer': 'adamw'},
    'the snapshot comes from its provenance entry': good['snapshots'][0]['content_hash'] == '4' * 64,
    'the weights digest is the file itself': good['model']['sha256'] == rr.sha256(weights),
    'the base model is read from the tag': good['base_model']['sha256'] == '5' * 64,
    'every SCHEMA field is present': list(good) == rr.SCHEMA,
    'the AI-BOM accepts the record as it stands': ai_bom.generate(good, open(lock, encoding='utf-8').read(), weights)['specVersion'] == '1.6',
}
for label, ok in checks.items():
    print(f"{'passed' if ok else 'FAILED'}: {label} {problems if label == 'a complete run passes' and problems else ''}")
    failed += [] if ok else [label]


def without_tag(t):
    j = copy.deepcopy(JOB)
    j['tags'].pop(t)
    return j


CASES = {
    'no commit tag': (lambda: build(job=without_tag('kestrel.commit')), 'code_revision is missing'),
    'no definition digest': (lambda: build(job=without_tag('kestrel.definition_sha384')), 'definition_sha384 is missing'),
    'an environment the entry point did not verify': (lambda: build(env=dict(ENV, verified=False)), 'environment_sha256 is missing'),
    'an image by tag': (lambda: build(env=dict(ENV, image='artifactory.kestrel.mil/ml/detection-train:latest')), 'named by digest'),
    'no hyperparameters': (lambda: build(job=dict(JOB, inputs={k: v for k, v in JOB['inputs'].items() if isinstance(v, dict)})), 'hyperparameters is missing'),
    'no metrics logged': (lambda: build(mets={}), 'metrics is missing'),
    'a snapshot with no provenance entry': (lambda: build(snaps=[]), 'lacks its identifier'),
    'no requester': (lambda: build(requester=''), 'launched_by is missing'),
    'no end time, as after a crash': (lambda: build(env={k: v for k, v in ENV.items() if k != 'ended'}), 'ended is missing'),
    'an end before the start': (lambda: build(env=dict(ENV, ended='2028-09-01T00:00:00Z')), 'ended before it started'),
    'a short commit': (lambda: build(job=dict(JOB, tags=dict(JOB['tags'], **{'kestrel.commit': 'abc123'}))), 'code_revision is not'),
    'a run with no hyperparameter baseline': (lambda: build(env={k: v for k, v in ENV.items() if k != 'hyperparameter_diff'}), 'hyperparameter_diff is missing'),
    'a hyperparameter diff with no decision': (lambda: build(env=dict(ENV, hyperparameter_diff={k: v for k, v in HPDIFF.items() if k != 'decision'})), 'no approved baseline or decision'),
    'a run halted on a hyperparameter change': (lambda: build(env=dict(ENV, hyperparameter_diff=dict(HPDIFF, decision=dict(HPDIFF['decision'], halt=True)))), 'halted on a hyperparameter'),
}
for label, (make, expect) in CASES.items():
    found = rr.check(make())
    ok = any(expect in p for p in found)
    print(f"{'rejected' if ok else 'ACCEPTED'}: {label}")
    failed += [] if ok else [label]

# The command line: assemble writes the record and exits 1 on an incomplete run.
paths = {}
for name, obj in (('job', JOB), ('env', ENV), ('metrics', METRICS), ('snaps', {'snapshots': SNAPS}), ('empty', {})):
    paths[name] = os.path.join(d, f'{name}.json')
    json.dump(obj, open(paths[name], 'w', encoding='utf-8'))
out = os.path.join(d, 'run-record.json')
env = dict(os.environ, GITLAB_USER_LOGIN='ingrid.solberg')
cli = [sys.executable, os.path.join(HERE, 'run_record.py'), 'assemble', paths['job'], paths['env']]
ok_run = subprocess.run(cli + [paths['metrics'], paths['snaps'], lock, weights, 'cloud-detection', out], env=env, capture_output=True, text=True)
bad_run = subprocess.run(cli + [paths['empty'], paths['snaps'], lock, weights, 'cloud-detection', out], env=env, capture_output=True, text=True)
for label, ok in (('the command writes a complete record', ok_run.returncode == 0 and json.load(open(out, encoding='utf-8'))['run_id'] == JOB['name']),
                  ('the command refuses a run with no metrics', bad_run.returncode == 1 and 'cannot be promoted' in bad_run.stderr)):
    print(f"{'passed' if ok else 'FAILED'}: {label}")
    failed += [] if ok else [label]

if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(checks) + len(CASES) + 2} cases behaved as expected')
