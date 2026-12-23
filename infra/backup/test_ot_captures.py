"""Prove ot_archive.py files captures and chooses restore targets by its rules, and
check_ot_captures.py rejects OT capture registers that break its rules. RC-1.4.1 to
RC-1.4.3.

The archive cases run ot_archive.py on a temporary index outside the repository, with
times in 2099 so no case depends on the demo clock. Each check case copies the register
and the Contingency Plan into a temporary folder, edits one, and runs the check on the
copies.
Run from the repository root: python infra/backup/test_ot_captures.py
"""
import datetime as dt, io, json, os, shutil, subprocess, sys, tempfile
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import ot_archive  # noqa: E402

CHECK = os.path.join(HERE, 'check_ot_captures.py')
CP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md')
failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


def quiet(fn, *a, **k):
    out = io.StringIO()
    with redirect_stdout(out):
        rc = fn(*a, **k)
    return rc, out.getvalue()


# A Tuesday in 2099, inside and outside the weekly window the zone model sets.
day = dt.date(2099, 1, 1)
while day.strftime('%A') != 'Tuesday':
    day += dt.timedelta(days=1)
inside = dt.datetime.combine(day, dt.time(3, 0))
outside = dt.datetime.combine(day, dt.time(9, 0))
lead = "Fleet Operations' operations lead"

tmp = tempfile.mkdtemp()
try:
    index = os.path.join(tmp, 'index.jsonl')
    cap = os.path.join(tmp, 'capture.bin')
    open(cap, 'wb').write(b'notional station configuration archive')
    rc, _ = quiet(ot_archive.file_capture, index, 'spare-gcs-01', cap, inside, 'CHG-2099-0001', 'Notional maintainer')
    expect('a station capture in the window is filed as version 1', rc == 0 and ot_archive.read(index)[0]['version'] == 1)
    expect('a filed capture is not known good until its checks pass', ot_archive.read(index)[0]['known_good'] is False)
    rc, _ = quiet(ot_archive.file_capture, index, 'spare-gcs-01', cap, inside, 'FP-2029-001', 'Notional maintainer')
    expect('a fleet patch capture is filed as version 2', rc == 0 and ot_archive.read(index)[-1]['version'] == 2)
    rc, _ = quiet(ot_archive.file_capture, index, 'spare-gcs-01', cap, outside, 'CHG-2099-0002', 'Notional maintainer')
    expect('a capture outside the window is refused', rc == 2)
    rc, _ = quiet(ot_archive.file_capture, index, 'spare-gcs-01', cap, outside, 'CHG-2099-0002', 'Notional maintainer', emergency_by='Platform Team lead')
    expect('an emergency capture authorized by anyone but the operations lead is refused', rc == 2)
    rc, _ = quiet(ot_archive.file_capture, index, 'spare-gcs-01', cap, outside, 'CHG-2099-0002', 'Notional maintainer', emergency_by=lead)
    expect('an emergency capture the operations lead authorized is filed and marked', rc == 0 and ot_archive.read(index)[-1].get('emergency_by') == lead)
    rc, _ = quiet(ot_archive.file_capture, index, 'bench-sw-01', cap, inside, 'CHG-2099-0003', 'Notional maintainer')
    expect('a class with no capture method is refused', rc == 2)
    rc, _ = quiet(ot_archive.file_capture, index, 'station-99', cap, inside, 'CHG-2099-0003', 'Notional maintainer')
    expect('a device the OT register lacks is refused', rc == 2)
    rc, _ = quiet(ot_archive.file_capture, index, 'spare-gcs-01', cap, inside, 'FP-2099-999', 'Notional maintainer')
    expect('a fleet patch the register lacks is refused', rc == 2)
    rc, _ = quiet(ot_archive.file_capture, index, 'spare-gcs-01', cap, inside, 'a hallway conversation', 'Notional maintainer')
    expect('a capture with no change record is refused', rc == 2)
    rc, _ = quiet(ot_archive.target, index, 'spare-gcs-01')
    expect('with no known-good version there is no restore target', rc == 2)
    quiet(ot_archive.mark_good, index, 'spare-gcs-01', 1)
    rc, out = quiet(ot_archive.target, index, 'spare-gcs-01')
    expect('the target is the newest known-good version, not the latest capture', rc == 0 and json.loads(out)['version'] == 1)
    rc, _ = quiet(ot_archive.target, index, 'spare-gcs-01', 2)
    expect('a version that never passed its checks is refused as a target', rc == 2)
    quiet(ot_archive.mark_good, index, 'spare-gcs-01', 2)
    rc, out = quiet(ot_archive.target, index, 'spare-gcs-01')
    expect('a later version becomes the target once it is known good', rc == 0 and json.loads(out)['version'] == 2)
    rc, _ = quiet(ot_archive.file_capture, index, 'spare-lre-01', cap, inside, 'CHG-2099-0004', 'Notional maintainer')
    expect("each asset numbers its own versions", rc == 0 and ot_archive.read(index)[-1]['version'] == 1)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

