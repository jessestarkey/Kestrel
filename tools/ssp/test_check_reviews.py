"""Prove check_reviews.py rejects a broken SSP review record.

Each case edits a copy of reviews.yaml. Dates count back from the demo clock.
Run from the repository root: python tools/ssp/test_check_reviews.py
"""
import copy, datetime, json, os, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLOCK = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
REG = yaml.safe_load(open(os.path.join(HERE, 'reviews.yaml'), encoding='utf-8'))
ago = lambda n: (CLOCK - datetime.timedelta(days=n)).isoformat()
ch = lambda r, i=0: r['reviews'][-1]['changes'][i]
CASES = [
    ('the real record passes', None, None),
    ('a change declined with its reason passes', None, lambda r: ch(r).update(status='declined', reason='The categorization record already carries both')),
    ('a stale review fails', 'is not within', lambda r: r['reviews'][-1].update(date=ago(400))),
    ('a review after the clock fails', 'is not within', lambda r: r['reviews'][-1].update(date=ago(-5))),
    ('a review by someone else fails', "must be the ISSM's", lambda r: r['reviews'][-1].update(by='Jordan Ellery, PMO ISSE')),
    ('a version the history lacks fails', 'does not hold', lambda r: r['reviews'][-1].update(ssp_version='9.9')),
    ('no result recorded fails', 'scope and result', lambda r: r['reviews'][-1].pop('result')),
    ('a change with no proposal fails', 'needs where', lambda r: ch(r).pop('proposal')),
    ('a change naming a missing file fails', 'does not exist', lambda r: ch(r).update(file='tools/ssp/nowhere.md')),
    ('an unknown status fails', 'status must be', lambda r: ch(r).update(status='pending')),
    ('a made change with no version fails', 'names no later SSP version', lambda r: ch(r).update(status='made')),
    ('a declined change with no reason fails', 'declined without a reason', lambda r: ch(r).update(status='declined')),
    ('two changes sharing an id fail', 'share the id', lambda r: ch(r, 1).update(id=ch(r)['id'])),
    ('a cadence over a year fails', 'at least each year', lambda r: r.update(cadence_days=730)),
]
failed = 0
for name, expect, edit in CASES:
    reg = copy.deepcopy(REG)
    if edit:
        edit(reg)
    fd, path = tempfile.mkstemp(suffix='.yaml')
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        yaml.safe_dump(reg, f, sort_keys=False, allow_unicode=True)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_reviews.py'), path], capture_output=True, text=True, encoding='utf-8', errors='replace')
    os.remove(path)
    ok = r.returncode == 0 if expect is None else (r.returncode != 0 and expect in r.stdout)
    failed += not ok
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{failed} of {len(CASES)} cases failed')
print(f'All {len(CASES)} cases behaved as expected')
