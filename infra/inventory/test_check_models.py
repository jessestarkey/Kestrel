"""Prove check_models.py passes the real records and a sound certified version, and rejects
each broken copy. AI-6.7.1 and AI-6.7.2.

Each case changes one thing in a deep copy of applications.yaml, with a sound version
added to the cloud detection model, and must fail for its own reason. Dates come from the
demo clock, so no case goes stale when it moves.
Run from the repository root: python infra/inventory/test_check_models.py
"""
import copy, datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import check_models as cm  # noqa: E402

REG = yaml.safe_load(open(os.path.join(HERE, 'applications.yaml'), encoding='utf-8'))
CLOCK = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
VERSION = {'version': '1.0.0', 'artifact': 'artifactory.kestrel.mil/ml-models/cloud-detection@sha256:' + 'a' * 64,
           'run_id': 'detection-train-0001', 'snapshots': ['b' * 64], 'definition_sha384': 'c' * 96,
           'serving_config': {'kind': 'kserve-inferenceservice', 'path': 'deploy/inferenceservice.yaml', 'sha256': 'd' * 64},
           'environments': ['cloud'], 'use_cases': ['AIUC-002'], 'aircraft': [], 'certification': 'CERT-2029-001', 'card_sha256': 'e' * 64, 'conditions': [],
           'release_score': {'decision': 'promote', 'path': 'full', 'inputs_sha256': 'f' * 64, 'results': {'evasion': [{'item': 'EV-WB-PGD', 'value': 0.04}]}},
           'registered': (CLOCK - dt.timedelta(days=1)).isoformat()}


def sound():
    r = json.loads(json.dumps(REG, default=str))
    r['models']['cloud-detection']['versions'] = [copy.deepcopy(VERSION)]
    r['models']['cloud-detection']['lifecycle'] = 'fielded'
    return r


def v(r):
    return r['models']['cloud-detection']['versions'][0]


CASES = {
    'a team as accountable owner': (lambda r: r['models']['cloud-detection'].update(accountable_owner='ML Team'), 'must name a person'),
    'no accountable owner': (lambda r: r['models']['person-detection'].pop('accountable_owner'), 'must name a person'),
    'one classification only': (lambda r: r['models']['cloud-detection'].pop('classification_inference'), 'classification_inference'),
    'a publisher-held corpus for a model KESTREL trained': (lambda r: r['models']['cloud-detection'].update(classification_corpus='publisher-held'), 'classification_corpus'),
    'a publisher that is not in the catalog': (lambda r: r['models']['cloud-detection'].update(publisher='PyTorch'), 'approved catalog model entry'),
    'a catalog entry that does not name the model': (lambda r: r['models']['foundation'].update(publisher='azure-openai-embedding'), 'approved catalog model entry'),
    'enrichment dated in the future': (lambda r: r['models']['embedding'].update(enriched=(CLOCK + dt.timedelta(days=30)).isoformat()), 'enriched after the clock'),
    'versions missing': (lambda r: r['models']['embedding'].pop('versions'), 'versions must be a list'),
    'a version outside the model registry': (lambda r: v(r).update(artifact='artifactory.kestrel.mil/platform/x@sha256:' + 'a' * 64), 'model registry'),
    'a version with no serving configuration': (lambda r: v(r).pop('serving_config'), 'serving_config'),
    'a version certified for another model\'s use case': (lambda r: v(r).update(use_cases=['AIUC-001']), 'is not a use case'),
    'a cloud version on aircraft': (lambda r: v(r).update(aircraft=['SPARE-01']), 'only an edge version'),
    'a version registered in the future': (lambda r: v(r).update(registered=(CLOCK + dt.timedelta(days=30)).isoformat()), 'registered after the clock'),
    'a version with no accepted card': (lambda r: v(r).pop('card_sha256'), 'accepted model card'),
    'a version the release score did not promote': (lambda r: v(r)['release_score'].update(decision='refer'), 'release score did not promote'),
    'the same version twice': (lambda r: r['models']['cloud-detection']['versions'].append(copy.deepcopy(VERSION)), 'already registered'),
    'a certified model still in development': (lambda r: r['models']['cloud-detection'].update(lifecycle='in development'), 'must be fielded'),
    'a vendor model certified beyond its versions': (lambda r: r['models']['foundation'].update(certified=['AIUC-004']), 'certified must list exactly'),
}

errors = cm.check(REG, CLOCK)
if errors:
    sys.exit('the real records fail: ' + '; '.join(errors))
errors = cm.check(sound(), CLOCK)
if errors:
    sys.exit('a sound certified version fails: ' + '; '.join(errors))
failed = []
for name, (change, want) in CASES.items():
    r = sound()
    change(r)
    got = cm.check(r, CLOCK)
    if not any(want in e for e in got):
        failed.append(name)
        print(f'NOT REJECTED as expected: {name}: {got}')
    else:
        print(f'rejected: {name}')
if failed:
    sys.exit(f'{len(failed)} cases went wrong')
print(f'{len(CASES)} broken model records rejected, and a sound certified version passes')
