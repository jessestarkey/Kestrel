"""Build and verify offline model packages for disconnected destinations. AI-8.13.1 and
AI-8.13.2, under infra/pipeline/model-integrity.yaml.

  build SRC_DIR NAME VERSION OUT_DIR
      SRC_DIR holds one directory per member the register requires (weights, config,
      preprocessing, version, ai-bom, model-card, certification). Copy them into OUT_DIR and
      write manifest.json naming every file with its SHA-384 digest and size. The package
      job then signs manifest.json with the dev/test key, and the HSM signing host adds the
      fleet counter-signature to an edge package after Certification to Field.
  verify PKG_DIR DESTINATION PINNED_DIR TODAY
      Before the serving stack loads any member, refuse unless (1) every signature the
      destination requires is present and verifies against the key pinned at import,
      (2) that pin has not passed its rotate-by date, (3) the manifest names every
      required member, and (4) every file matches its digest, with nothing missing, extra,
      linked, or outside the package. PINNED_DIR holds <key>.pub and <key>.pin.json
      ({"rotate_by": "YYYY-MM-DD"}) from the approved key import. A missing pin refuses.

Signatures are checked by Cosign at the destination (cosign verify-blob --key). The tests
pass their own verifier, as the provenance ledger's do, so the digest rules are exercised
without Cosign. A package can only show it is unchanged since signing, not that it was
right when signed, which is why the pins are a reviewed decision.
"""
import datetime, hashlib, json, os, shutil, subprocess, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = yaml.safe_load(open(os.path.join(os.path.dirname(HERE), 'model-integrity.yaml'), encoding='utf-8'))['offline_packages']
SIG_KEYS = {s['file']: s['key'] for s in REG['signatures']}
DEST = {d['id']: d for d in REG['destinations']}
CONTROL = ('manifest.json',) + tuple(SIG_KEYS)


def sha384(path):
    h = hashlib.sha384()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def walk(top):
    """Every file under top, as a relative POSIX path, with links reported separately."""
    files, links = {}, []
    for root, dirs, names in os.walk(top):
        for n in dirs + names:
            p = os.path.join(root, n)
            rel = os.path.relpath(p, top).replace(os.sep, '/')
            if os.path.islink(p):
                links.append(rel)
            elif os.path.isfile(p):
                files[rel] = p
    return files, links


def build(src, name, version, out):
    missing = [m for m in REG['required_members'] if not os.path.isdir(os.path.join(src, m)) or not os.listdir(os.path.join(src, m))]
    if missing:
        raise ValueError(f'the package lacks {", ".join(missing)}')
    extra = sorted(set(os.listdir(src)) - set(REG['required_members']))
    if extra:
        raise ValueError(f'the package holds members the register does not name: {", ".join(extra)}')
    for m in REG['required_members']:
        shutil.copytree(os.path.join(src, m), os.path.join(out, m))
    files, links = walk(out)
    if links:
        raise ValueError(f'the package holds links: {", ".join(links)}')
    manifest = {'name': name, 'version': version, 'digest': REG['digest'], 'members': REG['required_members'],
                'files': {f: {'sha384': sha384(p), 'size': os.path.getsize(p)} for f, p in sorted(files.items())}}
    json.dump(manifest, open(os.path.join(out, 'manifest.json'), 'w', encoding='utf-8'), indent=1, sort_keys=True)
    return manifest


def cosign_verifier(pub, sig, blob):
    r = subprocess.run(['cosign', 'verify-blob', '--key', pub, '--insecure-ignore-tlog', '--signature', sig, blob], capture_output=True)
    return r.returncode == 0


def verify(pkg, destination, pinned, today, verifier=cosign_verifier):
    dest = DEST.get(destination)
    if not dest:
        return [f'{destination} is not a registered destination']
    out = []
    manifest_path = os.path.join(pkg, 'manifest.json')
    if not os.path.isfile(manifest_path):
        return ['the package has no manifest']
    for sig in dest['requires']:
        key = SIG_KEYS[sig]
        pub, pin = os.path.join(pinned, f'{key}.pub'), os.path.join(pinned, f'{key}.pin.json')
        if not (os.path.isfile(pub) and os.path.isfile(pin)):
            out.append(f'no {key} key is pinned at this destination, so nothing it signed can load')
            continue
        rotate_by = datetime.date.fromisoformat(json.load(open(pin, encoding='utf-8'))['rotate_by'])
        if today > rotate_by:
            out.append(f'the pinned {key} key passed its rotate-by date {rotate_by}, so it is re-pinned before anything loads')
            continue
        if not os.path.isfile(os.path.join(pkg, sig)):
            out.append(f'{sig} is missing')
        elif not verifier(pub, os.path.join(pkg, sig), manifest_path):
            out.append(f'{sig} does not verify against the pinned {key} key')
    if out:
        return out
    manifest = json.load(open(manifest_path, encoding='utf-8'))
    named = manifest.get('files') or {}
    out += [f'the manifest names no {m} member' for m in REG['required_members']
            if not any(f.startswith(m + '/') for f in named)]
    files, links = walk(pkg)
    out += [f'{l} is a link' for l in links]
    members = {f: p for f, p in files.items() if f not in CONTROL}
    for f in sorted(named):
        if f.startswith('/') or '..' in f.split('/'):
            out.append(f'{f} points outside the package')
        elif f not in members:
            out.append(f'{f} is missing')
        elif sha384(members[f]) != named[f].get('sha384'):
            out.append(f'{f} differs from its signed digest')
    out += [f'{f} is not in the signed manifest' for f in sorted(set(members) - set(named))]
    return out


def main(argv):
    if argv[:1] == ['build'] and len(argv) == 5:
        try:
            m = build(*argv[1:])
        except ValueError as e:
            print(f'No package built: {e}', file=sys.stderr)
            return 1
        print(f"Built {m['name']} {m['version']} with {len(m['files'])} files")
        return 0
    if argv[:1] == ['verify'] and len(argv) == 5:
        problems = verify(argv[1], argv[2], argv[3], datetime.date.fromisoformat(argv[4]))
        if problems:
            print('Refused, so no member loads:', *problems, sep='\n  ', file=sys.stderr)
            return 1
        print('Verified')
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
