"""Prove training.py passes the committed file and rejects broken copies, and that its
apply step transforms each kind of record and refuses what the baseline does not allow.
AI-2.3.1 and AI-2.3.2.

Every case works on an in-memory copy, so a killed run leaves nothing behind. Dates come
from tools/clock.json. Presidio is replaced with a stand-in, since the apply logic, not
Presidio, is under test.
Run from the repository root: python tools/privacy/test_training.py
"""
import copy, datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import training as t  # noqa: E402

TR = t.load('tools', 'privacy', 'training.yaml')
REQ = t.load('tools', 'privacy', 'requirements.yaml')
STORAGE = t.load('infra', 'storage', 'baselines.yaml')
BUNDLES = {b['id'] for b in t.load('infra', 'identity', 'entitlements.yaml')['bundles']}
CLOCK = datetime.date.fromisoformat(json.load(open(os.path.join(t.ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
failed = []


def expect(label, ok, detail=''):
    print(f"{'passed' if ok else 'FAILED'}: {label} {'' if ok else detail}")
    if not ok:
        failed.append(label)


def kind(d, k):
    return next(x for x in d['tr']['kinds'] if x['kind'] == k)


def ml_zone(d):
    return next(z for z in d['storage']['on_premises_storage']['zones'] if z['bucket'] == 'kestrel-ml-training')


def run(d):
    return t.check(d['tr'], d['req'], d['storage'], BUNDLES, CLOCK)


REAL = {'tr': TR, 'req': REQ, 'storage': STORAGE}
found = run(REAL)
expect('the committed file', not found, found)
CASES = {
    'a stale baseline version': (lambda d: d['tr'].update(baseline_version='0.9'), '(1)'),
    'text masked by the wrong method': (lambda d: kind(d, 'annotation-text').update(applied_by='person-review'), '(1)'),
    'a kind on a category the baseline lacks': (lambda d: kind(d, 'imagery').update(category='satellite-imagery'), '(1)'),
    'people kept under no requirement': (lambda d: d['tr']['person_tasks'][0].update(retained_under='PR-99'), '(2)'),
    'a residual with no acceptance request': (lambda d: d['tr']['residuals'][0].pop('acceptance_request'), '(3)'),
    'the ML Team reaching the raw prefix': (lambda d: ml_zone(d)['grants'].append({'principal': 'ml-training', 'access': 'read'}), '(4)'),
    'a writing service on the raw prefix': (lambda d: d['tr']['raw_access']['services'].append('data-team'), '(4)'),
    'no raw grant for the reviewers': (lambda d: ml_zone(d)['grants'].__setitem__(slice(None), [g for g in ml_zone(d)['grants'] if g['principal'] != 'training-raw']), '(4)'),
    'more reviewers than the ceiling': (lambda d: d['tr']['raw_access']['members'].extend({'name': f'R{i}', 'need': 'x'} for i in range(5)), '(5)'),
    'a reviewer with no need': (lambda d: d['tr']['raw_access']['members'][0].pop('need'), '(5)'),
    'a bundle the catalog lacks': (lambda d: d['tr']['raw_access'].update(requires_bundle='raw-viewer'), '(5)'),
    'an annual re-attestation': (lambda d: d['tr']['raw_access']['attestation'].update(cadence='Periodic (Annual)'), '(5)'),
    'an attestation after the clock': (lambda d: d['tr']['raw_access']['attestation']['records'].append({'date': (CLOCK + datetime.timedelta(days=2)).isoformat(), 'by': 'Data Team lead'}), 'after the clock'),
    'a re-attestation overdue': (lambda d: d['tr']['raw_access']['attestation']['records'].append({'date': (CLOCK - datetime.timedelta(days=120)).isoformat(), 'by': 'Data Team lead'}), 'last quarter'),
}
for label, (change, want) in CASES.items():
    d = copy.deepcopy(REAL)
    change(d)
    found = run(d)
    expect(f'rejects {label}', any(want in e for e in found), found[:3])

# The apply step.
masked = lambda text: text.replace('Sgt Hale', '<PERSON>')  # noqa: E731
manifest = {'dataset': 'DS-1', 'task': 'vehicle-detection', 'records': [
    {'record': 'r1', 'kind': 'annotation-text', 'text': 'Vehicle flagged by Sgt Hale'},
    {'record': 'r2', 'kind': 'imagery', 'review': {'by': 'Elena Vasquez', 'technique': 'blur', 'date': '2099-01-02'}},
    {'record': 'r3', 'kind': 'rf-capture'},
]}
out, refused = t.apply(manifest, TR, REQ, masked)
expect('a clean manifest is transformed with nothing refused', not refused and len(out) == 3, refused)
expect('free text is masked before release', out[0]['text'] == 'Vehicle flagged by <PERSON>' and out[0]['privacy'].startswith('removal-masking'))
expect('a reviewed image records the reviewer and the technique', 'blur by Elena Vasquez' in out[1]['privacy'])
expect('each note names the baseline version', all(f"baseline {REQ['baseline']['version']}" in o['privacy'] for o in out))
APPLY_CASES = {
    'an image with no person review': lambda m: m['records'][1].pop('review'),
    'a review with a technique the baseline lacks': lambda m: m['records'][1]['review'].update(technique='pixelate'),
    'a record of an unknown kind': lambda m: m['records'][2].update(kind='audio'),
}
for label, change in APPLY_CASES.items():
    m = copy.deepcopy(manifest)
    change(m)
    expect(f'refuses {label}', t.apply(m, TR, REQ, masked)[1] != [])
m = copy.deepcopy(manifest)
m['task'] = 'person-detection'
m['records'][1].pop('review')
out, refused = t.apply(m, TR, REQ, masked)
expect('the person-detection task keeps people under PR-2', not refused and 'PR-2' in out[1]['privacy'])

if failed:
    sys.exit(f'{len(failed)} training privacy cases failed')
print('every broken copy was rejected and each record kind was handled as the baseline sets')
