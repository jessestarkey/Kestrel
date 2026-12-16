"""Prove check.py passes the media classes and rejects each broken copy for its own reason.

Each case edits a parsed copy of media.yaml, writes it to a temporary file, and runs the
check on it.
Run from the repository root: python tools/media/test_check.py
"""
import copy, os, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check.py')
BASE = yaml.safe_load(open(os.path.join(HERE, 'media.yaml'), encoding='utf-8'))


def cls(d, i):
    return next(c for c in d['classes'] if c['id'] == i)


CASES = {
    'a class with no accountability record': (lambda d: cls(d, 'government-media').pop('record'), 'missing record'),
    'a marking without CUI': (lambda d: cls(d, 'key-loader').update(marking='KEY MATERIAL, with the identifier'), 'must read CUI'),
    'a reader the system description lacks': (lambda d: cls(d, 'mission-storage-module')['reads_at'].append('Analyst laptop'), 'does not list'),
    'media read on an IT host': (lambda d: cls(d, 'government-media')['reads_at'].append('Backup and archive'), 'an IT component'),
    'key loaders held by one person': (lambda d: cls(d, 'key-loader').update(custodian='A named key custodian'), 'two-person control'),
    'two classes with one ID': (lambda d: d['classes'].append(copy.deepcopy(cls(d, 'key-loader'))), 'needs a unique ID'),
    'removed media cleared rather than purged': (lambda d: d['fixed_media'].update(sanitized_by=['delete']), 'purges or destroys'),
    'removed media left unmarked': (lambda d: d['fixed_media'].update(marking_on_removal='None'), 'is marked CUI on removal'),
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
print(f'The removable media check passes the media classes and rejects all {len(CASES)} broken copies')
