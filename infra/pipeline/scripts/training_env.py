"""Pin, hash, and verify a training environment. AI-4.13.1 and AI-4.13.2.

  lock LOCK
      Check a training environment's lock file. Every requirement is pinned with == and
      carries at least one sha256 hash, transitive ones included, since pip's
      hash-checking mode fails on any package the file does not name. Editable installs,
      direct URLs, and any index other than Artifactory are refused.
  dockerfile DOCKERFILE
      Check the environment's image build. Every FROM names an approved repository by
      digest, and the only package install is pip's hash-checking install of the lock
      file with no dependency resolution. The accelerator toolkit and driver libraries
      come from the approved base image, so conda, apt, and download-and-run are refused.
  record OUT
      On a training node, write the assembled environment's components and hash as a
      baseline. The ML Team commits it under the definitions directory, where the signed
      manifest covers it.
  verify BASELINE [RECORD]
      On a training node at run start, hash the assembled environment and compare it with
      the baseline. Exits 1 and lists the differing components on a mismatch, so the run
      halts. RECORD, if given, receives the verified hash for the run record and AI-BOM.

The hash covers the image digest the job definition names, the Python version, every
installed distribution with its RECORD file, the accelerator driver, and the CUDA
version. Installed files are also checked against their RECORD hashes, so a wheel
side-loaded or a file overlaid after the image was built shows as a difference.
"""
import base64, hashlib, json, os, re, subprocess, sys
from importlib import metadata

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTER = os.path.join(os.path.dirname(HERE), 'training.yaml')
REQ = re.compile(r'^([A-Za-z0-9][A-Za-z0-9._-]*)(\[[^\]]*\])?==([A-Za-z0-9._+!-]+)$')
HASH = re.compile(r'^--hash=sha256:[0-9a-f]{64}$')
INDEX = re.compile(r'^--index-url[ =]https://artifactory\.kestrel\.mil/\S+$')
INSTALLERS = re.compile(r'\b(conda|mamba|micromamba|apt-get|apt|yum|dnf|apk|uv|poetry)\s+(install|add|sync)\b')
PIP = re.compile(r'\bpip3?\s+install\b([^&;|]*)')


def approved_images():
    import yaml
    return yaml.safe_load(open(REGISTER, encoding='utf-8'))['environments']['images']


def logical_lines(text):
    out, cur = [], ''
    for raw in text.splitlines():
        line = raw.split(' #')[0].rstrip() if not raw.lstrip().startswith('#') else ''
        if line.endswith('\\'):
            cur += line[:-1] + ' '
            continue
        cur += line
        if cur.strip():
            out.append(cur.strip())
        cur = ''
    if cur.strip():
        out.append(cur.strip())
    return out


def check_lock(text):
    problems, names = [], set()
    for line in logical_lines(text):
        if line.startswith('-'):
            if not INDEX.match(line):
                problems.append(f'{line}: the only option a lock file may carry is the Artifactory index')
            continue
        hashes = re.findall(r'--hash\S*', line)
        spec, _, marker = re.sub(r'--hash\S*', '', line).partition(';')
        spec = spec.strip()
        m = REQ.match(spec)
        if not m or '://' in line:
            problems.append(f'{spec}: not pinned to one exact version from the index')
            continue
        if not hashes or not all(HASH.match(h) for h in hashes):
            problems.append(f'{m.group(1)}=={m.group(3)}: needs at least one --hash=sha256 value')
        if re.search(r'(^|\s)-', marker):
            problems.append(f'{m.group(1)}: carries options other than its hashes')
        name = m.group(1).lower().replace('_', '-')
        if name in names:
            problems.append(f'{name}: pinned twice')
        names.add(name)
    if not names:
        problems.append('the lock file pins nothing')
    return problems


