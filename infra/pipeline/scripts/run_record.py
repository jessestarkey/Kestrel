"""Assemble and check each training run's record. AI-3.2.1, under AISP Section 6.

Every field comes from the run itself or from the systems that launched it, never from
what a researcher types afterward. A checkpoint whose record is incomplete is not signed,
so it never reaches the model registry and cannot be promoted.

  metrics RUN_ID OUT
      Read the run's metrics from Azure Machine Learning's MLflow tracking, which every
      job on the training cluster logs to without configuring it, and write them to OUT.
      The value kept for each metric is the last one the run logged.
  assemble SUBMITTED ENVIRONMENT METRICS SNAPSHOTS LOCK WEIGHTS MODEL OUT
      Join the job as Azure Machine Learning accepted it (az ml job create -o json), the
      entry point's environment record, the metrics, the snapshots' provenance entries,
      the lock file at the run's commit, and the weights file into one run record. The hyperparameters are the job's literal
      inputs, which the signed definition fixes, and the identity is the job's creator
      with the GitLab user who started the submit job.
  check RECORD
      Refuse a record that lacks any field in SCHEMA or holds a malformed one. The sign
      job runs it before it admits the weights.

Each command exits 1 and lists the problems it found.
"""
import datetime, hashlib, json, os, re, sys

# The run record's fields. AI-BOM Generation (ai_bom.py) assembles from this record, so its
# required fields are a subset, and check_training.py holds the two together.
SCHEMA = ['run_id', 'experiment', 'code_revision', 'definition_sha384', 'pipeline', 'image', 'environment_sha256',
          'dependency_lock_sha256', 'hyperparameters', 'snapshots', 'base_model', 'approach', 'task', 'metrics',
          'launched_by', 'started', 'ended', 'model', 'hyperparameter_diff']
HEX = {'code_revision': 40, 'definition_sha384': 96, 'environment_sha256': 64, 'dependency_lock_sha256': 64}
IMAGE = re.compile(r'^artifactory\.kestrel\.mil/[a-z0-9._/-]+@sha256:[0-9a-f]{64}$')
BASE = re.compile(r'^(?P<path>artifactory\.kestrel\.mil/[a-z0-9._/-]+)@sha256:(?P<sha>[0-9a-f]{64})$')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def metrics(run_id):
    from mlflow.tracking import MlflowClient  # in the build image, not needed to assemble or check
    return dict(MlflowClient().get_run(run_id).data.metrics)


def assemble(job, env, mets, snaps, lock, weights, model, requester):
    """One record from the job, the entry point's environment record, the metrics, and the snapshots."""
    tags = job.get('tags') or {}
    inputs = job.get('inputs') or {}
    hyper = {k: v for k, v in inputs.items() if not isinstance(v, dict)}
    mounted = sorted(k for k, v in inputs.items() if isinstance(v, dict) and k not in ('environment_baseline',) and not k.startswith('base_model'))
    by_input = {s.get('input'): s for s in snaps}
    snapshots = []
    for k in mounted:
        s = by_input.get(k) or {}
        snapshots.append({'input': k, 'id': s.get('id'), 'content_hash': s.get('content_hash'), 'zone': s.get('zone'),
                          'vendor_terms': s.get('vendor_terms') or []})
    base = BASE.match(str(tags.get('kestrel.base_model', '')))
    created = (job.get('creation_context') or {}).get('created_by')
    return {
        'run_id': job.get('name'),
        'experiment': job.get('experiment_name'),
        'code_revision': tags.get('kestrel.commit'),
        'definition_sha384': tags.get('kestrel.definition_sha384'),
        'pipeline': tags.get('kestrel.pipeline'),
        'image': env.get('image'),
        'environment_sha256': env.get('environment_sha256') if env.get('verified') is True else None,
        'dependency_lock_sha256': sha256(lock),
        'hyperparameters': hyper,
        'snapshots': snapshots,
        'base_model': ({'name': tags.get('kestrel.base_catalog_id') or base.group('path').rsplit('/', 1)[-1],
                        'sha256': base.group('sha'), 'registry_path': base.group('path')} if base else {'name': 'none, trained from scratch', 'sha256': None}),
        'approach': tags.get('kestrel.approach'),
        'task': tags.get('kestrel.task'),
        'metrics': mets,
        'launched_by': {'job_creator': created, 'requested_by': requester} if created and requester else None,
        'started': env.get('started'),
        'ended': env.get('ended'),
        'model': {'name': model, 'sha256': sha256(weights)},
        # AI-4.18.1. The entry point's diff of the values the run used against the
        # pipeline's approved baseline, a first-class field rather than only an alert.
        'hyperparameter_diff': env.get('hyperparameter_diff'),
    }


