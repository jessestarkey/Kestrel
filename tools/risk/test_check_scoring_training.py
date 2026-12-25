"""Prove check_scoring_training.py rejects broken training records.

Each case edits a copy of scoring-training.yaml. Run from the repository root:
python tools/risk/test_check_scoring_training.py
"""
import copy, os, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = yaml.safe_load(open(os.path.join(HERE, 'scoring-training.yaml'), encoding='utf-8'))
ex = lambda r, ref: next(e for e in r['examples'] if e['ref'] == ref)
CASES = [
    ('the real record passes', None, None),
    ('an example that disagrees with the register fails', 'but the register holds', lambda r: ex(r, 'ACC-2028-003').update(impact=3)),
    ('an acceptance the register lacks fails', 'not in the risk acceptance register', lambda r: ex(r, 'ACC-2028-001').update(ref='ACC-2028-099')),
    ('a score off the scale fails', 'scored 1 to 5', lambda r: ex(r, 'EX-1').update(impact=6)),
    ('no wrong first score to dwell on fails', 'no example records a wrong first score', lambda r: ex(r, 'EX-1').pop('first')),
    ('an example the charter does not show fails', 'does not show it', lambda r: r['examples'].append({'ref': 'EX-2', 'likelihood': 1, 'impact': 1})),
    ('a session another person taught fails', 'must be taught by', lambda r: r['sessions'][0].update(instructor='Marcus Oyelaran')),
    ('an ISSO absent from the last session fails', 'missed Kendra Voss', lambda r: r['sessions'][-1]['attendees'].remove('Kendra Voss')),
    ('a team lead absent from the last session fails', 'missed Data Team lead', lambda r: (r['sessions'][-1]['attendees'].remove('Data Team lead'), r['sessions'][-1].update(misses=[m for m in r['sessions'][-1]['misses'] if m['attendee'] != 'Data Team lead']))),
    ('a recorded miss that matched the example fails', 'that is not a miss', lambda r: r['sessions'][0]['misses'][0].update(gave=[3, 5])),
    ('a miss by someone who did not attend fails', 'that is not a miss', lambda r: r['sessions'][0]['misses'][0].update(attendee='Dana Whitfield')),
    ('a scorer with no training fails', 'had no scoring training', lambda r: r.update(applies_from='2028-01-01')),
    ('no session at all fails', 'no training session', lambda r: r.update(sessions=[])),
]
failed = 0
for name, expect, edit in CASES:
    reg = copy.deepcopy(REG)
    if edit:
        edit(reg)
    fd, path = tempfile.mkstemp(suffix='.yaml')
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        yaml.safe_dump(reg, f, sort_keys=False, allow_unicode=True)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_scoring_training.py'), path], capture_output=True, text=True, encoding='utf-8', errors='replace')
    os.remove(path)
    ok = r.returncode == 0 if expect is None else (r.returncode != 0 and expect in r.stdout)
    failed += not ok
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{failed} of {len(CASES)} cases failed')
print(f'All {len(CASES)} cases behaved as expected')
