"""Prove reproduce.py samples repeatably, rebuilds a run from its record alone, refuses a
record it cannot rebuild, and treats any divergence as a finding. AI-3.2.2.

The run records are invented, in run_record.py's form, with dates in 2099.
Run from the repository root: python infra/pipeline/scripts/test_reproduce.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reproduce as rp  # noqa: E402
import run_record  # noqa: E402

failures = []


def expect(name, ok):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failures.append(name)


REC = {
    'run_id': 'cloud-detection-train-0142', 'experiment': 'cloud-detection', 'code_revision': 'a' * 40,
    'definition_sha384': '6' * 96, 'pipeline': '88123', 'image': 'artifactory.kestrel.mil/ml/detection-train@sha256:' + '8' * 64,
    'environment_sha256': '7' * 64, 'dependency_lock_sha256': '1' * 64,
    'hyperparameters': {'learning_rate': 0.001, 'epochs': 40, 'optimizer': 'adamw', 'seed': 20990101},
    'snapshots': [{'input': 'snapshot', 'id': 'lakefs://ml-training/eoir-2099q1@4f2a', 'content_hash': '4' * 64,
                   'zone': 'ML training zone', 'vendor_terms': ['Payload Vendor A, government purpose rights']}],
    'base_model': {'name': 'torchvision-detection-checkpoint', 'sha256': '5' * 64,
                   'registry_path': 'artifactory.kestrel.mil/ml-models/torchvision-detection-checkpoint'},
    'approach': 'supervised', 'task': 'object detection', 'metrics': {'map50': 0.812, 'loss': 0.231, 'iou_custom': 0.7},
    'launched_by': {'job_creator': 'ml-training-submit', 'requested_by': 'ingrid.solberg'},
    'started': '2099-01-02T09:00:00Z', 'ended': '2099-01-02T14:05:00Z',
    'model': {'name': 'cloud-detection', 'sha256': '9' * 64},
    'hyperparameter_diff': {'baseline_sha256': '8' * 64, 'decision': {'halt': False}},
}
expect('the invented record is complete under run_record.py', run_record.check(REC) == [])

# (1) Sampling.
recs = [{**REC, 'run_id': f'run-{i:04d}'} for i in range(2000)]
a = rp.sample('2099-01-key', recs)
expect('the same key draws the same runs', a == rp.sample('2099-01-key', recs))
expect('another month draws other runs', a != rp.sample('2099-02-key', recs))
expect('the draw is near the register rate', abs(len(a) / 2000 - rp.REG['sample']['other_signed_rate']) < 0.03)
expect('every promotion-bound run is drawn', 'run-0007' in rp.sample('2099-01-key', recs, bound={'run-0007'}))

# (2) The plan, from the record alone.
job = rp.plan(REC)
expect('the reproduction runs in its own experiment', job['experiment_name'] == 'cloud-detection-reproduction')
expect('it is tagged with the run it reproduces', job['tags']['kestrel.reproduces'] == REC['run_id'])
expect('it mounts the snapshot by its pinned commit', job['inputs']['snapshot']['path'] == 'lakefs://ml-training/eoir-2099q1@4f2a')
expect('it passes the literal hyperparameters, seed included', job['inputs']['seed'] == 20990101 and job['inputs']['epochs'] == 40)
expect('it runs the recorded image by digest', job['environment'] == REC['image'])
expect('it sets the deterministic cuBLAS workspace and the hash seed',
       job['environment_variables'] == {'CUBLAS_WORKSPACE_CONFIG': ':4096:8', 'PYTHONHASHSEED': '20990101'})
expect('it names the base model by digest', job['tags']['kestrel.base_model'].endswith('@sha256:' + '5' * 64))
scratch = {**REC, 'base_model': {'name': 'none, trained from scratch', 'sha256': None}}
expect('a model trained from scratch has no base tag', 'kestrel.base_model' not in rp.plan(scratch)['tags'])
for name, broken in [('a record with no seed', {**REC, 'hyperparameters': {'learning_rate': 0.001}}),
                     ('an incomplete record', {**REC, 'image': None})]:
    try:
        rp.plan(broken)
        expect(f'refuses {name}', False)
    except ValueError as e:
        expect(f'refuses {name}', 'seed' in str(e) or 'incomplete' in str(e))

# (3) The comparison.
same = {**copy.deepcopy(REC), 'run_id': 'cloud-detection-reproduce-0142', 'metrics': {'map50': 0.8155, 'loss': 0.24, 'iou_custom': 0.703}}
r = rp.compare(REC, same)
expect('metrics within tolerance reproduce', r['outcome'] == 'reproduced' and r['findings'] == [])
expect('differing weights are reported, not failed', r['weights_identical'] is True)
r = rp.compare(REC, {**same, 'model': {'name': 'cloud-detection', 'sha256': '0' * 64}})
expect('different weights alone still reproduce', r['outcome'] == 'reproduced' and r['weights_identical'] is False)
r = rp.compare(REC, {**same, 'metrics': {**same['metrics'], 'map50': 0.80}})
expect('a metric past its tolerance diverges', r['outcome'] == 'diverged' and 'map50' in r['findings'][0])
expect('a divergence goes to the ML Team with a due date', r['finding_to'] == 'ML Team' and r['due_days'] == 30)
r = rp.compare(REC, {**same, 'metrics': {**same['metrics'], 'iou_custom': 0.71}})
expect('an unnamed metric is held to the default tolerance', r['outcome'] == 'diverged')
r = rp.compare(REC, {**same, 'metrics': {'map50': 0.812, 'loss': 0.231}})
expect('a metric the reproduction did not log diverges', r['outcome'] == 'diverged')
r = rp.compare(REC, {**same, 'environment_sha256': '3' * 64})
expect('a different environment diverges', r['outcome'] == 'diverged' and 'environment_sha256' in r['findings'][0])
r = rp.compare(REC, {**same, 'snapshots': [{**REC['snapshots'][0], 'content_hash': '2' * 64}]})
expect('a different snapshot diverges', any('snapshots' in f for f in r['findings']))

if failures:
    print(f'{len(failures)} failure(s)')
    sys.exit(1)
print('Reproduction: sampling, the plan from the record alone, and divergence as a finding hold')
