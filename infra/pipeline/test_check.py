"""Prove check.py rejects runner settings that break one of its rules.

Each case edits a copy of runners.yaml and runs the check on the copy. The rendered
files are covered separately, since render.py --check fails if they drift.
Run from the repository root: python infra/pipeline/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'runners.yaml'), encoding='utf-8').read()
CASES = {
    'an image from outside Artifactory': ('  image: artifactory.kestrel.mil/platform/build-base:2028.01.1', '  image: docker.io/library/ubuntu:22.04'),
    'any image allowed': ('  allowed_images: [artifactory.kestrel.mil/*]', '  allowed_images: ["*"]'),
    'jobs running as root': ('  run_as_user: 10001', '  run_as_user: 0'),
    'a second protected runner': ('    tags: [mt2]\n    protected: false', '    tags: [mt2]\n    protected: true'),
    'a team runner with the release tag': ('    tags: [ml]\n', '    tags: [ml, release]\n'),
    'a team runner with the landing zone tag': ('    tags: [mt1]\n', '    tags: [mt1, landing-zone]\n'),
    'an unprotected landing zone runner': ('    tags: [landing-zone]\n    protected: true\n', '    tags: [landing-zone]\n    protected: false\n'),
    'a runner with no job limit': ('    tags: [data]\n    protected: false\n    limit: 6', '    tags: [data]\n    protected: false\n    limit: 0'),
    'two runners sharing a namespace': ('  - id: mt2\n', '  - id: mt1\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'runners.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches runners.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken settings passed the check')
print(f'{len(CASES)} broken settings rejected')
