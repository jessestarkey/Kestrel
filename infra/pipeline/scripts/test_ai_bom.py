"""Prove ai_bom.py writes a complete AI-BOM from a run, refuses an incomplete one, and finds affected models.

The test builds a notional run record, lock file, and weights file, and checks the
AI-BOM names every snapshot, the base model, each pinned package, the hyperparameters,
and the weights' own digest. Each broken run record must be refused. Two AI-BOMs then
answer which models a snapshot, a base model, or a package version reached.
Run from the repository root: python infra/pipeline/scripts/test_ai_bom.py
"""
import copy, json, os, shutil, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_bom  # noqa: E402

LOCK = 'torch==2.5.1 \\\n    --hash=sha256:' + '1' * 64 + '\nnumpy==2.1.3\n# a comment\nsafetensors==0.4.5\n'
SNAP = '4' * 64
BASE = '5' * 64


def run_record(weights_digest):
    return {
        'run_id': 'cloud-detection-train-0142', 'definition_sha384': '6' * 96, 'environment_sha256': '7' * 64,
        'image': 'artifactory.kestrel.mil/ml/detection-train@sha256:' + '8' * 64, 'ended': '2028-09-02T14:05:00Z',
        'model': {'name': 'cloud-detection', 'version': '0.3.0', 'sha256': weights_digest},
        'snapshots': [{'id': 'lakefs://ml-training/eoir-2028q3@' + SNAP[:12], 'content_hash': SNAP, 'zone': 'ML training zone', 'vendor_terms': ['Payload Vendor A, government purpose rights']}],
        'base_model': {'name': 'torchvision-detection-checkpoint', 'sha256': BASE, 'registry_path': 'ml-models/torchvision/fasterrcnn'},
        'hyperparameters': {'lr': 0.001, 'epochs': 40, 'optimizer': 'adamw'},
        'approach': 'supervised', 'task': 'object detection',
    }


failed = []
d = tempfile.mkdtemp()
weights = os.path.join(d, 'model.safetensors')
open(weights, 'wb').write(b'notional weights')
digest = ai_bom.sha256(weights)
bom = ai_bom.generate(run_record(digest), LOCK, weights)
m = bom['metadata']['component']
props = {p['name']: p['value'] for p in m['properties']}
checks = {
    'CycloneDX 1.6': bom['specVersion'] == '1.6' and bom['bomFormat'] == 'CycloneDX',
    'the model typed machine-learning-model with its own digest': m['type'] == 'machine-learning-model' and m['hashes'][0]['content'] == digest,
    'the snapshot as data with its content hash and vendor terms': any(c['type'] == 'data' and c['hashes'][0]['content'] == SNAP and any(p['name'] == 'kestrel:payload-vendor-terms' for p in c['properties']) for c in bom['components']),
    'the base model with its digest': any(c['type'] == 'machine-learning-model' and c['hashes'][0]['content'] == BASE for c in bom['components']),
    'each pinned package by purl': {c.get('purl') for c in bom['components'] if c['type'] == 'library'} == {'pkg:pypi/torch@2.5.1', 'pkg:pypi/numpy@2.1.3', 'pkg:pypi/safetensors@0.4.5'},
    'the hyperparameters': props.get('kestrel:hyperparameter:lr') == '0.001' and props.get('kestrel:hyperparameter:optimizer') == 'adamw',
    'the run, definition, and environment': props.get('kestrel:run-id') and props.get('kestrel:definition-sha384') and props.get('kestrel:environment-sha256'),
    'the datasets in the model card': m['modelCard']['modelParameters']['datasets'][0]['ref'].startswith('snapshot:'),
    'a serial number fixed by the digest': bom['serialNumber'] == ai_bom.generate(run_record(digest), LOCK, weights)['serialNumber'],
}
scratch = run_record(digest)
scratch['base_model'] = {'name': 'none, trained from scratch', 'sha256': None}
sbom = ai_bom.generate(scratch, LOCK, weights)
checks['a model trained from scratch, with no base component'] = (
    not any(c['type'] == 'machine-learning-model' for c in sbom['components'])
    and any(p['name'] == 'kestrel:base-model' for p in sbom['metadata']['component']['properties']))
for label, ok in checks.items():
    print(f"{'written' if ok else 'MISSING'}: {label}")
    failed += [] if ok else [label]


def broken(change):
    r = run_record(digest)
    change(r)
    return r


BROKEN = {
    'weights other than the run named': (broken(lambda r: r['model'].update(sha256='0' * 64)), LOCK),
    'no snapshot': (broken(lambda r: r.update(snapshots=[])), LOCK),
    'a snapshot without its content hash': (broken(lambda r: r['snapshots'][0].update(content_hash='')), LOCK),
    'a snapshot without vendor terms': (broken(lambda r: r['snapshots'][0].update(vendor_terms=[])), LOCK),
    'a base model without a digest': (broken(lambda r: r['base_model'].update(sha256='latest')), LOCK),
    'a named base model with no digest': (broken(lambda r: r['base_model'].update(sha256=None)), LOCK),
    'no hyperparameters': (broken(lambda r: r.update(hyperparameters={})), LOCK),
    'no definition digest': (broken(lambda r: r.pop('definition_sha384')), LOCK),
    'a lock file with a range': (run_record(digest), 'torch>=2.0\n'),
    'an empty lock file': (run_record(digest), '# nothing\n'),
}
for label, (rec, lock) in BROKEN.items():
    try:
        ai_bom.generate(rec, lock, weights)
        ok = False
    except ValueError:
        ok = True
    print(f"{'refused' if ok else 'WRITTEN'}: {label}")
    failed += [] if ok else [label]

# Two models in the registry, one on the snapshot and one not.
boms = os.path.join(d, 'boms')
os.makedirs(boms)
json.dump(bom, open(os.path.join(boms, 'a.cdx.json'), 'w'))
other = copy.deepcopy(bom)
other['metadata']['component']['name'] = 'onboard-detection'
other['components'] = [c for c in other['components'] if c['type'] != 'data' and c.get('name') != 'numpy']
json.dump(other, open(os.path.join(boms, 'b.cdx.json'), 'w'))
for ref, want in ((SNAP, 1), ('torchvision-detection-checkpoint', 2), ('numpy@2.1.3', 1), ('torch', 2), ('numpy@1.26.4', 0)):
    n = len(ai_bom.affected(boms, ref))
    ok = n == want
    print(f"{'found' if ok else 'WRONG'}: {want} models for {ref[:24]}")
    failed += [] if ok else [f'affected {ref}']
shutil.rmtree(d)

if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(checks) + len(BROKEN) + 5} cases behaved as expected')
