"""Assemble and check a reference model's record before it is signed. AI-3.3.1, under
infra/pipeline/model-integrity.yaml.

A reference model is an experiment checkpoint the ML Team promotes as a starting point or
shares beyond the workspace that produced it. The promote job builds its record from the
experiment's MLflow run and the merge request that asked for it, never from what a
researcher types afterward, and refuses to sign when a field is missing. The signature's
annotations carry the record's digest, so verification shows which experiment produced
the checkpoint as well as that it is unchanged.

  record RUN_JSON WEIGHTS_DIR REQUESTED_BY APPROVED_BY OUT
      RUN_JSON is the MLflow run as the tracking API returns it (info, data.tags,
      data.metrics). Writes the record and prints its SHA-256.
  fetch RUN_ID RUN_JSON CHECKPOINT_DIR
      Read the experiment run and its checkpoint artifact from Azure Machine Learning's
      MLflow tracking, on the promote job's runner.
  check RECORD
      Refuse a record with a missing or malformed field, or one approved by its requester.
"""
import hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ['run_id', 'experiment', 'workspace', 'code_revision', 'snapshots', 'base_model', 'metrics',
          'requested_by', 'approved_by', 'weights_sha256', 'files']


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def canonical(rec):
    return json.dumps(rec, sort_keys=True, separators=(',', ':')).encode('utf-8')


def record(run, weights_dir, requested_by, approved_by):
    info, data = run.get('info') or {}, run.get('data') or {}
    tags = {t['key']: t['value'] for t in data.get('tags') or []} if isinstance(data.get('tags'), list) else (data.get('tags') or {})
    metrics = {m['key']: m['value'] for m in data.get('metrics') or []} if isinstance(data.get('metrics'), list) else (data.get('metrics') or {})
    files = {}
    for root, _d, names in os.walk(weights_dir):
        for n in names:
            p = os.path.join(root, n)
            files[os.path.relpath(p, weights_dir).replace(os.sep, '/')] = sha256(p)
    weights = [v for k, v in files.items() if k.endswith('.safetensors')]
    return {
        'run_id': info.get('run_id'),
        'experiment': info.get('experiment_id'),
        'workspace': tags.get('kestrel.workspace'),
        'code_revision': tags.get('mlflow.source.git.commit'),
        'snapshots': [s for s in str(tags.get('kestrel.snapshots', '')).split(',') if s],
        'base_model': tags.get('kestrel.base_model') or 'none, trained from scratch',
        'metrics': metrics,
        'requested_by': requested_by,
        'approved_by': approved_by,
        'weights_sha256': weights[0] if len(weights) == 1 else None,
        'files': dict(sorted(files.items())),
    }


def check(rec):
    out = [f'{k} is missing' for k in FIELDS if rec.get(k) in (None, '', [], {})]
    if rec.get('code_revision') and not re.fullmatch(r'[0-9a-f]{40}', str(rec['code_revision'])):
        out.append('code_revision is not a 40-digit commit')
    if rec.get('requested_by') and rec.get('requested_by') == rec.get('approved_by'):
        out.append('the requester approved their own promotion')
    if not rec.get('weights_sha256') and rec.get('files'):
        out.append('the checkpoint holds no single safetensors weights file')
    for s in rec.get('snapshots') or []:
        if not str(s).startswith('lakefs://'):
            out.append(f'snapshot {s} is not a lakeFS snapshot by commit')
    base = str(rec.get('base_model', ''))
    if base and not base.startswith('none') and '@sha256:' not in base:
        out.append('base_model is not named by digest')
    return out


def fetch(run_id, run_json, checkpoint):
    from mlflow.artifacts import download_artifacts  # in the intake image, not needed to record or check
    from mlflow.tracking import MlflowClient
    r = MlflowClient().get_run(run_id)
    json.dump({'info': {'run_id': r.info.run_id, 'experiment_id': r.info.experiment_id},
               'data': {'tags': dict(r.data.tags), 'metrics': dict(r.data.metrics)}}, open(run_json, 'w', encoding='utf-8'))
    download_artifacts(run_id=run_id, artifact_path=os.path.basename(checkpoint), dst_path=os.path.dirname(os.path.abspath(checkpoint)))


def main(argv):
    if argv[:1] == ['fetch'] and len(argv) == 4:
        fetch(*argv[1:])
        return 0
    if argv[:1] == ['record'] and len(argv) == 6:
        rec = record(json.load(open(argv[1], encoding='utf-8')), argv[2], argv[3], argv[4])
        json.dump(rec, open(argv[5], 'w', encoding='utf-8'), indent=1, sort_keys=True)
        problems = check(rec)
        if not problems:
            print(hashlib.sha256(canonical(rec)).hexdigest())
    elif argv[:1] == ['check'] and len(argv) == 2:
        problems = check(json.load(open(argv[1], encoding='utf-8')))
    else:
        print(__doc__, file=sys.stderr)
        return 2
    if problems:
        print('The reference record is incomplete, so the checkpoint is not signed:', *problems, sep='\n  ', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
