"""Refuse an evaluation job that would leave its environment. AI-7.3.1 and AI-7.3.2.

An evaluation job passes the training job gate's checks (training_job_gate.py) with the
evaluation environment's values from infra/pipeline/retraining.yaml in place of the
training cluster's: it runs on the evaluation cluster, from the training image by digest,
through kestrel-train, which refuses a used node and wipes scratch storage at the end. It
reads only the evaluation partitions, so a job that mounts a training snapshot is refused,
and it writes only under its own path in the results datastore. Two further rules apply:
  (1) No output is a model. An evaluation produces metrics and a report, never weights.
  (2) The candidate is named by digest in the kestrel.candidate tag, so the result is
      bound to the artifact that was evaluated.

Usage: python evaluation_gate.py REPO JOB.yml
"""
import os, re, sys
import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import training_job_gate as gate  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_OUTPUTS = {'mlflow_model', 'custom_model', 'triton_model'}


def policy():
    pol = gate.policy()
    ev = yaml.safe_load(open(os.path.join(HERE, 'retraining.yaml'), encoding='utf-8'))['evaluation']
    pol.update({'cluster': ev['cluster'], 'images': ev['images'], 'snapshots': [p['datastore'] for p in ev['partitions']],
                'output': ev['output_datastore'], 'output_path': ev['output_path']})
    return pol


def check(repo, job_path, pol=None):
    problems = gate.check_job(repo, job_path, pol=pol or policy())
    job = yaml.safe_load(open(job_path, encoding='utf-8')) or {}
    name = os.path.relpath(job_path, repo)
    for key, value in (job.get('outputs') or {}).items():
        if isinstance(value, dict) and value.get('type') in MODEL_OUTPUTS:
            problems.append(f'{name}: output {key} is a model, and an evaluation writes only metrics and its report')
    if not gate.MODEL_REF.match(str((job.get('tags') or {}).get('kestrel.candidate', ''))):
        problems.append(f'{name}: tag kestrel.candidate must name the candidate in Artifactory by digest')
    return problems


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    found = check(sys.argv[1], sys.argv[2])
    for p in found:
        print(p)
    print(f"{'Refused' if found else 'Passed'}: {sys.argv[2]}")
    sys.exit(1 if found else 0)
