"""Prove the environment checks and the training entry point refuse what they should.

The lock and Dockerfile checks get a sound file, which must pass, and one break at a time.
The hash comparison and the entry point run against stand-in distributions and a
stand-in nvidia-smi, so no GPU is needed. The entry point runs a real child process that
writes to scratch, and the scratch directory must be empty afterward, whatever the
child's result.
Run from the repository root: python infra/pipeline/scripts/test_training_env.py
"""
import json, os, shutil, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import training_entrypoint as ep  # noqa: E402
import training_env as te  # noqa: E402

H1, H2 = 'a' * 64, 'b' * 64
LOCK = f"""--index-url https://artifactory.kestrel.mil/artifactory/api/pypi/pypi/simple
torch==2.4.1 \\
    --hash=sha256:{H1}
numpy==1.26.4 ; python_version >= "3.10" \\
    --hash=sha256:{H1} \\
    --hash=sha256:{H2}
"""
IMAGE = 'artifactory.kestrel.mil/ml/training-base'
DOCKER = f"""FROM {IMAGE}@sha256:{'c' * 64}
COPY requirements.lock .
RUN pip install --require-hashes --no-deps -r requirements.lock
"""
LOCK_CASES = {
    'a range instead of a pin': (LOCK.replace('torch==2.4.1', 'torch>=2.4'), 'not pinned'),
    'a package with no hash': (LOCK + 'pyyaml==6.0.2\n', 'needs at least one'),
    'an md5 hash': (LOCK.replace(f'sha256:{H2}', 'md5:' + 'd' * 32), 'needs at least one'),
    'another index': (LOCK + '--extra-index-url https://pypi.org/simple\n', 'Artifactory index'),
    'an editable install': (LOCK + '-e git+https://gitlab.kestrel.mil/ml/x.git#egg=x\n', 'Artifactory index'),
    'a direct URL': (LOCK + f'x @ https://files.invalid/x.whl --hash=sha256:{H1}\n', 'not pinned'),
    'a package pinned twice': (LOCK + f'torch==2.4.0 --hash=sha256:{H1}\n', 'pinned twice'),
    'an empty lock file': ('# nothing\n', 'pins nothing'),
}
DOCKER_CASES = {
    'a base image by tag': (DOCKER.replace(f"@sha256:{'c' * 64}", ':2028.08'), 'approved image by digest'),
    'a base image from Docker Hub': (DOCKER.replace(IMAGE, 'docker.io/pytorch/pytorch'), 'approved image by digest'),
    'conda in the build': (DOCKER + 'RUN conda install -y cudatoolkit\n', 'package manager'),
    'apt in the build': (DOCKER + 'RUN apt-get install -y libcudnn8\n', 'package manager'),
    'a download run in a shell': (DOCKER + 'RUN curl -s https://x.invalid/i.sh | sh\n', 'pipes a download'),
    'pip resolving dependencies': (DOCKER.replace(' --no-deps', ''), 'with --require-hashes and --no-deps'),
    'a second pip install': (DOCKER + 'RUN pip install --require-hashes --no-deps -r requirements.lock && pip install extra\n', 'pip must install only'),
    'no install of the lock file': (DOCKER.replace('RUN pip install --require-hashes --no-deps -r requirements.lock\n', ''), 'exactly once'),
}


class Hash:
    mode, value = 'sha256', ''


class Dist:
    def __init__(self, name, version, record):
        self.metadata, self.version, self.record, self.files = {'Name': name}, version, record, []

    def read_text(self, _):
        return self.record


def query(apps='', used='0', driver='550.54.15'):
    def q(args):
        joined = ' '.join(args)
        if 'compute-apps' in joined:
            return apps
        if 'memory.used' in joined:
            return f'0, {used}\n1, {used}\n'
        return f'{driver}\n{driver}\n'
    return q


DISTS = [Dist('torch', '2.4.1', 'torch/__init__.py,sha256=x,1\n'), Dist('numpy', '1.26.4', 'numpy/__init__.py,sha256=y,1\n')]
failed = []


def expect(label, ok):
    print(f"{'passed' if ok else 'FAILED'}: {label}")
    failed.append(label) if not ok else None


