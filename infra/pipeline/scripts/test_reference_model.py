"""Prove reference_model.py builds a complete record from an MLflow run and refuses an
incomplete or self-approved one. AI-3.3.1.

The weights are written under a temporary directory outside the repository, removed at the end.
Run from the repository root: python infra/pipeline/scripts/test_reference_model.py
"""
import copy, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reference_model as rm  # noqa: E402

RUN = {'info': {'run_id': 'exp-41', 'experiment_id': '7'},
       'data': {'tags': [{'key': 'kestrel.workspace', 'value': 'ws-label-noise'},
                         {'key': 'mlflow.source.git.commit', 'value': '9' * 40},
                         {'key': 'kestrel.snapshots', 'value': 'lakefs://ml-training/eoir-2028q3@4f2a'},
                         {'key': 'kestrel.base_model', 'value': 'artifactory.kestrel.mil/ml-models/torchvision-detection@sha256:' + 'a' * 64}],
                'metrics': [{'key': 'map50', 'value': 0.61}]}}
failed = []
tmp = tempfile.mkdtemp()
try:
    open(os.path.join(tmp, 'model.safetensors'), 'wb').write(b'tensors')
    good = rm.record(RUN, tmp, 'eng-a', 'eng-b')
    print(f"{'passed' if not rm.check(good) else 'FAILED'}: a complete record {rm.check(good)}")
    failed += ['a complete record'] if rm.check(good) else []
    CASES = {
        'a self-approved promotion': (lambda r: r.update(approved_by='eng-a'), 'own promotion'),
        'no workspace tag': (lambda r: r.update(workspace=None), 'workspace is missing'),
        'no snapshots': (lambda r: r.update(snapshots=[]), 'snapshots is missing'),
        'a snapshot named by path': (lambda r: r.update(snapshots=['s3://kestrel-ml-training/eoir']), 'not a lakeFS snapshot'),
        'a base model named by tag': (lambda r: r.update(base_model='ml-models/torchvision-detection:latest'), 'not named by digest'),
        'a short commit': (lambda r: r.update(code_revision='9abc'), '40-digit'),
        'two weights files': (lambda r: r.update(weights_sha256=None), 'weights_sha256 is missing'),
        'no metrics': (lambda r: r.update(metrics={}), 'metrics is missing'),
    }
    for label, (change, expect) in CASES.items():
        r = copy.deepcopy(good)
        change(r)
        ok = any(expect in p for p in rm.check(r))
        print(f"{'rejected' if ok else 'ACCEPTED'}: {label}")
        failed += [] if ok else [label]
    scratch = rm.record({'info': RUN['info'], 'data': {'tags': [t for t in RUN['data']['tags'] if t['key'] != 'kestrel.base_model'],
                                                        'metrics': RUN['data']['metrics']}}, tmp, 'eng-a', 'eng-b')
    ok = scratch['base_model'].startswith('none') and not rm.check(scratch)
    print(f"{'passed' if ok else 'FAILED'}: a checkpoint trained from scratch")
    failed += [] if ok else ['from scratch']
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print('All cases behaved as expected')
