"""Validate an external checkpoint's origin and digest, and re-check it at load. AI-1.5.1 and
AI-1.5.2, under infra/pipeline/model-integrity.yaml.

  verify CATALOG_ID URL FILE
      Before ModelScan sees it, confirm FILE came from the one distribution path the
      register approves for CATALOG_ID, and that its SHA-256 matches the publisher's
      evidence and the full digest the register holds. On the first intake the register has
      no full digest yet, so the prefix decides and the script prints the digest to record.
      Exits 1 and lists every reason on a refusal.
  predicate CATALOG_ID URL FILE ADMITTED_DIR OUT
      Write the provenance predicate the intake attests to the admitted model: the source,
      the publisher's file digest, and the SHA-256 of every admitted file, since conversion
      to safetensors changes the bytes.
  at-load DIR DIGESTS
      Re-hash every file in DIR against DIGESTS, a JSON map of file name to SHA-256, and
      refuse a missing, extra, or changed file. The training entry point runs this before
      the job's code loads a base model, so a file substituted in a shared store after
      intake is caught where it would be used.
"""
import datetime, hashlib, json, os, sys
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTER = os.path.join(os.path.dirname(HERE), 'model-integrity.yaml')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def entry(catalog_id, register=None):
    import yaml  # the entry point imports this module, and needs only load_problems
    reg = register or yaml.safe_load(open(REGISTER, encoding='utf-8'))
    return next((m for m in reg.get('external_models') or [] if m.get('catalog_id') == catalog_id), None)


def source_problems(model, url, digest):
    """Every reason a downloaded file fails its register entry. An empty list admits it."""
    if not model:
        return ['the checkpoint has no entry in external_models, so no distribution path is approved for it']
    d, ev = model['distribution'], model['publisher_evidence']
    u = urlparse(url)
    out = []
    if u.scheme != 'https':
        out.append(f'{url} is not fetched over HTTPS')
    if u.hostname != d['host'] or not u.path.startswith(d['path_prefix']):
        out.append(f"{url} is not on the approved path https://{d['host']}{d['path_prefix']}")
    if url != d['url']:
        out.append(f"{url} is not the URL the register records for this checkpoint, {d['url']}")
    if ev['kind'] == 'sha256-prefix-in-filename':
        stem = os.path.basename(u.path).rsplit('.', 1)[0]
        named = stem.rsplit('-', 1)[-1] if '-' in stem else ''
        if named != ev['value']:
            out.append(f"the filename carries prefix {named or 'none'}, not the publisher's {ev['value']}")
        if not digest.startswith(ev['value']):
            out.append(f"the file's SHA-256 {digest} does not start with the publisher's prefix {ev['value']}")
    elif ev['kind'] == 'sha256':
        if digest != ev['value']:
            out.append(f"the file's SHA-256 {digest} differs from the publisher's {ev['value']}")
    else:
        out.append(f"publisher evidence of kind {ev['kind']} has no verifier here")
    full = model.get('full_sha256')
    if full and digest != full:
        out.append(f'the file differs from the full digest recorded at first intake, {full}')
    return out


def predicate(model, url, digest, admitted_dir, now=None):
    files = {}
    for root, _dirs, names in os.walk(admitted_dir):
        for n in names:
            p = os.path.join(root, n)
            files[os.path.relpath(p, admitted_dir).replace(os.sep, '/')] = sha256(p)
    return {'catalog_id': model['catalog_id'], 'publisher': model['publisher'], 'source_url': url,
            'publisher_evidence': model['publisher_evidence'], 'source_sha256': digest, 'admitted': dict(sorted(files.items())),
            'verified_at': (now or datetime.datetime.now(datetime.timezone.utc)).strftime('%Y-%m-%dT%H:%M:%SZ')}


def load_problems(directory, digests):
    if not digests:
        return ['no expected digests were given, so nothing can be loaded']
    present = {}
    for root, _dirs, names in os.walk(directory):
        for n in names:
            p = os.path.join(root, n)
            present[os.path.relpath(p, directory).replace(os.sep, '/')] = p
    out = [f'{f} is missing' for f in sorted(set(digests) - set(present))]
    out += [f'{f} is not part of the verified model' for f in sorted(set(present) - set(digests))]
    for f in sorted(set(digests) & set(present)):
        if sha256(present[f]) != str(digests[f]).lower():
            out.append(f'{f} differs from its verified digest')
    return out


def main(argv):
    cmd = argv[0] if argv else ''
    if cmd == 'verify' and len(argv) == 4:
        model, digest = entry(argv[1]), sha256(argv[3])
        problems = source_problems(model, argv[2], digest)
        if not problems and model and not model.get('full_sha256'):
            print(f"First intake: record full_sha256: {digest} for {argv[1]} in model-integrity.yaml")
    elif cmd == 'predicate' and len(argv) == 6:
        model, digest = entry(argv[1]), sha256(argv[3])
        problems = source_problems(model, argv[2], digest)
        if not problems:
            json.dump(predicate(model, argv[2], digest, argv[4]), open(argv[5], 'w', encoding='utf-8'), indent=1)
    elif cmd == 'at-load' and len(argv) == 3:
        problems = load_problems(argv[1], json.load(open(argv[2], encoding='utf-8')))
    else:
        print(__doc__, file=sys.stderr)
        return 2
    if problems:
        print('Refused, so the model is not admitted or loaded:', *problems, sep='\n  ', file=sys.stderr)
        return 1
    print('Verified')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
