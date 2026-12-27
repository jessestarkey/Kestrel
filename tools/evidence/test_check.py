"""Prove check.py rejects evidence that has drifted from the board, the SADD, or the retention schedule.

Each case edits a copy of the evidence records or the schedule and expects the check to fail.
Run from the repository root: python tools/evidence/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SCHEDULE = os.path.join(ROOT, 'infra', 'policy', 'evidence-retention.yaml')


def edit(path, old, new):
    text = open(path, encoding='utf-8').read()
    assert text.count(old) == 1, f'{path}: the case no longer matches'
    open(path, 'w', encoding='utf-8').write(text.replace(old, new))


def nest(a):
    fa, rest = a.split('-', 1)
    n = rest.split('.')
    return f'{fa}/{fa}-{n[0]}/{fa}-{n[0]}.{n[1]}/{a}'


def record(a):
    return os.path.join('{ev}', nest(a), 'README.md')


CASES = {
    'a Done activity with no record': [('rm', '{ev}/' + nest('DI-7.1.3'))],
    'a record for no activity': [('mkdir', '{ev}/' + nest('XX-9.9.9'))],
    'an activity folder left flat at the top': [('mv', '{ev}/' + nest('DI-7.1.3'), '{ev}/DI-7.1.3')],
    'an activity folder under the wrong outcome': [('mv', '{ev}/' + nest('DI-7.1.3'), '{ev}/DI/DI-7/DI-7.2/DI-7.1.3')],
    'a file at the capability level': [('touch', '{ev}/DI/DI-7/notes.md')],
    'a record whose status disagrees with the board': [(record('DI-7.1.3'), '| Status | Done |', '| Status | In Progress |')],
    'a record dated after the demo clock': [(record('DI-7.1.3'), '| As of | 2027-11-29,', '| As of | 2099-01-01,')],
    'a record linking the wrong issue': [(record('DI-7.1.3'), 'issues/320)', 'issues/321)')],
    'a control the outcome does not claim': [(record('DE-2.6.1'), '| Controls supported | AU-12 (partial) |', '| Controls supported | AU-12 (partial), SI-10 (partial) |')],
    'a held control on a record the SCTM does not name for it': [(record('NE-2.8.3'), '| Controls supported | SC-5(3) (partial), SC-40 (partial) |', '| Controls supported | SC-5(3) (partial), SC-40 (partial), AC-18(1) (partial) |')],
    'a cycle record for no closed cycle': [('mv', '{ev}/' + nest('GV-1.5.3') + '/2027-11.md', '{ev}/' + nest('GV-1.5.3') + '/2099-01.md')],
    'a floor shorter than the longest period': [('{sc}', 'floor_days: 1095', 'floor_days: 365')],
    'a class with no disposition authority': [('{sc}', ', DAA-GRS-2013-0006-0002', '')],
    'a floor the repository does not lock': [('{sc}', 'floor_days: 1095', 'floor_days: 1460'), ('{sc}', 'years_after_event: 3', 'years_after_event: 4')],
}
failed = []
for name, steps in CASES.items():
    tmp = tempfile.mkdtemp(dir=HERE)
    ev, sc = os.path.join(tmp, 'evidence'), os.path.join(tmp, 'retention.yaml')
    shutil.copytree(os.path.join(ROOT, 'evidence'), ev)
    shutil.copy(SCHEDULE, sc)
    for step in steps:
        if step[0] == 'rm':
            shutil.rmtree(step[1].format(ev=ev))
        elif step[0] == 'mkdir':
            os.makedirs(step[1].format(ev=ev))
            open(os.path.join(step[1].format(ev=ev), 'README.md'), 'w').write('| Status | Done |\n')
        elif step[0] == 'mv':
            os.makedirs(os.path.dirname(step[2].format(ev=ev)), exist_ok=True)
            os.rename(step[1].format(ev=ev), step[2].format(ev=ev))
        elif step[0] == 'touch':
            open(step[1].format(ev=ev), 'w').write('stray\n')
        else:
            edit(step[0].format(ev=ev, sc=sc), step[1], step[2])
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), ev, sc], capture_output=True, text=True)
    shutil.rmtree(tmp)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken evidence sets passed the check')
print(f'{len(CASES)} broken evidence sets rejected')
