"""Sign-side manifest and run-side checks for training pipeline definitions. AI-4.12.1 and AI-4.12.2.

A training definition is every Azure Machine Learning job or pipeline file a repository
submits, under its definitions directory. It decides which data, environment, and
hyperparameters a model sees, so the orchestrator runs only what was merged.

  manifest DIR PROJECT SHA OUT
      On the default branch after a merge, write the SHA-384 digest of every definition
      under DIR, with the project and commit. The pipeline signs the manifest with Cosign
      through Key Vault, using the dev/test signing key Training Artifact Signing uses.
  verify MANIFEST DIR JOB
      Before submission, after Cosign has verified the manifest's signature, confirm
      every definition under DIR matches it, nothing was added or removed, and JOB is
      one of them. Print JOB's digest, which the submission tags the job with.
  overrides ALLOWED SET...
      Refuse any submission-time --set path outside the allowed list in
      infra/pipeline/training.yaml, so a run cannot change its data or code at submission.
  compare DEFINITION LIVE
      Compare the definition of record with the job Azure Machine Learning reports
      (az ml job show -o json), field by field, and list each difference. The hourly drift
      job runs it on every job the workspace started, so an edit made in the studio or
      through the API, after submission, is caught.

Each command exits 1 and lists the problems it found.
"""
import hashlib, json, os, sys
import yaml

# A definition is a job or pipeline file, or the environment baseline a job's entry point
# verifies against (AI-4.13.2), so the signed manifest covers the baseline too.
DEFINITION_SUFFIXES = ('.yml', '.yaml', '.json')
# The fields that decide what a run does. Azure ML adds its own fields to a job it
# reports, such as status and its uploaded code asset, which are not compared.
COMPARED = ['command', 'environment', 'compute', 'identity', 'inputs', 'outputs', 'environment_variables',
            'distribution', 'resources', 'limits', 'jobs', 'settings', 'type']


def digest(path):
    h = hashlib.sha384()
    with open(path, 'rb') as f:
        h.update(f.read())
    return h.hexdigest()


def definitions(root):
    found = {}
    for dirpath, _, files in os.walk(root):
        for f in files:
            p = os.path.join(dirpath, f)
            if f.endswith(DEFINITION_SUFFIXES):
                found[os.path.relpath(p, root).replace(os.sep, '/')] = p
    return found


def manifest(root, project, sha):
    return {'project': project, 'commit': sha, 'algorithm': 'sha384',
            'definitions': {rel: digest(p) for rel, p in sorted(definitions(root).items())}}


def verify(man, root, job):
    problems = []
    if man.get('algorithm') != 'sha384':
        problems.append('the manifest does not use SHA-384')
    signed = man.get('definitions') or {}
    present = definitions(root)
    for rel in sorted(set(signed) - set(present)):
        problems.append(f'{rel}: signed, but missing from the checkout')
    for rel in sorted(set(present) - set(signed)):
        problems.append(f'{rel}: not in the signed manifest')
    for rel in sorted(set(signed) & set(present)):
        if os.path.islink(present[rel]):
            problems.append(f'{rel}: is a link')
        elif digest(present[rel]) != signed[rel]:
            problems.append(f'{rel}: differs from the signed version')
    job_rel = os.path.relpath(job, root).replace(os.sep, '/')
    if job_rel not in signed:
        problems.append(f'{job_rel}: the job to submit is not a signed definition')
    return problems


def overrides(allowed, sets):
    problems = []
    for s in sets:
        path = s.split('=', 1)[0].strip()
        if '=' not in s:
            problems.append(f'{s}: not a path=value override')
        elif path not in allowed:
            problems.append(f'{path}: may not be overridden at submission')
    return problems


def compare(definition, live):
    problems = []
    for field in COMPARED:
        want, got = definition.get(field), live.get(field)
        if field == 'identity' and want and got:
            want, got = (want or {}).get('type'), (got or {}).get('type')
        if want != got and not (want is None and got in ({}, [], None)):
            problems.append(f'{field}: the definition of record says {json.dumps(want, sort_keys=True)}, the workspace ran {json.dumps(got, sort_keys=True)}')
    tags = live.get('tags') or {}
    if not tags.get('kestrel.definition_sha384'):
        problems.append('the job carries no signed definition digest, so it was not submitted by the pipeline')
    return problems


def main(argv):
    cmd = argv[0] if argv else ''
    if cmd == 'manifest' and len(argv) == 5:
        json.dump(manifest(argv[1], argv[2], argv[3]), open(argv[4], 'w', encoding='utf-8'), indent=2, sort_keys=True)
        return []
    if cmd == 'verify' and len(argv) == 4:
        problems = verify(json.load(open(argv[1], encoding='utf-8')), argv[2], argv[3])
        if not problems:
            print(digest(argv[3]))
        return problems
    if cmd == 'overrides' and len(argv) >= 2:
        return overrides([a.strip() for a in argv[1].split(',') if a.strip()], argv[2:])
    if cmd == 'compare' and len(argv) == 3:
        return compare(yaml.safe_load(open(argv[1], encoding='utf-8')), json.load(open(argv[2], encoding='utf-8')))
    sys.exit(__doc__)


if __name__ == '__main__':
    found = main(sys.argv[1:])
    for p in found:
        print(p, file=sys.stderr)
    sys.exit(1 if found else 0)
