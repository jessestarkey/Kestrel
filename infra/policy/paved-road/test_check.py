"""Prove check.py rejects a broken paved road catalog or template. AP-2.2.2.

Each case copies the paved road folder, edits one file in the copy, and expects the
check to fail for its own reason.
Run from the repository root: python infra/policy/paved-road/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
ASP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md')
CASES = {
    'a language with no template': ('catalog.yaml', '  - id: rust-service\n    language: Rust\n', '  - id: rust-service\n    language: Rust2\n', 'Rust: the coding standard approves it'),
    'a planned template past its date': ('catalog.yaml', '  - id: go-service\n    language: Go\n    status: planned\n    # Moved from 2028-12-31 at the 2028-Q4 catalog review (AP-2.2.2), since no native\n    # project has started and the toolchain image follows the first one. Moved again from\n    # 2029-06-30 at the 2029-Q2 review, since still no native project has started.\n    # Moved again from 2030-06-30 at the 2030-Q2 review, for the same reason.\n    due: 2030-12-31', '  - id: go-service\n    language: Go\n    status: planned\n    # Moved from 2028-12-31 at the 2028-Q4 catalog review (AP-2.2.2), since no native\n    # project has started and the toolchain image follows the first one. Moved again from\n    # 2029-06-30 at the 2029-Q2 review, since still no native project has started.\n    # Moved again from 2030-06-30 at the 2030-Q2 review, for the same reason.\n    due: 2027-12-31', 'due date has passed'),
    'a library under a refused license': ('catalog.yaml', '{ name: uvicorn, version: 0.34.0, license: BSD-3-Clause,', '{ name: uvicorn, version: 0.34.0, license: AGPL-3.0-only,', 'not one the dependency criteria accept'),
    'a library pinned to a range': ('catalog.yaml', '{ name: pydantic, version: 2.10.4,', '{ name: pydantic, version: ">=2.10",', 'one exact version'),
    'a manifest with an unvetted library': ('python-service/requirements.txt', 'cryptography==44.0.0\n', 'cryptography==44.0.0\nrequests==2.32.3\n', 'but the vetted set is'),
    'a manifest pin that drifted': ('python-service/requirements.txt', 'fastapi==0.115.6', 'fastapi==0.115.0', 'but the vetted set is'),
    'a pipeline without SAST': ('python-service/.gitlab-ci.yml', '      - sast.gitlab-ci.yml\n', '', 'differently from the catalog'),
    'the integrity guard not first': ('python-service/.gitlab-ci.yml', '      - pipeline-integrity.gitlab-ci.yml\n      - sast.gitlab-ci.yml\n', '      - sast.gitlab-ci.yml\n      - pipeline-integrity.gitlab-ci.yml\n', 'integrity guard first'),
    'templates from a branch': ('python-service/.gitlab-ci.yml', '    ref: v1.0.0', '    ref: main', 'one release tag'),
    'authentication not wired in': ('python-service/app/main.py', 'app = FastAPI(dependencies=[Depends(auth.require_token)], ', 'app = FastAPI(', 'authentication default is not wired in'),
    'a token accepted without an expiry': ('python-service/app/platform/auth.py', "'require': ['exp', 'iat', 'aud', 'iss', 'sub']", "'require': ['aud', 'iss', 'sub']", 'token_validation default is not wired in'),
    'a template with no logging default': ('catalog.yaml', '      logging: { file: app/platform/logs.py, has: [class JsonLines, X-Correlation-ID] }\n', '', 'carries no logging default'),
    'an image that builds source packages': ('python-service/Containerfile', ' --only-binary=:all:', '', 'wheels only'),
    'a copied file the program lacks': ('catalog.yaml', '  .gitleaks.toml: infra/gitlab/secret-detection/gitleaks.toml', '  .gitleaks.toml: infra/gitlab/gitleaks.toml', 'does not exist'),
    'a catalog reviewed only yearly': ('catalog.yaml', 'review_cycle: Periodic (Quarterly)', 'review_cycle: Periodic (Annual)', 'reviewed each quarter'),
    'a plan that does not name the template': ('ASP', 'The `python-service` template already', 'The Python template already', 'does not name the python-service template'),
}
failed = []
for name, (rel, old, new, expect) in CASES.items():
    with tempfile.TemporaryDirectory() as tmp:
        copy = os.path.join(tmp, 'paved-road')
        shutil.copytree(HERE, copy, ignore=shutil.ignore_patterns('tmp*', '__pycache__', '.pytest_cache'))
        env = dict(os.environ)
        path = os.path.join(tmp, 'asp.md') if rel == 'ASP' else os.path.join(copy, rel)
        text = open(ASP if rel == 'ASP' else path, encoding='utf-8', newline='').read().replace('\r\n', '\n')
        assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
        open(path, 'w', encoding='utf-8').write(text.replace(old, new))
        if rel == 'ASP':
            env['PAVED_ROAD_ASP'] = path
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), os.path.join(copy, 'catalog.yaml')], capture_output=True, text=True, env=env)
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} broken copies passed the check or failed for another reason')
print(f'{len(CASES)} broken copies rejected, each for its own reason')
