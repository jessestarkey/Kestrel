"""Read a model artifact by its bytes and admit it only as safetensors. AI-4.7.1 and AI-4.7.2.

  classify PATH
      Print each file's format as its bytes show it, whatever its name says.
  admit PATH [REPORT]
      Admit a model, one file or a directory, only if every weights file is a well-formed
      safetensors file and every other file is plain metadata. A sharded model's index
      must name exactly the shards present. Archives are read member by member, and a
      member that is a link or escapes the archive refuses the whole model. Exits 1 and
      lists every reason on a refusal. REPORT receives the scan predicate that the intake
      job attests to the model by digest.
  convert SRC DST
      Write a pickle-backed PyTorch checkpoint as safetensors after ModelScan passes it,
      loading it with torch.load(weights_only=True) so the unpickler builds tensors only.

A safetensors file is an 8-byte little-endian header length N, N bytes of JSON beginning
with "{" and padded only with trailing spaces, and a byte buffer the header's
data_offsets index entirely, with no holes or overlaps (the safetensors format
specification). Duplicate keys are refused, and the header may not exceed 100 MB.
"""
import hashlib, io, json, math, os, struct, sys, tarfile, zipfile

MAX_HEADER = 100 * 1000 * 1000
DTYPE_BYTES = {'BOOL': 1, 'U8': 1, 'I8': 1, 'F8_E5M2': 1, 'F8_E4M3': 1, 'I16': 2, 'U16': 2, 'F16': 2, 'BF16': 2,
               'I32': 4, 'U32': 4, 'F32': 4, 'I64': 8, 'U64': 8, 'F64': 8}
METADATA_SUFFIXES = ('.json', '.txt', '.md')
INDEX_SUFFIX = '.safetensors.index.json'
ARCHIVE_SUFFIXES = ('.tar', '.tar.gz', '.tgz', '.zip')


def sniff(data):
    if data[:8] == b'\x89HDF\r\n\x1a\n':
        return 'hdf5'
    if data[:4] == b'PK\x03\x04':
        try:
            names = zipfile.ZipFile(io.BytesIO(data)).namelist()
        except zipfile.BadZipFile:
            return 'unknown'
        return 'pytorch-zip' if any(n.endswith('data.pkl') for n in names) else 'zip'
    if data[:6] == b'\x93NUMPY':
        return 'numpy'
    if len(data) > 1 and data[0] == 0x80 and 2 <= data[1] <= 5:
        return 'pickle'
    if len(data) >= 9 and data[8:9] == b'{':
        return 'safetensors' if not safetensors_problems(data) else 'malformed-safetensors'
    return 'unknown'


