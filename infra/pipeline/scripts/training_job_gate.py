"""Refuse a training job that would run code the pipeline did not scan, or carry a credential.

The training pipeline runs this on every Azure Machine Learning job definition before it
submits one. A job passes only when four conditions hold:
  (1) Its code directory sits inside the repository and outside the paths SAST skips,
      so every file the job uploads is a file SAST and secret detection read. AI-4.4.1.
  (2) Its command runs a Python module or script from that directory. A command that
      executes a notebook, pipes a download into a shell, or installs a package at run
      time is refused, since that code never passed the scans. AI-4.4.1.
  (3) It authenticates with the compute's managed identity, never a user identity or an
      Azure ML token. AI-4.19.1.
  (4) No environment variable or input value is, or is named like, a credential, since a
      job's definition is stored in the workspace and shown in its logs. AI-4.19.2.

Usage: python training_job_gate.py REPO JOB.yml [EXCLUDED_PATHS]
EXCLUDED_PATHS is SAST_EXCLUDED_PATHS, comma-separated. Exits 1 and lists each problem.
"""
import os, re, sys
import yaml

DEFAULT_EXCLUDED = 'spec, test, tests, tmp'
UNSCANNED_COMMANDS = [
    (re.compile(r'\.ipynb\b|\bpapermill\b|\bnbconvert\b'), 'executes a notebook'),
    (re.compile(r'\b(curl|wget)\b[^|]*\|\s*(ba|z)?sh\b'), 'pipes a download into a shell'),
    (re.compile(r'\b(pip|pip3|conda|mamba|uv)\s+(install|add)\b'), 'installs a package at run time'),
]
SECRET_NAME = re.compile(r'(?i)(secret|passw|token|api[_-]?key|access[_-]?key|account[_-]?key|sas|connection[_-]?string|credential)')
SECRET_VALUE = re.compile(r'(?i)(AccountKey=|SharedAccessSignature=|\bsig=[A-Za-z0-9%]{20,}|\bglpat-|\bhf_[A-Za-z0-9]{30,}|eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.)')
ALLOWED_IDENTITIES = {'managed', 'managed_identity'}


def excluded_parts(spec):
    return {p.strip().strip('/') for p in (spec or DEFAULT_EXCLUDED).split(',') if p.strip()}


def check_job(repo, job_path, excluded=DEFAULT_EXCLUDED):
    problems = []
    job = yaml.safe_load(open(job_path, encoding='utf-8')) or {}
    name = os.path.relpath(job_path, repo)
    repo_real = os.path.realpath(repo)
    skip = excluded_parts(excluded)

    # (1) The code directory.
    code = job.get('code')
    if not code:
        problems.append(f'{name}: names no code directory, so the gate cannot tell what it uploads')
    else:
        code_dir = os.path.realpath(os.path.join(os.path.dirname(job_path), code))
        rel = os.path.relpath(code_dir, repo_real)
        if rel == '..' or rel.startswith('..' + os.sep) or os.path.isabs(rel):
            problems.append(f'{name}: code directory {code} is outside the repository')
        elif not os.path.isdir(code_dir):
            problems.append(f'{name}: code directory {code} does not exist')
        else:
            parts = set(rel.replace('\\', '/').split('/'))
            if parts & skip:
                problems.append(f'{name}: code directory {code} is under a path SAST skips ({", ".join(sorted(parts & skip))})')
            for dirpath, dirs, files in os.walk(code_dir):
                inner = set(os.path.relpath(dirpath, repo_real).replace('\\', '/').split('/'))
                hidden = inner & skip
                if hidden and not (parts & skip):
                    problems.append(f'{name}: uploads {os.path.relpath(dirpath, repo_real)}, which SAST skips')
                    dirs[:] = []
                for f in files:
                    if os.path.islink(os.path.join(dirpath, f)):
                        problems.append(f'{name}: uploads a link, {os.path.relpath(os.path.join(dirpath, f), repo_real)}, which the scans do not follow')

    # (2) The command.
    command = str(job.get('command', ''))
    if not command.strip():
        problems.append(f'{name}: has no command')
    elif not re.search(r'\bpython3?\s+(-m\s+[\w.]+|[\w./-]+\.py)\b', command):
        problems.append(f'{name}: command does not run a Python module or script from the code directory')
    for pattern, why in UNSCANNED_COMMANDS:
        if pattern.search(command):
            problems.append(f'{name}: command {why}')

    # (3) The identity.
    identity = (job.get('identity') or {}).get('type')
    if identity not in ALLOWED_IDENTITIES:
        problems.append(f"{name}: identity is {identity or 'unset'}, and a training job must use the compute's managed identity")

    # (4) Credentials in the definition.
    for key, value in (job.get('environment_variables') or {}).items():
        if SECRET_NAME.search(str(key)):
            problems.append(f'{name}: environment variable {key} is named like a credential')
        if SECRET_VALUE.search(str(value)):
            problems.append(f'{name}: environment variable {key} holds what looks like a credential')
    for key, value in (job.get('inputs') or {}).items():
        text = value if isinstance(value, str) else str((value or {}).get('path', '') if isinstance(value, dict) else value)
        if SECRET_VALUE.search(text):
            problems.append(f'{name}: input {key} holds what looks like a credential')
    return problems


if __name__ == '__main__':
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    found = check_job(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) == 4 else DEFAULT_EXCLUDED)
    for p in found:
        print(p)
    print(f"{'Refused' if found else 'Passed'}: {sys.argv[2]}")
    sys.exit(1 if found else 0)