def check(rec):
    problems = [f'{k} is missing' for k in SCHEMA if rec.get(k) in (None, '', [], {})]
    for k, n in HEX.items():
        if rec.get(k) and not re.fullmatch(rf'[0-9a-f]{{{n}}}', str(rec[k])):
            problems.append(f'{k} is not a {n}-digit hex digest')
    if rec.get('image') and not IMAGE.match(str(rec['image'])):
        problems.append('image is not an Artifactory repository named by digest')
    for s in rec.get('snapshots') or []:
        if not s.get('id') or not re.fullmatch(r'[0-9a-f]{64}', str(s.get('content_hash', ''))) or not s.get('vendor_terms'):
            problems.append(f"snapshot input {s.get('input')} lacks its identifier, content hash, or payload vendor terms")
    b = rec.get('base_model') or {}
    if b.get('sha256') is not None and not re.fullmatch(r'[0-9a-f]{64}', str(b['sha256'])):
        problems.append('base_model names no digest')
    if not re.fullmatch(r'[0-9a-f]{64}', str((rec.get('model') or {}).get('sha256', ''))):
        problems.append('model names no weights digest')
    hd = rec.get('hyperparameter_diff') or {}
    if rec.get('hyperparameter_diff') and (not re.fullmatch(r'[0-9a-f]{64}', str(hd.get('baseline_sha256', ''))) or 'decision' not in hd):
        problems.append('hyperparameter_diff names no approved baseline or decision')
    if hd.get('decision', {}).get('halt'):
        problems.append('the run halted on a hyperparameter change, so its output is not promoted')
    lb = rec.get('launched_by') or {}
    if rec.get('launched_by') and (not lb.get('job_creator') or not lb.get('requested_by')):
        problems.append('launched_by needs both the job creator and the requester')
    try:
        if rec.get('started') and rec.get('ended') and datetime.datetime.fromisoformat(str(rec['ended']).replace('Z', '+00:00')) \
                < datetime.datetime.fromisoformat(str(rec['started']).replace('Z', '+00:00')):
            problems.append('the run ended before it started')
    except ValueError:
        problems.append('started or ended is not an ISO 8601 time')
    return problems


def main(argv):
    cmd = argv[0] if argv else ''
    if cmd == 'metrics' and len(argv) == 3:
        json.dump(metrics(argv[1]), open(argv[2], 'w', encoding='utf-8'), indent=1)
        return 0
    if cmd == 'assemble' and len(argv) == 9:
        load = lambda p: json.load(open(p, encoding='utf-8'))  # noqa: E731
        snaps = load(argv[4])
        rec = assemble(load(argv[1]), load(argv[2]), load(argv[3]), snaps.get('snapshots', snaps) if isinstance(snaps, dict) else snaps,
                       argv[5], argv[6], argv[7], os.environ.get('GITLAB_USER_LOGIN', ''))
        json.dump(rec, open(argv[8], 'w', encoding='utf-8'), indent=1)
        problems = check(rec)
    elif cmd == 'check' and len(argv) == 2:
        problems = check(json.load(open(argv[1], encoding='utf-8')))
    else:
        print(__doc__, file=sys.stderr)
        return 2
    if problems:
        print('The run record is incomplete, so the checkpoint cannot be promoted:', *problems, sep='\n  ', file=sys.stderr)
        return 1
    print('The run record is complete')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
