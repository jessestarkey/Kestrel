"""Prove training_definition.py refuses each way a training definition can change outside review.

The test writes a notional repository with two job definitions, builds the manifest a
merge would sign, and expects the untouched checkout to verify. It then changes one
thing at a time, the way a fix made in place would, and expects a refusal. It also checks
the submission override list and the comparison of a definition with the job the
workspace reports.
Run from the repository root: python infra/pipeline/scripts/test_training_definition.py
"""
import copy, os, shutil, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import training_definition as td  # noqa: E402

TRAIN = 'command: python -m detection.train --lr 0.001\ncompute: azureml:gpu-train\nidentity: {type: managed}\nenvironment: azureml:detection-train@sha256:' + 'a' * 64 + '\n'
EVAL = 'command: python -m detection.evaluate\ncompute: azureml:gpu-train\nidentity: {type: managed}\n'


def repo():
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, 'definitions', 'jobs'))
    open(os.path.join(d, 'definitions', 'jobs', 'train.yml'), 'w').write(TRAIN)
    open(os.path.join(d, 'definitions', 'jobs', 'evaluate.yml'), 'w').write(EVAL)
    return d


def edit(rel, text):
    return lambda d: open(os.path.join(d, 'definitions', rel), 'w').write(text)


CASES = {
    'a learning rate changed in place': edit('jobs/train.yml', TRAIN.replace('0.001', '0.1')),
    'a definition removed': lambda d: os.remove(os.path.join(d, 'definitions', 'jobs', 'evaluate.yml')),
    'an unsigned definition added': edit('jobs/extra.yml', EVAL),
}
failed = []
d = repo()
man = td.manifest(os.path.join(d, 'definitions'), 'ml/cloud-detection-training', 'c' * 40)
job = os.path.join(d, 'definitions', 'jobs', 'train.yml')
ok = not td.verify(man, os.path.join(d, 'definitions'), job) and len(man['definitions']) == 2
print(f"{'accepted' if ok else 'REFUSED'}: the merged definitions")
failed += [] if ok else ['the merged definitions']
shutil.rmtree(d)
for label, change in CASES.items():
    d = repo()
    man = td.manifest(os.path.join(d, 'definitions'), 'ml/cloud-detection-training', 'c' * 40)
    change(d)
    found = td.verify(man, os.path.join(d, 'definitions'), os.path.join(d, 'definitions', 'jobs', 'train.yml'))
    print(f"{'refused' if found else 'ACCEPTED'}: {label}")
    failed += [] if found else [label]
    shutil.rmtree(d)

d = repo()
man = td.manifest(os.path.join(d, 'definitions'), 'ml/cloud-detection-training', 'c' * 40)
outside = os.path.join(d, 'other.yml')
open(outside, 'w').write(EVAL)
found = td.verify(man, os.path.join(d, 'definitions'), outside)
print(f"{'refused' if found else 'ACCEPTED'}: a job submitted from outside the signed set")
failed += [] if found else ['a job outside the signed set']
bad = dict(man, algorithm='sha256')
found = td.verify(bad, os.path.join(d, 'definitions'), job)
print(f"{'refused' if found else 'ACCEPTED'}: a manifest on another algorithm")
failed += [] if found else ['another algorithm']
shutil.rmtree(d)

# Submission overrides.
ALLOWED = ['display_name', 'experiment_name', 'tags.kestrel.request']
for label, sets, want in (('display name and request tag', ['display_name=run 12', 'tags.kestrel.request=ML-88'], False),
                          ('a changed data input', ['inputs.snapshot.path=azureml://datastores/raw/paths/'], True),
                          ('a changed command', ['command=python other.py'], True),
                          ('a malformed override', ['display_name'], True)):
    found = td.overrides(ALLOWED, sets)
    ok = bool(found) == want
    print(f"{('refused' if want else 'accepted') if ok else ('ACCEPTED' if want else 'REFUSED')}: {label}")
    failed += [] if ok else [label]

# Definition of record against the job the workspace reports.
import yaml  # noqa: E402
record = yaml.safe_load(TRAIN)
live = dict(record, identity={'type': 'managed'}, status='Completed', code='azureml:/subscriptions/x/codes/1',
            tags={'kestrel.definition_sha384': 'f' * 96})
found = td.compare(record, live)
print(f"{'accepted' if not found else 'REFUSED'}: the job as submitted {found if found else ''}")
failed += ['the job as submitted'] if found else []
for label, change in (('a command edited in the studio', lambda j: j.update(command='python -m detection.train --lr 0.5')),
                      ('another compute', lambda j: j.update(compute='azureml:cpu-shared')),
                      ('an environment swapped', lambda j: j.update(environment='azureml:other:1')),
                      ('a job with no signed digest', lambda j: j.update(tags={}))):
    j = copy.deepcopy(live)
    change(j)
    found = td.compare(record, j)
    print(f"{'refused' if found else 'ACCEPTED'}: {label}")
    failed += [] if found else [label]

if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print('All 15 cases behaved as expected')
