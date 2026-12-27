"""Prove check_fleet.py rejects a fleet fix that skips one of VPMP Section 4's gates.

Each case edits a copy of fleet-patches.yaml, written outside the repository, and runs the
check on it. Cases match stable fields, never a placeholder the board fills.
Run from the repository root: python infra/vpmp/test_check_fleet.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'fleet-patches.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CHECKS = '    checks: { station-baseline: passed, datalink-test: passed, guardian-profile: passed }\n'
DECEMBER = ORIG[ORIG.index('  - date: 2029-12-04\n'):ORIG.index('window-2029-12-04.md\n') + len('window-2029-12-04.md\n')]
CASES = {
    'a fix for a class the register lacks': ('    class: Ground control stations\n', '    class: Ground stations\n'),
    'a fix for the unconnected workstation': ('    class: Ground control stations\n', '    class: Payload processing workstation\n'),
    'a tier the VPMP lacks': ('    tier: 60-day\n', '    tier: 30-day\n'),
    'an unknown state': ('    status: loaded\n', '    status: approved\n'),
    'a validation that is not filed': ('record: evidence/DI/DI-4/DI-4.8/DI-4.8.5/delivery-station-validation.md', 'record: evidence/DI/DI-4/DI-4.8/DI-4.8.5/delivery-validation.md'),
    'a validation naming no configuration': ('      configuration: The KESTREL station baseline', '      notes: The KESTREL station baseline'),
    'a trial that failed': ('      result: passed\n', '      result: failed\n'),
    'a trial on another class': ('      device: spare-gcs-01\n', '      device: spare-lre-01\n'),
    'the simulator standing in where a spare exists': ('      device: spare-gcs-01\n', '      device: none\n'),
    'a window outside the maintenance window': ('    window: 2029-06-05\n', '    window: 2029-06-06\n'),
    'a non-urgent fix outside a baseline month': ('    window: 2029-06-05\n', '    window: 2029-04-03\n'),
    'an urgent fix loaded too late': ('    tier: 60-day\n', '    tier: 14-day\n'),
    'a loaded fix missing a check': (CHECKS, CHECKS.replace('guardian-profile: passed', 'guardian-profile: failed')),
    'a rolled-back fix with no failed check': ('    status: loaded\n', '    status: rolled-back\n'),
    'a datalink crypto fix with no FIPS certificate': ('    class: Ground control stations\n    fix: Ground control station software', '    class: Command and payload datalinks\n    fix: Datalink crypto module firmware'),
    'a post-window check the VPMP lacks': ('does: Launch and recovery equipment completes its self-test,', 'does: Launch and recovery equipment powers on,'),
    # (8) SAR-2030-006. The windows are matched by their dates, never by a placeholder.
    'a loaded fix that leaves its bench spare unrecorded': ('    spare: loaded\n', ''),
    'a fix still scheduled for a window the clock has passed': ('    status: loaded\n', '    status: scheduled\n'),
    'a baseline window the clock has passed with no record': (DECEMBER, ''),
    'a baseline window with a failed check': (DECEMBER, DECEMBER.replace('launch-self-test: passed', 'launch-self-test: failed')),
    'a baseline window whose record is not filed': ('record: evidence/DI/DI-4/DI-4.8/DI-4.8.5/window-2029-12-04.md', 'record: evidence/DI/DI-4/DI-4.8/DI-4.8.5/window-2029-12.md'),
    'a loaded fix its window does not record': ('    fixes: [FP-2029-001]\n', '    fixes: []\n'),
    'a window loading a fix the register lacks': ('  - date: 2029-12-04\n    fixes: []\n', '  - date: 2029-12-04\n    fixes: [FP-2029-009]\n'),
    'no first baseline month': ('baseline_windows_from: 2029-06\n', ''),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case does not match fleet-patches.yaml exactly once'
        path = os.path.join(tmp, 'fleet-patches.yaml')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_fleet.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    # A fix scheduled for a baseline window still ahead of the clock is accepted, so the
    # rule on passed windows does not refuse a fix that is waiting its turn.
    path = os.path.join(tmp, 'fleet-patches.yaml')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(ORIG.replace('    window: 2029-06-05\n    status: loaded\n', '    window: 2099-06-02\n    status: scheduled\n').replace('    fixes: [FP-2029-001]\n', '    fixes: []\n'))
    if subprocess.run([sys.executable, os.path.join(HERE, 'check_fleet.py'), path], capture_output=True).returncode:
        failed.append('a fix scheduled for a window still ahead')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if subprocess.run([sys.executable, os.path.join(HERE, 'check_fleet.py')], capture_output=True).returncode:
    failed.append('the real register')
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} broken registers rejected, and a fix waiting for a later window and the real register accepted')
