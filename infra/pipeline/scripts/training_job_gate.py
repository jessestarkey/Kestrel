"""Refuse a training job that would run code the pipeline did not scan, or carry a credential.

The training pipeline runs this on every Azure Machine Learning job definition before it
submits one. A job passes only when eight conditions hold:
  (1) Its code directory sits inside the repository and outside the paths SAST skips,
      so every file the job uploads is a file SAST and secret detection read. AI-4.4.1.
  (2) Its command runs a Python module or script from that directory. A command that
      executes a notebook, pipes a download into a shell, or installs a package at run
      time is refused, since that code never passed the scans. AI-4.4.1.
  (3) It authenticates with the compute's managed identity, never a user identity or an
      Azure ML token. AI-4.19.1.
  (4) No environment variable or input value is, or is named like, a credential, since a
      job's definition is stored in the workspace and shown in its logs. AI-4.19.2.
  (5) It runs on the training cluster, in an approved image named by digest, and tells
      the entry point that digest, so every run starts from a fresh container of a known
      image. AI-4.1.1.
  (6) Its command runs through kestrel-train with the signed environment baseline, so
      the node and the environment are checked before the code runs. AI-4.1.2 and
      AI-4.13.2.
  (7) It reads only snapshots, read-only, and writes only under its own run's path, and
      a starting checkpoint is named by digest so the submit job can verify its scan.
      AI-4.2.1 and AI-4.7.2.
  (8) Its entry point is given the repository's approved hyperparameter baseline, so the
      run's values are diffed against it before the command runs. AI-4.18.1.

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
REGISTER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'training.yaml')
ENTRY = re.compile(r'^kestrel-train --baseline \$\{\{inputs\.environment_baseline\}\} (?:--hyperparameters \$\{\{inputs\.hyperparameter_baseline\}\} )?-- ')
HP_ENTRY = '--hyperparameters ${{inputs.hyperparameter_baseline}} -- '
MODEL_REF = re.compile(r'^artifactory\.kestrel\.mil/[\w./-]+@sha256:[0-9a-f]{64}$')


def policy():
    reg = yaml.safe_load(open(REGISTER, encoding='utf-8'))
    return {'cluster': reg['environments']['cluster'], 'images': reg['environments']['images'],
            'snapshots': reg['access']['snapshot_datastores'], 'output': reg['access']['output_datastore'],
            'output_path': reg['access']['output_path'], 'baseline': os.path.basename(reg['reproducibility']['baseline']),
            'hp_baseline': os.path.basename(reg['hyperparameters']['baseline'])}


def excluded_parts(spec):
    return {p.strip().strip('/') for p in (spec or DEFAULT_EXCLUDED).split(',') if p.strip()}


def check_job(repo, job_path, excluded=DEFAULT_EXCLUDED, pol=None):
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

    pol = pol or policy()
    # (5) The cluster and the image.
    if job.get('compute') != f"azureml:{pol['cluster']}":
        problems.append(f"{name}: must run on azureml:{pol['cluster']}, not {job.get('compute')}")
    image = str((job.get('environment') or {}).get('image', '')) if isinstance(job.get('environment'), dict) else ''
    repo_name, _, digest = image.partition('@')
    if repo_name not in pol['images'] or not re.fullmatch(r'sha256:[0-9a-f]{64}', digest):
        problems.append(f'{name}: its environment must be an approved training image by digest, not {image or job.get("environment")}')
    elif (job.get('environment_variables') or {}).get('KESTREL_IMAGE_DIGEST') != image:
        problems.append(f'{name}: KESTREL_IMAGE_DIGEST must name the job\'s image, so the entry point hashes the image that runs')

    # (6) The entry point and the baseline.
    if not ENTRY.match(command.strip()):
        problems.append(f'{name}: command must start with kestrel-train --baseline ${{{{inputs.environment_baseline}}}} --')
    inputs = job.get('inputs') or {}
    base = inputs.get('environment_baseline')
    base_path = base.get('path', '') if isinstance(base, dict) else ''
    full = os.path.realpath(os.path.join(os.path.dirname(job_path), base_path)) if base_path else ''
    if not isinstance(base, dict) or base.get('type') != 'uri_file' or os.path.basename(full) != pol['baseline'] or not os.path.isfile(full) \
            or os.path.relpath(full, repo_real).startswith('..'):
        problems.append(f"{name}: input environment_baseline must be the repository's {pol['baseline']}, as a uri_file")

    # (8) The hyperparameter baseline.
    hp = inputs.get('hyperparameter_baseline')
    hp_path = hp.get('path', '') if isinstance(hp, dict) else ''
    hp_full = os.path.realpath(os.path.join(os.path.dirname(job_path), hp_path)) if hp_path else ''
    if HP_ENTRY not in command or not isinstance(hp, dict) or hp.get('type') != 'uri_file' or os.path.basename(hp_full) != pol['hp_baseline'] \
            or not os.path.isfile(hp_full) or os.path.relpath(hp_full, repo_real).startswith('..'):
        problems.append(f"{name}: kestrel-train must be given --hyperparameters ${{{{inputs.hyperparameter_baseline}}}}, the repository's {pol['hp_baseline']}, as a uri_file")

    # (7) Inputs and outputs.
    for key, value in inputs.items():
        if key in ('environment_baseline', 'hyperparameter_baseline') or not isinstance(value, dict) or value.get('type') not in ('uri_folder', 'uri_file'):
            continue
        path = str(value.get('path', ''))
        m = re.match(r'^azureml://datastores/([\w-]+)/paths/', path)
        if not m or m.group(1) not in pol['snapshots']:
            problems.append(f"{name}: input {key} must be a snapshot in {', '.join(pol['snapshots'])}")
        if value.get('mode', 'ro_mount') not in ('ro_mount', 'download'):
            problems.append(f'{name}: input {key} must be mounted read-only')
    for key, value in (job.get('outputs') or {}).items():
        want = f"azureml://datastores/{pol['output']}/paths/{pol['output_path']}"
        if not isinstance(value, dict) or not str(value.get('path', '')).startswith(want):
            problems.append(f'{name}: output {key} must write under {want}')
    tags = job.get('tags') or {}
    if any(k.startswith('base_model') for k in inputs) and not MODEL_REF.match(str(tags.get('kestrel.base_model', ''))):
        problems.append(f'{name}: a starting checkpoint needs tag kestrel.base_model naming it in Artifactory by digest, so its scan is verified')
    return problems


if __name__ == '__main__':
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    found = check_job(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) == 4 else DEFAULT_EXCLUDED)
    for p in found:
        print(p)
    print(f"{'Refused' if found else 'Passed'}: {sys.argv[2]}")
    sys.exit(1 if found else 0)
