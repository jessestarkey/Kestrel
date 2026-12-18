"""Test the base image lineage record. AP-2.14.1.

KESTREL's own three Containerfiles must each record an approved base by digest, and each
broken Containerfile below must be refused with its finding.
Run from the repository root: python infra/pipeline/scripts/test_base_lineage.py
"""
import glob, importlib.util, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
spec = importlib.util.spec_from_file_location('base_lineage', os.path.join(HERE, 'base_lineage.py'))
bl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bl)
D1, D2 = 'sha256:' + '1' * 64, 'sha256:' + '2' * 64
IRONBANK = 'artifactory.kestrel.mil/ironbank/ironbank/redhat/ubi/ubi9-minimal'
MINIMAL = 'artifactory.kestrel.mil/platform/kestrel-ubi9-minimal'
IMAGE = 'artifactory.kestrel.mil/platform/analyst-portal@sha256:' + 'a' * 64
failures = []


def expect(name, cond):
    print(f"{'ok' if cond else 'FAILED'}: {name}")
    if not cond:
        failures.append(name)


def run(text, *args):
    with tempfile.NamedTemporaryFile('w', suffix='.Containerfile', delete=False, encoding='utf-8') as f:
        f.write(text)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'base_lineage.py'), f.name, IMAGE, *args], capture_output=True, text=True)
    os.unlink(f.name)
    return r.returncode, (json.loads(r.stdout) if r.stdout.strip() else None), r.stderr


# KESTREL's own images, each a link in the chain back to Iron Bank.
for cf in sorted(glob.glob(os.path.join(INFRA, 'images', 'containers', '*', 'Containerfile'))):
    rec = bl.lineage(cf, IMAGE)
    expect(f'{os.path.basename(os.path.dirname(cf))} records an approved base by digest',
           not bl.problems(rec) and rec['base']['digest'].startswith('sha256:'))
minimal = bl.lineage(os.path.join(INFRA, 'images', 'containers', 'ubi9-minimal', 'Containerfile'), IMAGE)
expect('the minimal image records Iron Bank as its source registry', minimal['base']['source_registry'] == 'https://registry1.dso.mil')
build = bl.lineage(os.path.join(INFRA, 'images', 'containers', 'build-base', 'Containerfile'), IMAGE)
expect('the job image records every image it copies tools from', len(build['copied_from']) == 6 and all(c['digest'] for c in build['copied_from']))

# A multi-stage build records the final stage's base through its alias, and an ARG
# default or a build argument resolves before the check.
rc, rec, _ = run(f'ARG BASE={MINIMAL}@{D1}\nFROM ${{BASE}} AS build\nRUN make\nFROM build AS final\nUSER 10001\n')
expect('an ARG default resolves, and the final base follows stage aliases', rc == 0 and rec['base']['reference'] == f'{MINIMAL}@{D1}')
rc, rec, _ = run('ARG BASE\nFROM $BASE\n', '--build-arg', f'BASE={IRONBANK}@{D2}')
expect('a build argument resolves', rc == 0 and rec['base']['digest'] == D2)
rc, rec, _ = run(f'FROM {MINIMAL}@{D1} AS build\nFROM scratch\nCOPY --from=build /app /app\n')
expect('a final stage from scratch has no base, and copying from a stage is not an image', rc == 0 and rec['base'] is None and not rec['copied_from'])

# A base past its upstream's end of life is a finding, judged on the build's date. AP-2.14.2.
import datetime as dt  # noqa: E402
eol = bl.end_of_life()[IRONBANK]
cf = os.path.join(INFRA, 'images', 'containers', 'ubi9-minimal', 'Containerfile')
expect('a base the day before its end of life passes', not bl.problems(bl.lineage(cf, IMAGE, today=eol - dt.timedelta(days=1))))
expect('a base on its end of life fails', any('end of life' in p for p in bl.problems(bl.lineage(cf, IMAGE, today=eol))))
expect('a KESTREL image inherits its upstream end of life', bl.end_of_life()[MINIMAL] == eol)

# Findings. The predicate is still written, so the record shows what was found.
for name, text, finding in [
    ('a base by tag', f'FROM {MINIMAL}:2028.01\n', 'not pinned by digest'),
    ('a base outside the golden images', f'FROM artifactory.kestrel.mil/dockerhub/library/alpine@{D1}\n', 'not an approved base'),
    ('a base straight from Docker Hub', f'FROM docker.io/library/alpine@{D1}\n', 'not an approved base'),
    ('an unapproved base in an earlier stage', f'FROM artifactory.kestrel.mil/dockerhub/library/golang@{D1} AS build\nFROM {MINIMAL}@{D2}\n', 'not an approved base'),
    ('tools copied from an image by tag', f'FROM {MINIMAL}@{D1}\nCOPY --from=artifactory.kestrel.mil/ghcr/anchore/syft:v1 /syft /syft\n', 'not pinned by digest'),
    ('tools copied from outside Artifactory', f'FROM {MINIMAL}@{D1}\nCOPY --from=ghcr.io/anchore/syft@{D2} /syft /syft\n', 'not pulled through Artifactory'),
]:
    rc, rec, err = run(text)
    expect(f'{name} is a finding', rc != 0 and rec is not None and finding in err)

# The template records, attests under the same predicate type, and holds signing for it.
tpl = open(os.path.join(INFRA, 'pipeline', 'templates', 'base-image-lineage.gitlab-ci.yml'), encoding='utf-8').read()
expect('the template attests and verifies the record under the script\'s predicate type',
       tpl.count(f'--type {bl.PREDICATE_TYPE}') == 2 and 'base_lineage.py "$CONTAINERFILE" "$IMAGE"' in tpl)
expect('the template fails on a finding only after attaching the record', tpl.index('cosign attest') < tpl.index('exit $FINDING'))
expect('signing waits for the lineage record', 'sign:    { extends: .sign-image, needs: [build, container-gate, lineage] }' in tpl)

if failures:
    sys.exit(f'{len(failures)} cases failed')
print('every KESTREL image records its base by digest, and each broken lineage is a finding')
