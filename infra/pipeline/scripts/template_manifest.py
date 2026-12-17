"""Build or read the signed manifest of a pipeline templates release. AP-2.23.1.

Each release tag of platform/pipeline-templates is signed at a key ceremony, not by the
pipeline. The manifest lists the SHA-384 digest of every file in the tagged tree, one
line per file in the format sha384sum writes and checks, sorted by path:

    <96 hex digits>  <path>

Two Platform Team key officers rebuild the manifest from a clean clone of the tag,
compare it with the one the tag pipeline built, and sign it with the pipeline template
signing key in the nShield security world, which needs both their cards. No runner
identity can reach that key. The manifest and its Sigstore bundle are published as the
generic package pipeline-templates/<tag> in the templates project.

pipeline_guard.py reads the same format, so the guard and sha384sum agree on what a
release contains.

Usage:
  template_manifest.py build DIR > templates.sha384
  template_manifest.py diff A B     compares two manifests, and fails on any difference
"""
import hashlib, os, re, sys

NAME = 'templates.sha384'
BUNDLE = 'templates.sha384.sigstore.json'
PACKAGE = 'pipeline-templates'
LINE = re.compile(r'([0-9a-f]{96})  (\S.*)')


def build(root):
    """The manifest of every file under root, leaving out .git and the manifest itself."""
    out = []
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x != '.git')
        for f in files:
            p = os.path.relpath(os.path.join(d, f), root).replace(os.sep, '/')
            if p in (NAME, BUNDLE):
                continue
            with open(os.path.join(d, f), 'rb') as fh:
                out.append((p, hashlib.sha384(fh.read()).hexdigest()))
    return ''.join(f'{h}  {p}\n' for p, h in sorted(out))


def parse(text):
    """The manifest's digests by path. Raises ValueError on a malformed or repeated line."""
    digests = {}
    for n, line in enumerate(text.splitlines(), 1):
        m = LINE.fullmatch(line)
        if not m or m.group(2) in digests:
            raise ValueError(f'line {n} of the manifest is malformed or repeats a path')
        digests[m.group(2)] = m.group(1)
    if not digests:
        raise ValueError('the manifest lists no files')
    return digests


def digest(data):
    return hashlib.sha384(data if isinstance(data, bytes) else data.encode('utf-8')).hexdigest()


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == 'build':
        sys.stdout.write(build(sys.argv[2]))
    elif len(sys.argv) == 4 and sys.argv[1] == 'diff':
        a, b = (parse(open(x, encoding='utf-8').read()) for x in sys.argv[2:])
        changed = sorted(p for p in set(a) | set(b) if a.get(p) != b.get(p))
        if changed:
            sys.exit('the manifests differ at: ' + ', '.join(changed))
        print(f'the manifests agree on {len(a)} files')
    else:
        sys.exit(__doc__)
