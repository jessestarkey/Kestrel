"""Prove model_source.py trusts only registered models from the model registry, and that its
register check rejects broken copies. AI-9.6.1 and AI-9.6.2.

Run from the repository root: python infra/kubernetes/admission/test_model_source.py
"""
import os, shutil, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import model_source as ms  # noqa: E402

A, B = 'sha256:' + 'a' * 64, 'sha256:' + 'b' * 64
REGS = ms.sources()['registries']
VERSIONS = {A: {'model': 'cloud-detection', 'version': '1.0.0', 'environments': ['cloud']},
            B: {'model': 'onboard-detection', 'version': '1.0.0', 'environments': ['edge']}}
failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


def pod(name, statuses, label=True):
    labels = {'serving.kserve.io/inferenceservice': name} if label else {}
    return {'metadata': {'name': f'{name}-predictor-0', 'namespace': 'cloud-detection', 'labels': labels},
            'status': {'containerStatuses': [{'name': n, 'imageID': i} for n, i in statuses]}}


SERVER = ('kserve-container', f'artifactory.kestrel.mil/platform/detection-server@{A}')
PODS = {'spoke': 'ml-prod', 'items': [
    pod('good', [SERVER, ('modelcar', f'artifactory.kestrel.mil/ml-models/cloud-detection@{A}')]),
    pod('unregistered', [SERVER, ('modelcar', f'artifactory.kestrel.mil/ml-models/cloud-detection@sha256:{"c" * 64}')]),
    pod('cached', [SERVER, ('modelcar', f'artifactory.kestrel.mil/dockerhub/someone/detector@{A}')]),
    pod('initializer', [SERVER]),
    pod('edge-only', [SERVER, ('modelcar', f'docker-pullable://artifactory.kestrel.mil/ml-models/onboard-detection@{B}')]),
    pod('not-a-predictor', [SERVER], label=False),
]}
res = {r['deployment']: r for r in ms.kserve(PODS, REGS, VERSIONS)}
expect('a registered cloud model from the registry is trusted', res['InferenceService/good']['trusted'] and res['InferenceService/good']['model'] == 'cloud-detection')
expect('an unregistered digest is untrusted', not res['InferenceService/unregistered']['trusted'])
expect('a cached public model is untrusted', not res['InferenceService/cached']['trusted'])
expect('a predictor with no modelcar has no resolvable source', not res['InferenceService/initializer']['trusted'] and 'modelcar' in res['InferenceService/initializer']['reason'])
expect('an edge-only version served in the cloud is untrusted', not res['InferenceService/edge-only']['trusted'])
expect('a pod that serves no model is not judged', len(res) == 5)

pins = [{'deployments': ['gpt-4o-ml-prod'], 'name': 'gpt-4o', 'version': '2024-11-20'}]
hosted = {r['deployment']: r for r in ms.hosted([
    {'name': 'gpt-4o-ml-prod', 'properties': {'model': {'name': 'gpt-4o', 'version': '2024-11-20'}}},
    {'name': 'gpt-4o-ml-prod-2', 'properties': {'model': {'name': 'gpt-4o', 'version': '2024-11-20'}}}], pins)}
expect('a hosted deployment on its pin is trusted', hosted['gpt-4o-ml-prod']['trusted'])
expect('a hosted deployment with no pin is untrusted', not hosted['gpt-4o-ml-prod-2']['trusted'])
moved = ms.hosted([{'name': 'gpt-4o-ml-prod', 'properties': {'model': {'name': 'gpt-4o', 'version': '2025-01-01'}}}], pins)
expect('a hosted deployment moved off its pin is untrusted', not moved[0]['trusted'])

edge = {r['deployment']: r for r in ms.edge([
    {'platform': 'spares', 'unit': 'SPARE-01', 'model': f'artifactory.kestrel.mil/ml-models/onboard-detection@{B}'},
    {'platform': 'fleet', 'unit': 'TAIL-07', 'model': f'artifactory.kestrel.mil/ml-models/cloud-detection@{A}'},
    {'platform': 'fleet', 'unit': 'TAIL-08', 'model': None}], REGS, VERSIONS)}
expect('a registered edge version on a spare is trusted', edge['SPARE-01']['trusted'])
expect('a cloud-only version on an aircraft is untrusted', not edge['TAIL-07']['trusted'])
expect('an aircraft with no recorded model is untrusted', not edge['TAIL-08']['trusted'])

# The register check, on a copy of the infra tree's files it reads.
expect('the real register passes its check', ms.check() == [])
tmp = tempfile.mkdtemp()
try:
    for rel in ('kubernetes/admission/model-sources.yaml', 'kubernetes/admission/policies/constraints/model-source.yaml', 'artifactory/repositories.yaml'):
        os.makedirs(os.path.join(tmp, os.path.dirname(rel)), exist_ok=True)
        shutil.copy(os.path.join(INFRA, rel), os.path.join(tmp, rel))

    def broken(rel, change, want):
        path = os.path.join(tmp, rel)
        keep = open(path, encoding='utf-8').read()
        d = yaml.safe_load(keep)
        change(d)
        yaml.safe_dump(d, open(path, 'w', encoding='utf-8'))
        got = ms.check(tmp)
        open(path, 'w', encoding='utf-8').write(keep)
        expect(f'check rejects {want}', any(want in e for e in got))

    broken('kubernetes/admission/model-sources.yaml', lambda d: d['registries'][0].update(kind='remote'), 'must be a local Artifactory repository')
    broken('kubernetes/admission/model-sources.yaml', lambda d: d['registries'][0].update(repository='ml-cache'), 'is not in infra/artifactory/repositories.yaml')
    broken('kubernetes/admission/policies/constraints/model-source.yaml', lambda d: d['spec']['parameters']['prefixes'].append('artifactory.kestrel.mil/dockerhub/'), 'allow exactly the registries')
    broken('kubernetes/admission/model-sources.yaml', lambda d: d['decisions'][0].pop('why'), 'needs its source, decision, and reason')
finally:
    shutil.rmtree(tmp, ignore_errors=True)

if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print('model_source.py trusts only registered models from the model registry, and its check rejects broken registers')
