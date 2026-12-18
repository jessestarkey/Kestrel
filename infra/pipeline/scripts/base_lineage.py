"""Record the base images a build inherits from. AP-2.14.1.

Reads a Containerfile and writes the lineage predicate the base-image-lineage template
attaches to the built image with Cosign, keyed to its digest:

  python infra/pipeline/scripts/base_lineage.py CONTAINERFILE IMAGE [--build-arg NAME=VALUE ...] > lineage.json

For the final stage's base and every image a stage starts from or copies from, the
predicate records the reference, its digest, the Artifactory repository it came through,
and the upstream registry behind that repository. A later reader can then follow a
fielded image back through each base without rebuilding it, since every KESTREL base
carries its own record.

It exits 1, after writing the predicate, when any reference is not pinned by digest or
is not an approved base in infra/images/containers/base-images.yaml. A tag can move, so
an unpinned record could not say which base a fielded image holds. A base outside the
golden images is a finding in itself. So is a base whose upstream is past the end of life
that file records (AP-2.14.2), judged on the build's own date.
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
HOST = 'artifactory.kestrel.mil'
PREDICATE_TYPE = 'https://kestrel.mil/attestations/base-image-lineage/v1'


def approved_bases():
    b = yaml.safe_load(open(os.path.join(INFRA, 'images', 'containers', 'base-images.yaml'), encoding='utf-8'))
    return set(b['upstream']) | {i['published'] for i in b['images'].values()}


def end_of_life():
    """Each approved base's end of life. A KESTREL image takes its upstream's."""
    b = yaml.safe_load(open(os.path.join(INFRA, 'images', 'containers', 'base-images.yaml'), encoding='utf-8'))
    eol = {k: dt.date.fromisoformat(str(v)) for k, v in (b.get('end_of_life') or {}).items()}
    up = min(eol.values()) if eol else None
    for i in b['images'].values():
        if up:
            eol.setdefault(i['published'], up)
    return eol


def upstreams():
    """Each Artifactory image repository and the registry it draws from."""
    imgs = yaml.safe_load(open(os.path.join(INFRA, 'artifactory', 'repositories.yaml'), encoding='utf-8'))['images']
    out = {k: r['upstream'] for k, r in imgs['remotes'].items()}
    out[imgs['local']] = f'{HOST} (KESTREL-built)'
    return out


def instructions(text):
    """Containerfile instructions, with continuation lines joined and comments dropped."""
    text = re.sub(r'\\\r?\n', ' ', text)
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith('#'):
            word, _, rest = line.partition(' ')
            yield word.upper(), rest.strip()


def substitute(ref, args):
    return re.sub(r'\$\{?(\w+)\}?', lambda m: args.get(m.group(1), m.group(0)), ref)


def describe(ref, approved, ups, base=True, eol=None, today=None):
    name, _, digest = ref.partition('@')
    if ':' in name.rsplit('/', 1)[-1]:
        name = name.rsplit(':', 1)[0]
    host, _, path = name.partition('/')
    repo = path.split('/')[0] if host == HOST else None
    problems = []
    if not re.fullmatch(r'sha256:[0-9a-f]{64}', digest):
        problems.append('not pinned by digest')
    if base and name not in approved:
        problems.append('not an approved base in infra/images/containers/base-images.yaml')
    if base and eol and today and name in eol and eol[name] <= today:
        problems.append(f'past its end of life on {eol[name]}')
    if not base and host != HOST:
        problems.append('not pulled through Artifactory')
    return {'reference': ref, 'name': name, 'digest': digest or None, 'repository': repo,
            'source_registry': ups.get(repo), 'problems': problems}


def lineage(containerfile, image, build_args=(), today=None):
    approved, ups, eol = approved_bases(), upstreams(), end_of_life()
    today = today or dt.date.today()
    args = dict(a.split('=', 1) for a in build_args)
    defaults, stages, copied = {}, [], []
    for word, rest in instructions(open(containerfile, encoding='utf-8').read()):
        if word == 'ARG':
            k, _, v = rest.partition('=')
            if not stages:
                defaults.setdefault(k.strip(), v.strip().strip('"'))
        elif word == 'FROM':
            parts = [p for p in rest.split() if not p.startswith('--platform')]
            ref = substitute(parts[0], {**defaults, **args})
            alias = parts[2] if len(parts) >= 3 and parts[1].upper() == 'AS' else None
            stages.append({'alias': alias, 'from': ref})
        elif word in ('COPY', 'ADD'):
            m = re.search(r'--from=(\S+)', rest)
            if m:
                copied.append(substitute(m.group(1), {**defaults, **args}))
    if not stages:
        sys.exit(f'{containerfile}: no FROM instruction')
    names = {s['alias'] for s in stages if s['alias']}

    def external(ref):
        return ref not in names and ref != 'scratch' and not ref.isdigit()

    bases = [describe(s['from'], approved, ups, eol=eol, today=today) for s in stages if external(s['from'])]
    # An image a stage copies files from is not a base, but its files ship in the image, so
    # it must still come through Artifactory and be pinned.
    copies = [describe(r, approved, ups, base=False) for r in copied if external(r)]
    # The final stage's base, following stage aliases back to an image.
    final = stages[-1]['from']
    while final in names:
        final = next(s['from'] for s in stages if s['alias'] == final)
    return {'predicateType': PREDICATE_TYPE, 'image': image, 'containerfile': containerfile.replace(os.sep, '/'),
            'base': describe(final, approved, ups, eol=eol, today=today) if final != 'scratch' else None,
            'stage_bases': bases, 'copied_from': copies}


def problems(rec):
    out = []
    for r in [rec['base']] * bool(rec['base']) + rec['stage_bases'] + rec['copied_from']:
        out += [f"{r['reference']}: {p}" for p in r['problems']]
    return sorted(set(out))


def main(argv):
    if len(argv) < 2 or any(not a.startswith('--build-arg') for a in argv[2::2]):
        sys.exit(__doc__)
    build_args = [v for k, v in zip(argv[2::2], argv[3::2]) if k == '--build-arg']
    rec = lineage(argv[0], argv[1], build_args)
    print(json.dumps(rec, indent=1))
    bad = problems(rec)
    if bad:
        sys.exit('lineage finding:\n  ' + '\n  '.join(bad))


if __name__ == '__main__':
    main(sys.argv[1:])
