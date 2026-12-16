"""Prove bundle_manifest.py refuses each way a release bundle can change after assembly.

Each case assembles a small notional bundle, a Kubernetes manifest naming the release
image by digest plus a migration script, then tampers with it and expects verify to refuse
it. The untouched bundle must pass, and assembly must refuse an image named by tag.
Run from the repository root: python infra/pipeline/scripts/test_bundle_manifest.py
"""
import os, shutil, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bundle_manifest as bm  # noqa: E402

IMAGE = 'artifactory.kestrel.mil/mt1/analyst-portal@sha256:' + 'a' * 64
OTHER = 'artifactory.kestrel.mil/mt1/analyst-portal@sha256:' + 'b' * 64
DEPLOY = f'apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: analyst-portal\nspec:\n  template:\n    spec:\n      containers:\n        - name: portal\n          image: {IMAGE}\n'


def bundle():
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, 'k8s'))
    open(os.path.join(d, 'k8s', 'deployment.yaml'), 'w', encoding='utf-8').write(DEPLOY)
    open(os.path.join(d, 'migrate.sql'), 'w', encoding='utf-8').write('ALTER TABLE reports ADD COLUMN reviewed boolean;\n')
    return d


def write(rel, text):
    return lambda d: open(os.path.join(d, rel), 'w', encoding='utf-8').write(text)


def link(d):
    os.remove(os.path.join(d, 'migrate.sql'))
    os.symlink(os.path.join(d, 'k8s', 'deployment.yaml'), os.path.join(d, 'migrate.sql'))


CASES = {
    'a changed migration script': (write('migrate.sql', 'DROP TABLE reports;\n'), 'v1.4.0'),
    'a member removed': (lambda d: os.remove(os.path.join(d, 'migrate.sql')), 'v1.4.0'),
    'a file added': (write('k8s/extra.yaml', 'kind: ConfigMap\n'), 'v1.4.0'),
    'the image swapped for another digest': (write('k8s/deployment.yaml', DEPLOY.replace(IMAGE, OTHER)), 'v1.4.0'),
    'an older release deployed under this tag': (lambda d: None, 'v1.5.0'),
}
if hasattr(os, 'symlink'):
    CASES['a member replaced by a link'] = (link, 'v1.4.0')
failed = []
d = bundle()
m = bm.assemble(d, 'kestrel/mt1/analyst-portal', 'v1.4.0', 'c' * 40, [IMAGE])
ok = not bm.verify(m, d, 'v1.4.0') and len(m['members']) == 2
failed += [] if ok else ['the untouched bundle']
print(f"{'accepted' if ok else 'REFUSED'}: the untouched bundle")
shutil.rmtree(d)
for name, (tamper, tag) in CASES.items():
    d = bundle()
    m = bm.assemble(d, 'kestrel/mt1/analyst-portal', 'v1.4.0', 'c' * 40, [IMAGE])
    try:
        tamper(d)
    except OSError as e:
        print(f'skipped: {name} ({e})')
        shutil.rmtree(d)
        continue
    refused = bool(bm.verify(m, d, tag))
    shutil.rmtree(d)
    failed += [] if refused else [name]
    print(f"{'refused' if refused else 'ACCEPTED'}: {name}")

# Assembly refuses an image by tag, or one the release does not list.
for name, image, text in (('an image named by tag', IMAGE, DEPLOY.replace(IMAGE, 'artifactory.kestrel.mil/mt1/analyst-portal:1.4.0')),
                          ('an image from outside Artifactory', IMAGE, DEPLOY.replace(IMAGE, 'docker.io/library/nginx:latest'))):
    d = bundle()
    write('k8s/deployment.yaml', text)(d)
    try:
        bm.assemble(d, 'kestrel/mt1/analyst-portal', 'v1.4.0', 'c' * 40, [image])
        failed.append(name)
        print(f'ACCEPTED: {name}')
    except ValueError:
        print(f'refused: {name}')
    shutil.rmtree(d)

# The command line exits 3 on a refusal, which the deployment job stops on.
d = bundle()
out = os.path.join(os.path.dirname(d), os.path.basename(d) + '-manifest.json')
rc1 = bm.main(['assemble', d, '--project', 'p', '--tag', 'v1.4.0', '--commit', 'c' * 40, '--image', IMAGE, '--out', out])
write('migrate.sql', 'DROP TABLE reports;\n')(d)
rc2 = bm.main(['verify', out, d, '--tag', 'v1.4.0'])
shutil.rmtree(d)
os.remove(out)
if (rc1, rc2) != (0, 3):
    failed.append('the command line exit codes')
if failed:
    sys.exit(f'{len(failed)} cases failed: {failed}')
print(f'{len(CASES) + 3} cases behaved as the manifest requires')