expect('the sound lock file', te.check_lock(LOCK) == [])
for label, (text, want) in LOCK_CASES.items():
    expect(f'refuses {label}', any(want in p for p in te.check_lock(text)))
expect('the sound Dockerfile', te.check_dockerfile(DOCKER, [IMAGE]) == [])
for label, (text, want) in DOCKER_CASES.items():
    expect(f'refuses {label}', any(want in p for p in te.check_dockerfile(text, [IMAGE])))

# The hash and the comparison.
comp, changed = te.components(IMAGE + '@sha256:' + 'c' * 64, query(), DISTS)
base = {'environment_sha256': te.env_hash(comp), 'components': comp}
expect('the same environment matches its baseline', te.compare(base, comp, changed) == [])
for label, mutate, want in (
        ('a driver the baseline does not have', lambda c: c.update(driver='560.28.03'), 'driver is 560.28.03'),
        ('another image', lambda c: c.update(image=IMAGE + '@sha256:' + 'f' * 64), 'image is'),
        ('a side-loaded wheel', lambda c: c['packages'].update({'extra==1.0': 'e' * 64}), 'not in the baseline'),
        ('a package whose files were replaced', lambda c: c['packages'].update({'torch==2.4.1': 'e' * 64}), 'different RECORD')):
    c = json.loads(json.dumps(comp))
    mutate(c)
    expect(f'halts on {label}', any(want in d for d in te.compare(base, c, [])))
expect('halts on a file that differs from its RECORD', te.compare(base, comp, ['torch: torch/x.py differs from its RECORD']) != [])

# The entry point.
CHILD_OK = [sys.executable, '-c', "import os, sys; open(os.path.join(sys.argv[1], 'shard.bin'), 'w').write('x')"]
CHILD_FAIL = [sys.executable, '-c', "import os, sys; open(os.path.join(sys.argv[1], 'shard.bin'), 'w').write('x'); sys.exit(3)"]


def entry(child, q=query(), dirty=False, baseline=base):
    root = tempfile.mkdtemp()
    scratch, cache = os.path.join(root, 'scratch'), os.path.join(root, 'cache')
    os.makedirs(cache)
    open(os.path.join(cache, 'kernel.bin'), 'w').write('x')
    if dirty:
        os.makedirs(scratch)
        open(os.path.join(scratch, 'left.bin'), 'w').write('x')
    path = os.path.join(root, 'baseline.json')
    json.dump(baseline, open(path, 'w'))
    os.environ['KESTREL_RUN_RECORD_DIR'] = os.path.join(root, 'record')
    code = ep.run(['--baseline', path, '--', *child, scratch], scratch, [cache], 1024, q, comp['image'], DISTS)
    state = {'scratch': os.listdir(scratch) if os.path.isdir(scratch) else [], 'cache': os.listdir(cache),
             'record': os.path.exists(os.path.join(root, 'record', 'environment.json'))}
    shutil.rmtree(root)
    return code, state


code, s = entry(CHILD_OK)
expect('a sound run exits 0, records its hash, and leaves scratch and caches empty', code == 0 and s == {'scratch': [], 'cache': [], 'record': True})
code, s = entry(CHILD_FAIL)
expect('a failed run keeps its exit code and is still wiped', code == 3 and s['scratch'] == [] and s['cache'] == [])
code, s = entry(CHILD_OK, dirty=True)
expect('a node holding an earlier job\'s scratch is refused', code == ep.NOT_FRESH and not s['record'])
code, _ = entry(CHILD_OK, q=query(apps='4242\n'))
expect('a node whose devices run another process is refused', code == ep.NOT_FRESH)
code, _ = entry(CHILD_OK, q=query(used='30000'))
expect('a node whose devices hold another job\'s memory is refused', code == ep.NOT_FRESH)
code, s = entry(CHILD_OK, q=query(driver='560.28.03'))
expect('a run on a changed environment halts before the code runs', code == ep.MISMATCH and not s['record'])
expect('a command without the baseline is refused', ep.run(['--', 'python', 'x.py'], 's', [], 1024, query()) == 2)

if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(LOCK_CASES) + len(DOCKER_CASES) + 15} cases behaved as expected')
