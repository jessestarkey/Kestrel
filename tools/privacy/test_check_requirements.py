"""Prove check_requirements.py accepts the committed requirements and rejects broken copies.

Each case breaks a copy one way. Every case but the digest case re-records the digest
after breaking the copy, so the check must catch the rule itself rather than the stale
digest. Copies are written outside the repository, so a killed run leaves nothing behind.
Run from the repository root: python tools/privacy/test_check_requirements.py
"""
import copy, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_requirements.py')
BASE = yaml.safe_load(open(os.path.join(HERE, 'requirements.yaml'), encoding='utf-8'))
TMP = tempfile.mkdtemp()


def cat(d, cid):
    return next(c for c in d['categories'] if c['id'] == cid)


def req(d, rid):
    return next(r for r in d['requirements'] if r['id'] == rid)


CASES = {
    'a privacy-labeled row declared not personal': lambda d: cat(d, 'mission-collection').update(personal=False),
    'a personal category with no reason': lambda d: cat(d, 'training-text').pop('why_personal'),
    'a row missing from the label set': lambda d: cat(d, 'source-code').update(ccsd_rows=[99]),
    'a PIA collection that does not exist': lambda d: cat(d, 'security-telemetry').update(pia_collection='nothing'),
    'an authority the legal finding does not cover': lambda d: cat(d, 'mission-plans').update(authority='50 U.S.C. 3024'),
    'a technique the AISP does not allow': lambda d: cat(d, 'training-text').update(technique='tokenization'),
    'a technique with no utility floor': lambda d: cat(d, 'devtest-imagery').pop('utility_floor'),
    'differential privacy with no epsilon': lambda d: cat(d, 'training-text').update(technique='differential-privacy', parameters='Noise added'),
    'personal data kept with no requirement': lambda d: cat(d, 'security-telemetry').pop('retained_under'),
    'an approved use case reading nothing': lambda d: [c['use_cases'].remove('AIUC-004') for c in d['categories'] if 'AIUC-004' in c['use_cases']],
    'a personal-data use case on no personal category': lambda d: [c['use_cases'].remove('AIUC-003') for c in d['categories'] if c.get('personal') and 'AIUC-003' in c['use_cases']],
    'a use case missing from the inventory': lambda d: cat(d, 'mission-plans')['use_cases'].append('AIUC-999'),
    'a gap in the numbering': lambda d: req(d, 'PR-10').update(id='PR-11'),
    'a requirement with no verifying outcome': lambda d: req(d, 'PR-2').update(verified_by='ZZ-9.9'),
    'a regime nobody cites': lambda d: d['regimes'].append({'id': 'gdpr', 'name': 'GDPR', 'applies': 'Nothing'}),
    'a vendor category outside the vendor rights regime': lambda d: req(d, 'PR-6')['categories'].remove('devtest-imagery'),
    'no privacy officer among the signatories': lambda d: d['baseline']['signatories'].pop(0),
    'an approval after the demo clock': lambda d: d['baseline'].update(approved='2099-01-01'),
}


def run(data, redigest=True):
    path = os.path.join(TMP, 'requirements.yaml')
    yaml.safe_dump(data, open(path, 'w', encoding='utf-8'), sort_keys=False, allow_unicode=True)
    if redigest:
        d = subprocess.run([sys.executable, CHECK, path, '--digest'], capture_output=True, text=True).stdout.strip()
        data['baseline']['digest'] = d
        yaml.safe_dump(data, open(path, 'w', encoding='utf-8'), sort_keys=False, allow_unicode=True)
    return subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)


try:
    good = run(copy.deepcopy(BASE), redigest=False)
    if good.returncode:
        sys.exit(f'The committed requirements failed the check:\n{good.stdout}')
    print('accepted: the committed requirements')
    failed = []
    for name, fn in CASES.items():
        d = copy.deepcopy(BASE)
        fn(d)
        r = run(d)
        failed += [name] if r.returncode == 0 else []
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    d = copy.deepcopy(BASE)
    req(d, 'PR-4')['text'] = 'The person-detection model needs no recall floor.'
    stale = run(d, redigest=False)
    failed += ['a requirement changed without a new baseline'] if stale.returncode == 0 else []
    print(f"{'rejected' if stale.returncode else 'ACCEPTED'}: a requirement changed without a new baseline")
    if failed:
        sys.exit(f'{len(failed)} broken copies passed the check')
    print(f'{len(CASES) + 1} broken copies rejected')
finally:
    shutil.rmtree(TMP, ignore_errors=True)
