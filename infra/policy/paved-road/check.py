"""Check the approved component and paved-road template catalog. AP-2.2.2, under ASP Section 3.

The rules:
  (1) Every language the coding standard approves for new services has a template, in
      place or planned with a due date the demo clock has not passed. A vendor-SDK-only
      language needs none.
  (2) Every vetted library is pinned to one version under a license the dependency
      criteria accept.
  (3) Each template in place pins exactly its vetted libraries in its manifests, no more
      and no fewer, and carries its tests.
  (4) Its pipeline includes every catalog template at one release tag, the integrity
      guard first, and each included template exists.
  (5) Each of its defaults is wired in: the named file holds every named text. Every
      template carries authentication, token validation, cryptography, input
      validation, logging, error handling, and no debug.
  (6) Its Containerfile installs wheels only, from Artifactory, and every file the
      catalog copies in exists in this repository.
  (7) The catalog is reviewed each quarter, and ASP Section 3 links it and names each
      template in place.

Run from the repository root: python infra/policy/paved-road/check.py [catalog]
"""
import datetime, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
cat_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'catalog.yaml')
BASE = os.path.dirname(os.path.abspath(cat_path))
cat = yaml.safe_load(open(cat_path, encoding='utf-8'))
std = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'policy', 'coding-standard', 'standard.yaml'), encoding='utf-8'))
crit = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'policy', 'dependencies', 'criteria.yaml'), encoding='utf-8'))
asp = open(os.environ.get('PAVED_ROAD_ASP') or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
TEMPLATES = os.path.join(ROOT, 'infra', 'pipeline', 'templates')
DEFAULTS = {'authentication', 'token_validation', 'cryptography', 'input_validation', 'logging', 'error_handling', 'no_debug'}
yaml.SafeLoader.add_constructor('!reference', lambda loader, node: loader.construct_sequence(node))
errors = []

# (1) A template for each language approved for new services.
by_lang = {t.get('language'): t for t in cat.get('templates') or []}
for lang in std['languages']:
    if 'vendor SDK' in lang['use']:
        continue
    t = by_lang.get(lang['language'])
    if not t:
        errors.append(f"(1) {lang['language']}: the coding standard approves it for new services, but no template covers it")
    elif t.get('status') == 'planned' and (not t.get('due') or datetime.date.fromisoformat(str(t['due'])) < clock):
        errors.append(f"(1) {t['id']}: is planned, but its due date has passed or is missing")
    elif t.get('status') not in ('in-place', 'planned'):
        errors.append(f"(1) {t['id']}: status must be in-place or planned")

# (2) The vetted set.
accepted = set(crit['licenses']['accepted'])
for group, libs in (cat.get('vetted') or {}).items():
    for lib in libs:
        if not re.fullmatch(r'\d+(\.\d+)*', str(lib.get('version', ''))):
            errors.append(f"(2) {group} {lib.get('name')}: must be pinned to one exact version")
        if lib.get('license') not in accepted:
            errors.append(f"(2) {group} {lib.get('name')}: its license {lib.get('license')} is not one the dependency criteria accept")


def pins(path):
    out = {}
    for line in open(path, encoding='utf-8').read().splitlines():
        line = line.split('#', 1)[0].strip()
        if line:
            m = re.fullmatch(r'([A-Za-z0-9_.-]+)==([0-9.]+)', line)
            out[m.group(1).lower() if m else line] = m.group(2) if m else None
    return out


for t in cat.get('templates') or []:
    if t.get('status') != 'in-place':
        continue
    tid, tdir = t['id'], os.path.join(BASE, t['path'])
    if not os.path.isdir(tdir):
        errors.append(f'(3) {tid}: its folder {t["path"]} does not exist')
        continue
    # (3) Manifests and tests.
    for key in ('manifest', 'test_manifest'):
        m = t.get(key)
        if not m:
            continue
        want = {lib['name'].lower(): str(lib['version']) for lib in cat['vetted'].get(m['vetted'], [])}
        have = pins(os.path.join(tdir, m['file']))
        if have != want:
            errors.append(f"(3) {tid}: {m['file']} pins {have}, but the vetted set is {want}")
    if not t.get('tests') or not os.listdir(os.path.join(tdir, t['tests'])):
        errors.append(f'(3) {tid}: carries no tests')
    # (4) The pipeline.
    ci = yaml.safe_load(open(os.path.join(tdir, '.gitlab-ci.yml'), encoding='utf-8'))
    inc = ci.get('include') or []
    files = [f for i in inc for f in ([i['file']] if isinstance(i.get('file'), str) else i.get('file') or [])]
    refs = {i.get('ref') for i in inc}
    if files != cat['pipeline'] and sorted(files) != sorted(cat['pipeline']):
        errors.append(f'(4) {tid}: includes {sorted(set(cat["pipeline"]) ^ set(files))} differently from the catalog')
    if not files or files[0] != 'pipeline-integrity.gitlab-ci.yml':
        errors.append(f'(4) {tid}: must include the pipeline integrity guard first')
    if len(refs) != 1 or not re.fullmatch(r'v\d+\.\d+\.\d+', str(next(iter(refs), ''))):
        errors.append(f'(4) {tid}: must include every template at one release tag')
    for f in files:
        if not os.path.exists(os.path.join(TEMPLATES, f)):
            errors.append(f'(4) {tid}: includes {f}, which is not a pipeline template')
    # (5) Defaults.
    d = t.get('defaults') or {}
    for k in sorted(DEFAULTS - set(d)):
        errors.append(f'(5) {tid}: carries no {k} default')
    for k, v in d.items():
        p = os.path.join(tdir, v['file'])
        text = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
        for h in v['has']:
            if h not in text:
                errors.append(f"(5) {tid}: its {k} default is not wired in, since {v['file']} lacks {h!r}")
    # (6) The image.
    cf = open(os.path.join(tdir, 'Containerfile'), encoding='utf-8').read()
    if t['language'] == 'Python' and ('--only-binary=:all:' not in cf or 'https://artifactory.kestrel.mil/' not in cf):
        errors.append(f'(6) {tid}: its image must install wheels only, from Artifactory')
for dst, src in (cat.get('copies') or {}).items():
    if not os.path.exists(os.path.join(ROOT, src)):
        errors.append(f'(6) {dst}: is copied from {src}, which does not exist')

# (7) Review and the ASP.
if cat.get('review_cycle') != 'Periodic (Quarterly)' or not cat.get('reviews'):
    errors.append('(7) the catalog must be reviewed each quarter, with its reviews recorded')
s3 = asp.split('\n## 3. ', 1)[-1].split('\n## 4. ', 1)[0]
if 'infra/policy/paved-road/catalog.yaml' not in s3:
    errors.append('(7) ASP Section 3 does not link the paved road catalog')
for t in cat.get('templates') or []:
    if t.get('status') == 'in-place' and f"`{t['id']}`" not in s3:
        errors.append(f"(7) ASP Section 3 does not name the {t['id']} template")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
live = [t['id'] for t in cat['templates'] if t['status'] == 'in-place']
print(f"Paved road: {len(live)} template in place ({', '.join(live)}) and {len(cat['templates']) - len(live)} planned, "
      f"{sum(len(v) for v in cat['vetted'].values())} vetted libraries pinned under accepted licenses, every gate included, and every default wired in")
