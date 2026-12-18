"""Prove the model intake admits well-formed safetensors models and refuses everything else.

Each case writes a model into a temporary directory, built at run time, and expects it
admitted or refused for its own reason. Formats are judged by bytes, so several cases
give a pickle, an HDF5 file, or a PyTorch archive a safetensors name.
Run from the repository root: python infra/pipeline/scripts/test_model_intake.py
"""
import io, json, os, pickle, shutil, struct, sys, tarfile, tempfile, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_intake as mi  # noqa: E402


def st(tensors=None, meta=None, buffer=None, raw_header=None, pad=0):
    """A safetensors file: two F32 tensors of two values each, unless told otherwise."""
    tensors = tensors if tensors is not None else {'a': {'dtype': 'F32', 'shape': [2], 'data_offsets': [0, 8]},
                                                   'b': {'dtype': 'F32', 'shape': [2], 'data_offsets': [8, 16]}}
    header = dict(tensors)
    if meta is not None:
        header['__metadata__'] = meta
    h = raw_header if raw_header is not None else json.dumps(header).encode() + b' ' * pad
    buf = buffer if buffer is not None else bytes(max([t['data_offsets'][1] for t in tensors.values()] or [0]))
    return struct.pack('<Q', len(h)) + h + buf


def write(d, name, data):
    path = os.path.join(d, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data)


def zipped(members):
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w') as z:
        for n, data in members.items():
            z.writestr(n, data)
    return b.getvalue()


def tarred(d, name, members, link=None):
    with tarfile.open(os.path.join(d, name), 'w') as t:
        for n, data in members.items():
            info = tarfile.TarInfo(n)
            info.size = len(data)
            t.addfile(info, io.BytesIO(data))
        if link:
            info = tarfile.TarInfo(link)
            info.type = tarfile.SYMTYPE
            info.linkname = '/etc/passwd'
            t.addfile(info)


PICKLE = pickle.dumps({'weights': [1.0, 2.0]}, protocol=4)
CASES = {
    # label: (files, expected reason or None to admit)
    'one well-formed file': ({'model.safetensors': st()}, None),
    'padded header and string metadata': ({'model.safetensors': st(meta={'format': 'pt'}, pad=6)}, None),
    'a sharded model and its index': ({'model-1.safetensors': st(), 'model-2.safetensors': st(),
                                       'model.safetensors.index.json': json.dumps({'weight_map': {'a': 'model-1.safetensors', 'b': 'model-2.safetensors'}}).encode(),
                                       'config.json': b'{"layers": 2}'}, None),
    'a shard the index does not name': ({'model-1.safetensors': st(), 'model-2.safetensors': st(),
                                         'model.safetensors.index.json': json.dumps({'weight_map': {'a': 'model-1.safetensors'}}).encode()}, 'names shards'),
    'a pickle named safetensors': ({'model.safetensors': PICKLE}, 'pickle is not an approved format'),
    'a pickle named config.json': ({'model.safetensors': st(), 'config.json': PICKLE}, 'pickle is not an approved format'),
    'an HDF5 checkpoint': ({'model.safetensors': b'\x89HDF\r\n\x1a\n' + bytes(64)}, 'hdf5 is not an approved format'),
    'a PyTorch archive': ({'model.bin': zipped({'archive/data.pkl': PICKLE})}, 'pytorch-zip is not an approved format'),
    'a NumPy array file': ({'model.safetensors': st(), 'extra.npy': b'\x93NUMPY' + bytes(32)}, 'numpy is not an approved format'),
    'a header longer than the file': ({'model.safetensors': struct.pack('<Q', 10_000) + b'{}'}, 'exceeds'),
    'a hole in the buffer': ({'model.safetensors': st({'a': {'dtype': 'F32', 'shape': [2], 'data_offsets': [8, 16]}})}, 'hole or an overlap'),
    'overlapping tensors': ({'model.safetensors': st({'a': {'dtype': 'F32', 'shape': [2], 'data_offsets': [0, 8]},
                                                      'b': {'dtype': 'F32', 'shape': [1], 'data_offsets': [4, 8]}}, buffer=bytes(8))}, 'hole or an overlap'),
    'trailing bytes no tensor indexes': ({'model.safetensors': st(buffer=bytes(24))}, 'indexes 16 bytes'),
    'offsets that do not match the shape': ({'model.safetensors': st({'a': {'dtype': 'F16', 'shape': [2], 'data_offsets': [0, 8]}})}, 'do not match'),
    'a duplicate key': ({'model.safetensors': st(raw_header=b'{"a": {"dtype": "F32", "shape": [2], "data_offsets": [0, 8]}, "a": {"dtype": "F32", "shape": [2], "data_offsets": [0, 8]}}', buffer=bytes(8))}, 'duplicate keys'),
    'metadata that is not strings': ({'model.safetensors': st(meta={'epochs': 3})}, 'strings to strings'),
    'an unknown dtype': ({'model.safetensors': st({'a': {'dtype': 'OBJ', 'shape': [2], 'data_offsets': [0, 8]}})}, 'known dtype'),
    'no weights at all': ({'config.json': b'{"layers": 2}'}, 'no safetensors weights'),
}

failed = []
for label, (files, expect) in CASES.items():
    d = tempfile.mkdtemp()
    for name, data in files.items():
        write(d, name, data)
    problems, report = mi.admit(d)
    ok = not problems if expect is None else any(expect in p for p in problems)
    print(f"{('admitted' if not problems else 'REFUSED') if expect is None else ('refused' if ok else 'ACCEPTED')}: {label} {'' if ok else problems}")
    failed += [] if ok else [label]
    shutil.rmtree(d)

ARCHIVES = {
    'a tar archive of a well-formed model': ({'model.safetensors': st()}, None, None),
    'a tar archive holding a link': ({'model.safetensors': st()}, 'weights/link', 'a link or a path outside'),
    'a tar archive escaping its directory': ({'../model.safetensors': st()}, None, 'a link or a path outside'),
    'a tar archive hiding a pickle': ({'model.safetensors': st(), 'inner/model.bin': PICKLE}, None, 'pickle is not an approved format'),
}
for label, (members, link, expect) in ARCHIVES.items():
    d = tempfile.mkdtemp()
    tarred(d, 'model.tar', members, link)
    problems, _ = mi.admit(os.path.join(d, 'model.tar'))
    ok = not problems if expect is None else any(expect in p for p in problems)
    print(f"{('admitted' if not problems else 'REFUSED') if expect is None else ('refused' if ok else 'ACCEPTED')}: {label} {'' if ok else problems}")
    failed += [] if ok else [label]
    shutil.rmtree(d)

# The report the intake attests names every file by digest and records the refusal.
d = tempfile.mkdtemp()
write(d, 'm/model.safetensors', PICKLE)
code = mi.main(['admit', os.path.join(d, 'm'), os.path.join(d, 'scan.json')])
rep = json.load(open(os.path.join(d, 'scan.json'), encoding='utf-8'))
ok = code == 1 and rep['result'] == 'refused' and rep['files'][0]['format'] == 'pickle' and len(rep['files'][0]['sha256']) == 64
print(f"{'recorded' if ok else 'MISSING'}: the refusal in the attested report")
failed += [] if ok else ['the report']
shutil.rmtree(d)

if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(CASES) + len(ARCHIVES) + 1} cases behaved as expected')