def check_dockerfile(text, images):
    problems, installs = [], 0
    froms = 0
    for line in logical_lines(text):
        word = line.split()[0].upper()
        if word == 'FROM':
            froms += 1
            ref = [p for p in line.split()[1:] if not p.startswith('--')][0]
            repo, _, digest = ref.partition('@')
            if repo not in images or not re.fullmatch(r'sha256:[0-9a-f]{64}', digest):
                problems.append(f'FROM {ref}: must be an approved image by digest')
        elif word == 'RUN':
            if INSTALLERS.search(line):
                problems.append(f'{line}: installs from a package manager, so the toolkit is not pinned by the base image')
            if re.search(r'\b(curl|wget)\b[^|]*\|\s*(ba|z)?sh\b', line):
                problems.append(f'{line}: pipes a download into a shell')
            for m in PIP.finditer(line):
                installs += 1
                args = m.group(1).split()
                if '--require-hashes' not in args or '--no-deps' not in args or args[-2:] != ['-r', 'requirements.lock']:
                    problems.append(f'{line.strip()}: pip must install only -r requirements.lock with --require-hashes and --no-deps')
        elif word == 'ADD' and '://' in line:
            problems.append(f'{line}: fetches at build time')
    if froms == 0:
        problems.append('the Dockerfile names no base image')
    if installs != 1:
        problems.append(f'the Dockerfile must install the lock file exactly once, not {installs} times')
    return problems


def run_query(args):
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return ''


def accelerator(query=run_query):
    out = query(['nvidia-smi', '--query-gpu=driver_version', '--format=csv,noheader'])
    drivers = sorted({x.strip() for x in out.splitlines() if x.strip()})
    return {'driver': ','.join(drivers) or 'none', 'cuda': os.environ.get('CUDA_VERSION', 'none')}


def distributions(dists=None):
    """Each installed distribution, its RECORD file's hash, and the files that no longer match it."""
    found, changed = {}, []
    for d in dists if dists is not None else metadata.distributions():
        name = (d.metadata['Name'] or '').lower().replace('_', '-')
        record = d.read_text('RECORD') or ''
        found[f"{name}=={d.version}"] = hashlib.sha256(record.encode()).hexdigest()
        for f in d.files or []:
            if not f.hash or f.hash.mode != 'sha256':
                continue
            path = d.locate_file(f)
            try:
                data = open(path, 'rb').read()
            except OSError:
                changed.append(f'{name}: {f} is missing')
                continue
            got = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b'=').decode()
            if got != f.hash.value:
                changed.append(f'{name}: {f} differs from its RECORD')
    return found, changed


def components(image, query=run_query, dists=None):
    found, changed = distributions(dists)
    comp = {'image': image, 'python': sys.version.split()[0], 'packages': found, **accelerator(query)}
    return comp, changed


def env_hash(comp):
    return hashlib.sha256(json.dumps(comp, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def compare(baseline, comp, changed):
    diffs = list(changed)
    want = baseline.get('components', {})
    for key in sorted(set(want) | set(comp)):
        if key == 'packages':
            a, b = want.get('packages', {}), comp.get('packages', {})
            diffs += [f'package {p} is not in the baseline' for p in sorted(set(b) - set(a))]
            diffs += [f'package {p} is missing' for p in sorted(set(a) - set(b))]
            diffs += [f'package {p} has a different RECORD' for p in sorted(set(a) & set(b)) if a[p] != b[p]]
        elif want.get(key) != comp.get(key):
            diffs.append(f'{key} is {comp.get(key)}, but the baseline has {want.get(key)}')
    if not diffs and baseline.get('environment_sha256') != env_hash(comp):
        diffs.append('the environment hash differs from the baseline')
    return diffs


def main(argv):
    if len(argv) < 2 or argv[0] not in ('lock', 'dockerfile', 'record', 'verify'):
        sys.exit(__doc__)
    cmd = argv[0]
    if cmd == 'lock':
        problems = check_lock(open(argv[1], encoding='utf-8').read())
    elif cmd == 'dockerfile':
        problems = check_dockerfile(open(argv[1], encoding='utf-8').read(), approved_images())
    else:
        image = os.environ.get('KESTREL_IMAGE_DIGEST', '')
        if not image:
            sys.exit('KESTREL_IMAGE_DIGEST is unset, so the image cannot be part of the hash')
        comp, changed = components(image)
        if cmd == 'record':
            if changed:
                sys.exit('\n'.join(changed))
            json.dump({'environment_sha256': env_hash(comp), 'components': comp}, open(argv[1], 'w', encoding='utf-8'), indent=1, sort_keys=True)
            print(f'recorded {env_hash(comp)}')
            return 0
        problems = compare(json.load(open(argv[1], encoding='utf-8')), comp, changed)
        if not problems and len(argv) > 2:
            json.dump({'environment_sha256': env_hash(comp), 'verified': True}, open(argv[2], 'w', encoding='utf-8'))
    for p in problems:
        print(p)
    print(f"{'Refused' if problems else 'Passed'}: {cmd} {argv[1]}")
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