def _no_duplicates(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError('duplicate keys')
    return dict(pairs)


def safetensors_problems(data):
    if len(data) < 8:
        return ['shorter than its header length']
    n = struct.unpack('<Q', data[:8])[0]
    if n > MAX_HEADER or 8 + n > len(data):
        return [f'header length {n} exceeds the limit or the file']
    raw = data[8:8 + n]
    if raw[:1] != b'{' or raw.rstrip(b' ')[-1:] != b'}':
        return ['header does not begin with { or has padding other than trailing spaces']
    try:
        header = json.loads(raw.decode('utf-8'), object_pairs_hook=_no_duplicates)
    except (UnicodeDecodeError, ValueError) as e:
        return [f'header is not valid JSON: {e}']
    if not isinstance(header, dict):
        return ['header is not an object']
    problems, spans = [], []
    meta = header.pop('__metadata__', {})
    if not isinstance(meta, dict) or not all(isinstance(v, str) for v in meta.values()):
        problems.append('__metadata__ must map strings to strings')
    for name, t in header.items():
        if not isinstance(t, dict) or t.get('dtype') not in DTYPE_BYTES or not isinstance(t.get('shape'), list) \
                or not all(isinstance(x, int) and x >= 0 for x in t['shape']) \
                or not (isinstance(t.get('data_offsets'), list) and len(t['data_offsets']) == 2 and all(isinstance(x, int) for x in t['data_offsets'])):
            problems.append(f'{name}: needs a known dtype, a shape, and two data offsets')
            continue
        begin, end = t['data_offsets']
        if end - begin != math.prod(t['shape']) * DTYPE_BYTES[t['dtype']] or begin < 0:
            problems.append(f'{name}: its offsets do not match its shape and dtype')
        spans.append((begin, end, name))
    buffer = len(data) - 8 - n
    at = 0
    for begin, end, name in sorted(spans):
        if begin != at:
            problems.append(f'{name}: the buffer has a hole or an overlap before it')
        at = max(at, end)
    if at != buffer:
        problems.append(f'the header indexes {at} bytes of a {buffer}-byte buffer')
    return problems


def files_of(path):
    """Yield (name, bytes) for every file in a model, reading inside archives."""
    if os.path.isfile(path) and path.endswith(ARCHIVE_SUFFIXES):
        yield from archive_members(path)
        return
    if os.path.isfile(path):
        yield os.path.basename(path), open(path, 'rb').read()
        return
    for dirpath, _, files in os.walk(path):
        for f in sorted(files):
            full = os.path.join(dirpath, f)
            rel = os.path.relpath(full, path).replace(os.sep, '/')
            if os.path.islink(full):
                yield rel, None
            elif f.endswith(ARCHIVE_SUFFIXES):
                for name, data in archive_members(full):
                    yield f'{rel}!{name}', data
            else:
                yield rel, open(full, 'rb').read()


def archive_members(path):
    if path.endswith('.zip'):
        with zipfile.ZipFile(path) as z:
            for i in z.infolist():
                if i.is_dir():
                    continue
                unsafe = i.filename.startswith('/') or '..' in i.filename.split('/') or (i.external_attr >> 16) & 0o170000 == 0o120000
                yield i.filename, None if unsafe else z.read(i)
        return
    with tarfile.open(path) as t:
        for m in t.getmembers():
            if m.isdir():
                continue
            unsafe = not m.isfile() or m.name.startswith('/') or '..' in m.name.split('/')
            yield m.name, None if unsafe else t.extractfile(m).read()


def admit(path):
    problems, report, present, index = [], [], set(), None
    for name, data in files_of(path):
        if data is None:
            problems.append(f'{name}: a link or a path outside the model, which the intake does not follow')
            continue
        digest = hashlib.sha256(data).hexdigest()
        base = name.rsplit('/', 1)[-1].rsplit('!', 1)[-1]
        if base.endswith(INDEX_SUFFIX):
            try:
                index = (name, json.loads(data))
            except ValueError:
                problems.append(f'{name}: the shard index is not JSON')
            report.append({'file': name, 'sha256': digest, 'format': 'shard-index'})
            continue
        kind = sniff(data)
        if kind in ('unknown', 'malformed-safetensors') and base.endswith(METADATA_SUFFIXES):
            try:
                json.loads(data) if base.endswith('.json') else data.decode('utf-8')
                kind = 'metadata'
            except ValueError:
                pass
        if kind == 'safetensors':
            present.add(base)
        elif kind == 'metadata':
            pass
        elif kind == 'malformed-safetensors':
            problems.append(f'{name}: not a well-formed safetensors file: ' + '; '.join(safetensors_problems(data)))
        else:
            problems.append(f'{name}: {kind} is not an approved format, whatever its name says')
        report.append({'file': name, 'sha256': digest, 'format': kind})
    if index:
        named = set((index[1].get('weight_map') or {}).values())
        if named != present:
            problems.append(f'{index[0]}: names shards {sorted(named)}, but the model holds {sorted(present)}')
    if not present:
        problems.append('the model holds no safetensors weights')
    return problems, report


def convert(src, dst):
    import torch  # noqa: PLC0415, only in the intake image
    from safetensors.torch import save_file  # noqa: PLC0415
    state = torch.load(src, weights_only=True, map_location='cpu')
    state = state.get('state_dict', state) if isinstance(state, dict) else state
    save_file({k: v.contiguous() for k, v in state.items()}, dst)


def main(argv):
    if not argv or argv[0] not in ('classify', 'admit', 'convert') or len(argv) < 2:
        sys.exit(__doc__)
    if argv[0] == 'classify':
        for name, data in files_of(argv[1]):
            print(f"{'link' if data is None else sniff(data)}\t{name}")
        return 0
    if argv[0] == 'convert':
        convert(argv[1], argv[2])
        return 0
    problems, report = admit(argv[1])
    if len(argv) > 2:
        json.dump({'scanner': 'model_intake.py', 'result': 'refused' if problems else 'admitted', 'files': report, 'problems': problems},
                  open(argv[2], 'w', encoding='utf-8'), indent=1)
    for p in problems:
        print(p)
    print(f"{'Refused' if problems else 'Admitted'}: {argv[1]}, {len(report)} files")
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
