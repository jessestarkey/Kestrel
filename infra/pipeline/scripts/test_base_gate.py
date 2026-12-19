"""Prove base_gate.py admits a starting checkpoint only with one proven origin, and refuses by
default. AI-3.3.2 and AI-1.5.2.

Run from the repository root: python infra/pipeline/scripts/test_base_gate.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import base_gate as bg  # noqa: E402

D = 'a' * 64
BASE = f'artifactory.kestrel.mil/ml-models/reference/detection@sha256:{D}'
SCAN = {'scanner': 'modelscan', 'result': 'clean'}
PROV = {'catalog_id': 'torchvision-detection-checkpoint', 'admitted': {'model.safetensors': 'b' * 64}}
REF = {'run_id': 'exp-41', 'files': {'model.safetensors': 'c' * 64}}
SIG = {'kestrel.reference': 'true', 'kestrel.run-id': 'exp-41'}
BOM = {'metadata': {'component': {'type': 'machine-learning-model', 'hashes': [{'alg': 'SHA-256', 'content': 'd' * 64}]}}}
GOOD = {
    'an external checkpoint': ({'scan': SCAN, 'provenance': PROV}, 'external'),
    'a signed reference model': ({'scan': SCAN, 'reference': REF, 'reference_sig': SIG}, 'reference'),
    'a signed training run': ({'scan': SCAN, 'aibom': BOM}, 'trained'),
}
BAD = {
    'a base named by tag': (BASE.split('@')[0] + ':latest', {'scan': SCAN, 'provenance': PROV}, 'named by digest'),
    'a base outside the model registry': (BASE.replace('ml-models', 'docker-local'), {'scan': SCAN, 'provenance': PROV}, 'named by digest'),
    'no scan attestation': (BASE, {'provenance': PROV}, 'never passed intake'),
    'no origin at all': (BASE, {'scan': SCAN}, 'no origin is proven'),
    'an unapproved catalog model': (BASE, {'scan': SCAN, 'provenance': dict(PROV, catalog_id='ultralytics-yolo')}, 'not an approved catalog model'),
    'a reference signature without its record': (BASE, {'scan': SCAN, 'reference_sig': SIG}, 'needs both'),
    'a reference record without its signature': (BASE, {'scan': SCAN, 'reference': REF}, 'needs both'),
    'an ordinary signature claiming a reference': (BASE, {'scan': SCAN, 'reference': REF, 'reference_sig': dict(SIG, **{'kestrel.reference': 'false'})}, 'does not carry'),
    'a signature for another run': (BASE, {'scan': SCAN, 'reference': REF, 'reference_sig': dict(SIG, **{'kestrel.run-id': 'exp-7'})}, 'does not carry'),
    'two origins at once': (BASE, {'scan': SCAN, 'provenance': PROV, 'aibom': BOM}, 'more than one origin'),
    'an AI-BOM without a weights digest': (BASE, {'scan': SCAN, 'aibom': {'metadata': {'component': {'type': 'machine-learning-model'}}}}, 'weights digest'),
    'a definition declaring other digests': (BASE, {'scan': SCAN, 'aibom': BOM}, 'does not declare'),
    'a file with no digest': (BASE, {'scan': SCAN, 'provenance': dict(PROV, admitted={'model.safetensors': 'none'})}, 'carries no SHA-256'),
}

failed = []
DECL = {'external': PROV['admitted'], 'reference': REF['files'], 'trained': {'model.safetensors': 'd' * 64}}
for label, (ev, origin) in GOOD.items():
    got, digests, problems = bg.decide(BASE, copy.deepcopy(ev), DECL[origin])
    ok = got == origin and not problems and digests
    print(f"{'admitted' if ok else 'FAILED'}: {label} {problems if problems else ''}")
    failed += [] if ok else [label]
for label, (base, ev, expect) in BAD.items():
    _o, _d, problems = bg.decide(base, copy.deepcopy(ev), PROV['admitted'])
    ok = any(expect in p for p in problems)
    print(f"{'refused' if ok else 'ADMITTED'}: {label}{'' if ok else ' ' + str(problems)}")
    failed += [] if ok else [label]
if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(GOOD) + len(BAD)} cases behaved as expected')
