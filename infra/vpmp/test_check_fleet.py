"""Prove check_fleet.py rejects a fleet fix that skips one of VPMP Section 4's gates.

Each case edits a copy of fleet-patches.yaml, written outside the repository, and runs the
check on it. Cases match stable fields, never a placeholder the board fills.
Run from the repository root: python infra/vpmp/test_check_fleet.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'fleet-patches.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
LOADED = '    window: 2029-06-05\n    status: loaded\n    checks: { station-baseline: passed, datalink-test: passed, guardian-profile: passed }\n'
CASES = {
    'a fix for a class the register lacks': ('    class: Ground control stations\n', '    class: Ground stations\n'),
    'a fix for the unconnected workstation': ('    class: Ground control stations\n', '    class: Payload processing workstation\n'),
    'a tier the VPMP lacks': ('    tier: 60-day\n', '    tier: 30-day\n'),
    'an unknown state': ('    status: scheduled\n', '    status: approved\n'),
    'a validation that is not filed': ('record: evidence/DI-4.8.5/delivery-station-validation.md', 'record: evidence/DI-4.8.5/delivery-validation.md'),
    'a validation naming no configuration': ('      configuration: The KESTREL station baseline', '      notes: The KESTREL station baseline'),
    'a trial that failed': ('      result: passed\n', '      result: failed\n'),
    'a trial on another class': ('      device: spare-gcs-01\n', '      device: spare-lre-01\n'),
    'the simulator standing in where a spare exists': ('      device: spare-gcs-01\n', '      device: none\n'),
    'a window outside the maintenance window': ('    window: 2029-06-05\n', '    window: 2029-06-06\n'),
    'a non-urgent fix outside a baseline month': ('    window: 2029-06-05\n', '    window: 2029-04-03\n'),
    'an urgent fix loaded too late': ('    tier: 60-day\n', '    tier: 14-day\n'),
    'a loaded fix missing a check': ('    window: 2029-06-05\n    status: scheduled\n', LOADED.replace(' guardian-profile: passed', ' guardian-profile: failed')),
    'a rolled-back fix with no failed check': ('    window: 2029-06-05\n    status: scheduled\n', LOADED.replace('status: loaded', 'status: rolled-back')),
    'a datalink crypto fix with no FIPS certificate': ('    class: Ground control stations\n    fix: Ground control station software', '    class: Command and payload datalinks\n    fix: Datalink crypto module firmware'),
    'a post-window check the VPMP lacks': ('does: Launch and recovery equipment completes its self-test,', 'does: Launch and recovery equipment powers on,'),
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
    # A loaded fix with every check passed is accepted, so the gate does not refuse every fix.
    path = os.path.join(tmp, 'fleet-patches.yaml')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(ORIG.replace('    window: 2029-06-05\n    status: scheduled\n', LOADED))
    if subprocess.run([sys.executable, os.path.join(HERE, 'check_fleet.py'), path], capture_output=True).returncode:
        failed.append('a loaded fix with every check passed')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if subprocess.run([sys.executable, os.path.join(HERE, 'check_fleet.py')], capture_output=True).returncode:
    failed.append('the real register')
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} broken registers rejected, and a fully checked load and the real one accepted')
