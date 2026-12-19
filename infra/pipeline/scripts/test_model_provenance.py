"""Prove model_provenance.py admits a checkpoint only from its approved path and digest, and
refuses a changed file at load. AI-1.5.1 and AI-1.5.2.

The files are written under a temporary directory outside the repository, removed at the end.
Run from the repository root: python infra/pipeline/scripts/test_model_provenance.py
"""
import copy, hashlib, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model_provenance as mp  # noqa: E402

URL = 'https://download.pytorch.org/models/fasterrcnn_resnet50_fpn_v2_coco-dd69338a.pth'
REAL = mp.entry('torchvision-detection-checkpoint')
failed = []


def expect(label, ok):
    print(f"{'passed' if ok else 'FAILED'}: {label}")
    if not ok:
        failed.append(label)


def with_prefix(prefix):
    """Bytes whose SHA-256 starts with prefix, found by counting, standing in for the publisher's file."""
    i = 0
    while True:
        b = f'notional checkpoint {i}'.encode()
        if hashlib.sha256(b).hexdigest().startswith(prefix):
            return b
        i += 1


tmp = tempfile.mkdtemp()
try:
    # A fixture entry with a short prefix, since finding bytes for the real eight digits takes too long.
    fx = copy.deepcopy(REAL)
    fx['publisher_evidence']['value'] = 'dd6'
    fx['distribution']['url'] = URL.replace('dd69338a', 'dd6')
    good_url = fx['distribution']['url']
    good = with_prefix('dd6')
    digest = hashlib.sha256(good).hexdigest()
    bad = b'a substituted checkpoint'

    expect('the real entry names its approved host and the prefix in its URL', mp.source_problems(REAL, URL, 'dd69338a' + '0' * 56) == [])
    expect('a file with the publisher prefix from the approved URL is admitted', mp.source_problems(fx, good_url, digest) == [])
    expect('an unregistered checkpoint is refused', mp.source_problems(None, good_url, digest) != [])
    expect('the same file from a mirror is refused', any('approved path' in p for p in mp.source_problems(fx, good_url.replace('download.pytorch.org', 'mirror.example.org'), digest)))
    expect('a same-named re-upload on another path is refused', any('approved path' in p for p in mp.source_problems(fx, good_url.replace('/models/', '/uploads/'), digest)))
    expect('plain HTTP is refused', any('HTTPS' in p for p in mp.source_problems(fx, good_url.replace('https', 'http'), digest)))
    expect('a file whose digest lacks the prefix is refused', any('does not start' in p for p in mp.source_problems(fx, good_url, hashlib.sha256(bad).hexdigest())))
    fx2 = copy.deepcopy(fx)
    fx2['full_sha256'] = '0' * 64
    expect('once recorded, the full digest decides over the prefix', any('full digest' in p for p in mp.source_problems(fx2, good_url, digest)))
    fx3 = copy.deepcopy(fx)
    fx3['publisher_evidence']['kind'] = 'a promise'
    expect('evidence with no verifier is refused', any('no verifier' in p for p in mp.source_problems(fx3, good_url, digest)))

    admitted = os.path.join(tmp, 'admitted')
    os.makedirs(admitted)
    open(os.path.join(admitted, 'model.safetensors'), 'wb').write(b'converted tensors')
    open(os.path.join(admitted, 'config.json'), 'wb').write(b'{}')
    pred = mp.predicate(fx, good_url, digest, admitted)
    expect('the predicate keeps the publisher digest and each admitted file', pred['source_sha256'] == digest and set(pred['admitted']) == {'model.safetensors', 'config.json'})
    expect('an unchanged model passes at load', mp.load_problems(admitted, pred['admitted']) == [])
    open(os.path.join(admitted, 'model.safetensors'), 'wb').write(b'swapped in the shared store')
    expect('a changed file is refused at load', any('differs' in p for p in mp.load_problems(admitted, pred['admitted'])))
    open(os.path.join(admitted, 'extra.py'), 'wb').write(b'import os')
    expect('an added file is refused at load', any('not part' in p for p in mp.load_problems(admitted, pred['admitted'])))
    os.remove(os.path.join(admitted, 'config.json'))
    expect('a removed file is refused at load', any('missing' in p for p in mp.load_problems(admitted, pred['admitted'])))
    expect('no expected digests refuses the load', mp.load_problems(admitted, {}) != [])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print('All cases behaved as expected')
