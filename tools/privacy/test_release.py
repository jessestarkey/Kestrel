"""Prove release.py's check and gate accept sound inputs and reject broken ones. DA-1.7.1.

The check runs on the committed tiers and on broken copies of them. The gate runs on a
sample release of processed detections, which must pass, and on broken copies of it.
The sample's re-identification test is written under a temporary root, outside the
repository, so a killed run leaves nothing behind.
Run from the repository root: python tools/privacy/test_release.py
"""
import copy, os, shutil, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import release  # noqa: E402

REL = yaml.safe_load(open(os.path.join(HERE, 'release.yaml'), encoding='utf-8'))
CATS = {c['id']: c for c in release.load('tools', 'privacy', 'requirements.yaml')['categories']}
LABELS = release.load('infra', 'catalog', 'labels.yaml')['rows']


def tier(d, row):
    return next(t for t in d['tiers'] if t['row'] == row)


CHECK_CASES = {
    'a row with no tier': lambda d: d['tiers'].remove(tier(d, 18)),
    'a row with two tiers': lambda d: d['tiers'].append(copy.deepcopy(tier(d, 5))),
    'an unreleasable row with no reason': lambda d: tier(d, 6).pop('reason'),
    'a releasable row with no technique': lambda d: tier(d, 2).update(techniques=[]),
    'a category that does not exist': lambda d: tier(d, 7)['techniques'][0].update(as_category='nothing'),
    'a category with no technique': lambda d: tier(d, 3)['techniques'][0].update(as_category='finished-reports'),
    'a technique with no utility floor': lambda d: tier(d, 2)['techniques'][0].pop('utility_floor'),
    'a technique the program does not allow': lambda d: tier(d, 16)['techniques'][1].update(technique='tokenization'),
    'a privacy row with no approved technique for people': lambda d: tier(d, 1)['techniques'].pop(0),
    'a recorded release that fails the gate': lambda d: d['releases'].append({'id': 'REL-2029-001', 'rows': [6]}),
}

SAMPLE = {
    'id': 'REL-2029-001', 'dataset': 'Processed vehicle detections from one quarter', 'recipient': 'A partner research laboratory',
    'rows': [2],
    'applied': [{'row': 2, 'applies_to': 'Detections', 'technique': 'removal-masking'},
                {'row': 2, 'applies_to': 'Detection coordinates', 'technique': 'generalization'}],
    'basis': 'Person detections are removed and positions generalized, so no record describes a person',
    'reid_test': 'evidence/DA/DA-1/DA-1.7/DA-1.7.2/REL-2029-001.md', 'provenance': 'verified',
    'approvals': [{'role': 'Privacy officer', 'by': 'Mei Hartigan', 'date': '2029-03-01'},
                  {'role': 'Foreign disclosure officer', 'by': 'Victor Alvarado', 'date': '2029-03-02'}],
    'released': '2029-03-03',
}
GATE_CASES = {
    'a row that is never released': lambda m: m.update(rows=[2, 13]),
    'a technique left out': lambda m: m['applied'].pop(1),
    'no basis for disclosure': lambda m: m.pop('basis'),
    'no re-identification test': lambda m: m.update(reid_test='evidence/DA/DA-1/DA-1.7/DA-1.7.2/missing.md'),
    'unverified provenance': lambda m: m.update(provenance='unverified'),
    'no foreign disclosure approval': lambda m: m['approvals'].pop(1),
    'an approval after release': lambda m: m['approvals'][0].update(date='2029-03-04'),
}

tmp = tempfile.mkdtemp()
try:
    os.makedirs(os.path.join(tmp, 'evidence', 'DA', 'DA-1', 'DA-1.7', 'DA-1.7.2'))
    open(os.path.join(tmp, 'evidence', 'DA', 'DA-1', 'DA-1.7', 'DA-1.7.2', 'REL-2029-001.md'), 'w').write('# Sample test\n')
    failed = []
    if release.check(REL, LABELS, CATS):
        sys.exit('The committed tiers failed the check')
    print('accepted: the committed tiers')
    for name, fn in CHECK_CASES.items():
        d = copy.deepcopy(REL)
        fn(d)
        bad = bool(release.check(d, LABELS, CATS))
        failed += [] if bad else [name]
        print(f"{'rejected' if bad else 'ACCEPTED'}: {name}")
    release.ROOT = tmp
    if release.gate(SAMPLE, REL, CATS):
        sys.exit(f'The sound sample release was refused: {release.gate(SAMPLE, REL, CATS)}')
    print('allowed: the sample release')
    for name, fn in GATE_CASES.items():
        m = copy.deepcopy(SAMPLE)
        fn(m)
        bad = bool(release.gate(m, REL, CATS))
        failed += [] if bad else [name]
        print(f"{'refused' if bad else 'ALLOWED'}: {name}")
    if failed:
        sys.exit(f'{len(failed)} broken inputs passed')
    print(f'{len(CHECK_CASES)} broken tier sets rejected and {len(GATE_CASES)} broken releases refused')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
