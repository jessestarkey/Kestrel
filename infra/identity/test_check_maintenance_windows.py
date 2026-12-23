"""Prove check_maintenance_windows.py rejects a broken window register, detection, or record.

Each case edits a copy of maintenance-windows.yaml, its detections, or the first window
record, written outside the repository, and runs the check on the copies. Cases match
stable fields, never a placeholder the board fills.
Run from the repository root: python infra/identity/test_check_maintenance_windows.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_maintenance_windows.py')
read = lambda p: open(p, encoding='utf-8').read().replace('\r\n', '\n')
SRC = {
    'reg': read(os.path.join(HERE, 'maintenance-windows.yaml')),
    'det': read(os.path.join(ROOT, 'infra', 'splunk', 'detections', 'ot-maintenance.yaml')),
    'rec': read(os.path.join(HERE, 'maintenance-windows', 'WIN-2029-0001.yaml')),
}
CASES = {
    'a window the zone model lacks': ('reg', '  firewall_schedule: maintenance-window\n', '  firewall_schedule: weekly-window\n'),
    'a rotation platform the device register lacks': ('reg', '  rotation_platform: KESTREL-GroundSegment-Window\n', '  rotation_platform: KESTREL-GroundSegment\n'),
    'an operating site left out': ('reg', '  sites: [os1, os2, bench]\n', '  sites: [os1, bench]\n'),
    'a riding file that does not exist': ('reg', 'file: infra/vpmp/fleet-patches.yaml }', 'file: infra/vpmp/fleet-fixes.yaml }'),
    'an approver group with no approver role': ('reg', '  approver_group: KESTREL Fleet Operations Leads\n', '  approver_group: KESTREL Fleet Operations Maintainers\n'),
    'self-approval allowed': ('reg', '  self_approval: false\n', '  self_approval: true\n'),
    'a vendor request type that does not exist': ('reg', '  vendor_needs: Vendor Support Access\n', '  vendor_needs: Vendor Access\n'),
    'a group the safe does not use': ('reg', '  group: KESTREL Fleet Operations Maintainers\n', '  group: KESTREL Fleet Operations Leads\n'),
    'standing members': ('reg', '  standing_members: none\n', '  standing_members: the site maintainers\n'),
    'a daily backstop': ('reg', '  backstop_schedule: hourly\n', '  backstop_schedule: daily\n'),
    'an extension with one approver': ('reg', '  approvers: [Fleet Operations\' operations lead, An ISSO]\n', '  approvers: [Fleet Operations\' operations lead]\n'),
    'an extension longer than its schedule': ('reg', '  max_minutes: 120\n', '  max_minutes: 240\n'),
    'two extensions per window': ('reg', '  per_window: 1\n', '  per_window: 2\n'),
    'a tool with no media scan': ('reg', '      media: None, since the kit holds no storage\n', '      media: ""\n'),
    'a detection off the fleet watch': ('det', '    severity: high\n    security_domain: access\n    queue: fleet-operations-watch\n    schedule: "*/15 * * * *"\n    earliest: -15m\n    suppress_fields: [suser, duser]\n', '    severity: high\n    security_domain: access\n    queue: owner\n    schedule: "*/15 * * * *"\n    earliest: -15m\n    suppress_fields: [suser, duser]\n'),
    'a record on a site with no window': ('rec', '\nsite: bench\n', '\nsite: os3\n'),
    'a record with a tool not on the list': ('rec', 'tools: [aircraft-loading-tool, transfer-media]', 'tools: [aircraft-loading-tool, transfer-media, usb-stick]'),
    'a record with a failed inspection': ('rec', '{ maintainer: sam.whitlock, tool: transfer-media, result: passed }', '{ maintainer: sam.whitlock, tool: transfer-media, result: failed }'),
    'a record self-approved': ('rec', 'status: Approved, approver: luis.ferreira }\n  - { id: FMA-2029-0002', 'status: Approved, approver: nadia.okafor }\n  - { id: FMA-2029-0002'),
    'a record reviewed by someone not an ISSO': ('rec', '  by: ISSO Kendra Voss\n', '  by: Calvin Brandt\n'),
    'a review that missed a session past the window': ('rec', "start: '04:10', end: '04:40'", "start: '04:10', end: '06:40'"),
    'a review that missed a credential left unchanged': ('rec', 'credentials_changed: [spare-gcs-01 local administrator, spare-lre-01 maintenance account, ', 'credentials_changed: [spare-lre-01 maintenance account, '),
}
CASES['a detection that ignores the extension'] = ('det', 'utc_hour>=2 AND utc_hour<8)\n      | stats earliest(_time) AS first_seen latest(_time) AS last_seen count values(act)',
                                                   'utc_hour>=2 AND utc_hour<6)\n      | stats earliest(_time) AS first_seen latest(_time) AS last_seen count values(act)')

failed = []
tmp = tempfile.mkdtemp()
try:
    for name, (which, old, new) in CASES.items():
        assert SRC[which].count(old) == 1, f'{name}: the case does not match exactly once'
        files = {k: (v.replace(old, new) if k == which else v) for k, v in SRC.items()}
        reg, det, recs = os.path.join(tmp, 'w.yaml'), os.path.join(tmp, 'd.yaml'), os.path.join(tmp, 'records')
        os.makedirs(recs, exist_ok=True)
        for path, k in ((reg, 'reg'), (det, 'det'), (os.path.join(recs, 'WIN-2029-0001.yaml'), 'rec')):
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                f.write(files[k])
        r = subprocess.run([sys.executable, CHECK, reg, det, recs], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if subprocess.run([sys.executable, CHECK], capture_output=True).returncode:
    failed.append('the real register')
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} broken copies rejected, and the real register accepted')