CASES = {
    'a capture that writes to the device': ('reg', '    access: read-only\n    triggers: [A configuration change in a window, A fleet patch loaded or rolled back, Fielding or return from repair]\n  - class: Launch', '    access: read-write\n    triggers: [A configuration change in a window, A fleet patch loaded or rolled back, Fielding or return from repair]\n  - class: Launch'),
    'an OT class with no method and no reason': ('reg', '  Payload processing workstation: It is not connected, and its vendor\'s certified image is its baseline\n', ''),
    'a class the baselines do not hold': ('reg', '  - class: Command and payload datalinks\n', '  - class: Datalink radios\n'),
    'no rule against polling': ('reg', '  - Poll or query a device carrying live process load\n', ''),
    'captures carrying key material': ('reg', "  - Carry the datalink crypto modules' key material\n", ''),
    'a record with no hash': ('reg', 'captured_by, sha256, known_good]', 'captured_by, known_good]'),
    'an archive two versions deep': ('reg', '    Command and payload datalinks: 3\n', '    Command and payload datalinks: 2\n'),
    'versions removed while fielded': ('reg', '  remove_when: The asset is decommissioned', '  remove_when: The asset is replaced'),
    'captures landing outside the share': ('reg', 'lands_in: D:\\Exports\\ot-captures\n', 'lands_in: E:\\Fleet\n'),
    'a window the zone model lacks': ('reg', 'window: maintenance-window\n', 'window: any-time\n'),
    'an emergency restore by the platform lead': ('reg', "    authorized_by: Fleet Operations' operations lead\n", '    authorized_by: Platform Team lead\n'),
    'an emergency restore to an airborne station': ('reg', '    never: To a station with an aircraft airborne under its control\n', '    never: Without a change record\n'),
    'a class with no safe state': ('reg', '    Aircraft: On the ground, on ground power, with its datalinks not radiating\n', ''),
    'a restore not verified by the post-window checks': ('reg', '  verify: post-window-checks\n', '  verify: a visual inspection\n'),
    'restores outside the window': ('reg', '  in_window: all\n', '  in_window: some\n'),
    'an agreement the operations lead never made': ('reg', "  agreed_by: [Fleet Operations' operations lead, Platform Team lead]\n", '  agreed_by: [Platform Team lead]\n'),
    'a missing delivery record': ('reg', 'delivery-manufacturer-backup-tools.md', 'delivery-tools.md'),
    'a plan that does not describe the captures': ('cp', '**Fleet equipment captures.**', '**Fleet captures.**'),
}
tmp = tempfile.mkdtemp()
try:
    paths = {'reg': os.path.join(tmp, 'ot-captures.yaml'), 'cp': os.path.join(tmp, 'cp.md')}

    def reset():
        shutil.copyfile(os.path.join(HERE, 'ot-captures.yaml'), paths['reg'])
        shutil.copyfile(CP, paths['cp'])

    def run():
        return subprocess.run([sys.executable, CHECK, paths['reg'], paths['cp']], capture_output=True, text=True)

    reset()
    r = run()
    if r.returncode:
        sys.exit('the unbroken files fail the check: ' + r.stdout)
    for name, (which, old, new) in CASES.items():
        reset()
        text = open(paths[which], encoding='utf-8', newline='').read().replace('\r\n', '\n')
        assert text.count(old) == 1, f'{name}: the case no longer matches {which}'
        open(paths[which], 'w', encoding='utf-8', newline='').write(text.replace(old, new))
        r = run()
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'the archive behaved as its rules say, and {len(CASES)} broken copies rejected')
