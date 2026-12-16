"""Record a release bundle's member digests, and check them again at deployment. AP-4.2.1 and AP-4.2.2.

assemble walks the bundle directory the release pipeline built, records the SHA-256 digest
and size of every file in it, and lists the release's images, each in Artifactory by
digest. It writes release-manifest.json, which the release key then signs, so nothing
after assembly can rewrite the manifest without breaking the signature.

verify runs at each deployment boundary, after the signature check. It refuses the bundle
when any of these holds:
  (1) a member's digest or size differs from the manifest
  (2) a member the manifest lists is missing
  (3) the bundle holds a file the manifest does not list
  (4) a member is a symbolic link, which could point elsewhere after signing
  (5) a member names an image that is not by digest or not in the manifest
  (6) the manifest belongs to a different release tag than the one being deployed
A refusal prints one JSON line, event bundle-integrity-failure, and exits with code 3, so
the deployment stops and Splunk raises it from the job's failure.

Usage:
  bundle_manifest.py assemble DIR --project P --tag T --commit C --image REF [--image REF ...] --out FILE
  bundle_manifest.py verify MANIFEST DIR --tag T
"""
import argparse, datetime as dt, hashlib, json, os, re, sys

SCHEMA = 'kestrel-release-manifest/1'
# An image a manifest, chart, or values file names, as the value of an image key.
IMAGE = re.compile(r'''image["']?\s*[:=]\s*["']?([A-Za-z0-9._-]+(?:\.[A-Za-z0-9-]+)+/[A-Za-z0-9._/-]+(?::[A-Za-z0-9._-]+)?(?:@sha256:[0-9a-f]{64})?)''')
BY_DIGEST = re.compile(r'artifactory\.kestrel\.mil/[A-Za-z0-9._/-]+@sha256:[0-9a-f]{64}')
TEXT = ('.yaml', '.yml', '.json', '.tpl', '.txt', '.toml', '.conf', '.env')


def members(root):
    """Every file under root, by POSIX path, and every symbolic link found."""
    files, links = {}, []
    for d, dirs, names in os.walk(root, followlinks=False):
        for n in sorted(dirs + names):
            full = os.path.join(d, n)
            rel = os.path.relpath(full, root).replace(os.sep, '/')
            if os.path.islink(full):
                links.append(rel)
            elif os.path.isfile(full):
                h = hashlib.sha256()
                with open(full, 'rb') as f:
                    for chunk in iter(lambda: f.read(1 << 20), b''):
                        h.update(chunk)
                files[rel] = {'sha256': h.hexdigest(), 'size': os.path.getsize(full)}
    return files, links


def referenced_images(root, files):
    refs = set()
    for rel in files:
        if rel.endswith(TEXT):
            refs |= set(IMAGE.findall(open(os.path.join(root, rel), encoding='utf-8', errors='replace').read()))
    return refs


def assemble(root, project, tag, commit, images, now=None):
    files, links = members(root)
    if links:
        raise ValueError(f'the bundle holds symbolic links, which cannot be pinned: {", ".join(links)}')
    for ref in images:
        if not BY_DIGEST.fullmatch(ref):
            raise ValueError(f'list each image in Artifactory by digest, not {ref}')
    missing = sorted(r for r in referenced_images(root, files) if r not in images)
    if missing:
        raise ValueError(f'the bundle names images the release does not list by digest: {", ".join(missing)}')
    return {'schema': SCHEMA, 'release': {'project': project, 'tag': tag, 'commit': commit},
            'assembled': (now or dt.datetime.now(dt.timezone.utc)).strftime('%Y-%m-%dT%H:%M:%SZ'),
            'members': [{'path': p, **files[p]} for p in sorted(files)], 'images': sorted(images)}


def verify(manifest, root, tag):
    """Return every reason to refuse the bundle, or an empty list."""
    errors = []
    if manifest.get('schema') != SCHEMA:
        return [f"the manifest's schema is {manifest.get('schema')}, not {SCHEMA}"]
    if manifest.get('release', {}).get('tag') != tag:
        errors.append(f"the manifest is for {manifest.get('release', {}).get('tag')}, not the release being deployed, {tag}")
    files, links = members(root)
    want = {m['path']: m for m in manifest.get('members', [])}
    for p in sorted(set(want) - set(files)):
        errors.append(f'{p}: listed in the manifest, missing from the bundle')
    for p in sorted(set(files) - set(want)):
        errors.append(f'{p}: in the bundle, not in the manifest')
    for p in sorted(set(want) & set(files)):
        if files[p]['sha256'] != want[p].get('sha256') or files[p]['size'] != want[p].get('size'):
            errors.append(f'{p}: its digest differs from the manifest')
    for p in links:
        errors.append(f'{p}: a symbolic link, which a bundle may not hold')
    for ref in sorted(referenced_images(root, {p: 1 for p in files if p in want})):
        if ref not in manifest.get('images', []):
            errors.append(f'{ref}: named in the bundle, not listed in the manifest by digest')
    return errors


def main(argv):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('assemble')
    a.add_argument('dir')
    a.add_argument('--project', required=True)
    a.add_argument('--tag', required=True)
    a.add_argument('--commit', required=True)
    a.add_argument('--image', action='append', default=[])
    a.add_argument('--out', required=True)
    v = sub.add_parser('verify')
    v.add_argument('manifest')
    v.add_argument('dir')
    v.add_argument('--tag', required=True)
    args = ap.parse_args(argv)
    if args.cmd == 'assemble':
        try:
            m = assemble(args.dir, args.project, args.tag, args.commit, args.image)
        except ValueError as e:
            print(f'Bundle not assembled: {e}')
            return 1
        json.dump(m, open(args.out, 'w', encoding='utf-8'), indent=2, sort_keys=True)
        print(f"{len(m['members'])} members and {len(m['images'])} images recorded for {args.tag}")
        return 0
    errors = verify(json.load(open(args.manifest, encoding='utf-8')), args.dir, args.tag)
    if errors:
        print(json.dumps({'event': 'bundle-integrity-failure', 'tag': args.tag, 'reasons': errors}))
        return 3
    print(f'The bundle matches its signed manifest for {args.tag}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
