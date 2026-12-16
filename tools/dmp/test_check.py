"""Prove check.py passes the schedule and rejects each broken copy for its own reason.

Each case edits a parsed copy of dmp.yaml, writes it to a temporary file, and runs the
check on it.
Run from the repository root: python tools/dmp/test_check.py
"""
import copy, os, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check.py')
BASE = yaml.safe_load(open(os.path.join(HERE, 'dmp.yaml'), encoding='utf-8'))


def row(d, n):
    return next(e for e in d['retention'] if e['row'] == n)


def cls(d, n, i=0):
    return row(d, n)['classes'][i]


CASES = {
    'a missing information type': (lambda d: d['retention'].remove(row(d, 16)), 'the CCSD lists'),
    'a name the CCSD does not use': (lambda d: row(d, 2).update(name='Detections'), 'and the CCSD calls it'),
    'a class with no method': (lambda d: cls(d, 5).update(method='shred'), 'is not a listed disposition method'),
    'a GRS item with the wrong authority': (lambda d: cls(d, 15)['source'].update(daa='DAA-GRS-2013-0006-0003'), 'carries DAA-GRS-2013-0006-0004'),
    'a retention shorter than GRS 3.2 item 031': (lambda d: cls(d, 15).update(retain='3 years after the account is removed'), 'requires a retention of'),
    'a retention shorter than GRS 3.2 item 036': (lambda d: cls(d, 14).update(retain='12 months'), 'requires a retention of'),
    'a GRS item the schedule has not checked': (lambda d: cls(d, 9)['source'].update(item='GRS 5.2 item 020'), 'is not a GRS item this schedule has checked'),
    'a plan with no wiki page': (lambda d: cls(d, 17)['source'].update(plan='Backup Plan Section 4'), 'which has no wiki page'),
    'a component item with no name': (lambda d: cls(d, 1)['source'].pop('item'), 'names its item or why'),
    'an unknown source kind': (lambda d: cls(d, 2)['source'].update(kind='habit'), 'its source must be one of'),
    'personal information without the privacy officer': (lambda d: row(d, 18).update(approved_by=['IT Operations lead']), 'so the privacy officer approves'),
    'a personal information type with no minimization rule': (lambda d: d['minimization'].pop(2), 'row 15: holds personal information'),
    'no rule for training data': (lambda d: d['minimization'].pop(1), 'no minimization rule covers training'),
    'a sanitization method outside SP 800-88': (lambda d: d['methods'][1].update(sp800_88='degauss'), 'sp800_88 must be'),
}


def run(d):
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8') as f:
        yaml.safe_dump(d, f, sort_keys=False, allow_unicode=True)
    try:
        return subprocess.run([sys.executable, CHECK, f.name], capture_output=True, text=True)
    finally:
        os.unlink(f.name)


ok = run(copy.deepcopy(BASE))
assert ok.returncode == 0, ok.stdout + ok.stderr
failed = []
for name, (edit, expect) in CASES.items():
    d = copy.deepcopy(BASE)
    edit(d)
    r = run(d)
    if r.returncode == 0 or expect not in r.stdout:
        failed.append(f'{name}: expected a failure naming "{expect}", got {r.returncode}: {r.stdout.strip()[:300]}')
if failed:
    sys.exit('\n'.join(failed))
print(f'The retention schedule check passes the schedule and rejects all {len(CASES)} broken copies')
