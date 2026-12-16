"""Check KESTREL's package sources. AP-2.7.1 and AP-2.7.2.

The rules:
  (1) Every ecosystem names its package type, languages, reserved names, upstream, the
      hosts it reaches, the pattern that excludes its reserved names, and its local and
      remote repositories. Every type but Cargo also has a virtual repository.
  (2) Every language the ASP approves has an ecosystem, apart from those that build only
      against vendor SDKs.
  (3) The firewall's F30 package sources are exactly the hosts the repositories reach.
  (4) No two repositories share a key.
  (5) Every image the runners, Containerfiles, admission charts, Kubernetes manifests, and
      pipeline templates use comes from an Artifactory image
      repository listed here, and an image from a remote carries the upstream path of one
      of that remote's namespaces.
  (6) The OpenTofu root builds every ecosystem's repositories.
  (7) The build image resolves Python only through the virtual repository.

Run from the repository root: python infra/artifactory/check.py [repositories]
"""
import glob, os, re, sys
from urllib.parse import urlparse
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
spec = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'repositories.yaml'), encoding='utf-8'))
eco, images = spec['ecosystems'], spec['images']
HOST = 'artifactory.kestrel.mil'
errors = []

# (1) Each ecosystem.
FIELDS = ('package_type', 'languages', 'reserved', 'upstream', 'hosts', 'excludes', 'local', 'remote')
for name, e in eco.items():
    missing = [f for f in FIELDS if not e.get(f)]
    if missing:
        errors.append(f'{name}: missing {missing}')
        continue
    if e['package_type'] != 'cargo' and not e.get('virtual'):
        errors.append(f'{name}: builds must resolve through one virtual repository')
    if urlparse(e['upstream']).hostname not in e['hosts']:
        errors.append(f"{name}: its upstream {e['upstream']} is not among the hosts it reaches")
    if not e['upstream'].startswith('https://'):
        errors.append(f'{name}: the upstream must be reached over HTTPS')

# (2) Every approved language.
asp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
table = asp.split('| Language | Use |')[1].split('\n\n')[0]
approved = set()
for row in table.splitlines()[2:]:
    approved |= {x.strip() for x in row.split('|')[1].split(' or ')}
covered = {l for e in eco.values() for l in e.get('languages', [])} | set(spec.get('not_an_ecosystem', []))
for lang in sorted(approved - covered):
    errors.append(f'{lang}: the ASP approves it, but no ecosystem resolves its packages')

# (3) The firewall's package sources.
rb = yaml.safe_load(open(os.path.join(INFRA, 'network', 'rulebase.yaml'), encoding='utf-8'))
allowed = set(rb['url_categories']['kestrel-package-sources']['urls'])
reached = {h for e in eco.values() for h in e.get('hosts', [])} | {h for r in images['remotes'].values() for h in r['hosts']}
for h in sorted(reached - allowed):
    errors.append(f'{h}: a repository reaches it, but F30 does not allow it')
for h in sorted(allowed - reached):
    errors.append(f'{h}: F30 allows it, but no repository uses it')

# (4) Unique keys.
keys = [e.get(k) for e in eco.values() for k in ('local', 'remote', 'virtual') if e.get(k)] + [images['local'], *images['remotes']]
for k in sorted({k for k in keys if keys.count(k) > 1}):
    errors.append(f'{k}: two repositories share this key')

# (5) Every image reference.
image_repos = {images['local'], *images['remotes']}
refs = []
runners = yaml.safe_load(open(os.path.join(INFRA, 'pipeline', 'runners.yaml'), encoding='utf-8'))['defaults']
refs += [runners['image'], runners['helper_image']] + [i.rstrip('*') for i in runners['allowed_images']]
base = yaml.safe_load(open(os.path.join(INFRA, 'images', 'containers', 'base-images.yaml'), encoding='utf-8'))
refs += base['upstream'] + [i['published'] for i in base['images'].values()]
for cf in glob.glob(os.path.join(INFRA, 'images', 'containers', '*', 'Containerfile')):
    text = open(cf, encoding='utf-8').read()
    refs += re.findall(r'^FROM\s+(\S+)', text, re.M) + re.findall(r'^COPY\s+--from=(\S+/\S+)', text, re.M)
def repositories(node):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in ('repository', 'crdRepository') and isinstance(v, str):
                yield v
            else:
                yield from repositories(v)
    elif isinstance(node, list):
        for v in node:
            yield from repositories(v)
for values in glob.glob(os.path.join(INFRA, 'kubernetes', 'admission', '*-values.yaml')):
    refs += list(repositories(yaml.safe_load(open(values, encoding='utf-8'))))
# Every image a Kubernetes manifest or pipeline template names directly, outside the test
# samples that break the rules on purpose.
IMAGE_REF = re.compile(r'^\s*-?\s*(?:image|[A-Z_]*_IMAGE):\s+["\']?([\w.-]+\.[\w.-]+/[^\s"\']+)', re.M)
for f in glob.glob(os.path.join(INFRA, 'kubernetes', '**', '*.yaml'), recursive=True) + \
        glob.glob(os.path.join(INFRA, 'pipeline', 'templates', '*.yml')):
    if os.sep + 'tests' + os.sep not in f:
        refs += IMAGE_REF.findall(open(f, encoding='utf-8').read())
for ref in refs:
    host, _, path = ref.partition('/')
    if host != HOST:
        errors.append(f'{ref}: images come only from Artifactory')
    elif path and path.split('/')[0] not in image_repos:
        errors.append(f"{ref}: {path.split('/')[0]} is not an Artifactory image repository")
    elif path.split('/')[0] in images['remotes']:
        repo, _, upstream = path.partition('/')
        if upstream and not any(upstream.startswith(p) for p in images['remotes'][repo]['paths']):
            errors.append(f"{ref}: {upstream} is not under {repo}'s upstream namespaces {images['remotes'][repo]['paths']}")

# (6) The OpenTofu root.
tf = open(os.path.join(HERE, 'main.tf'), encoding='utf-8').read()
for name, e in eco.items():
    for k in ('local', 'remote', 'virtual'):
        if e.get(k) and f'local.eco.{name}.{k}' not in tf:
            errors.append(f'{name}: main.tf does not build its {k} repository')

# (7) The build image's resolver.
cf = open(os.path.join(INFRA, 'images', 'containers', 'build-base', 'Containerfile'), encoding='utf-8').read()
want = f"PIP_INDEX_URL=https://{HOST}/artifactory/api/pypi/{eco['python']['virtual']}/simple"
if want not in cf:
    errors.append(f'build-base: must set {want}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(eco)} package ecosystems and {len(image_repos)} image repositories, every approved language covered, '
      f'{len(reached)} upstream hosts matching F30, every image from Artifactory')
