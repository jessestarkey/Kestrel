"""Prove check_pnt.py rejects a broken PNT register, detection, or profile report.

Each case edits a copy of pnt.yaml, pnt detections, or the profile reports, written
outside the repository, and runs the check on the copies. The real files are never
changed.
Run from the repository root: python infra/network/test_check_pnt.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SPL = os.path.join(ROOT, 'infra', 'splunk')
read = lambda p: open(p, encoding='utf-8').read().replace('\r\n', '\n')

# Each case: (file, old, new), where file is reg, pnt.yaml (the detections), or
# ot-profiles.yaml (the reports).
CASES = {
    'records on a source that does not exist': ('reg', 'source: station-link-health\n', 'source: station-pnt\n'),
    'a delivery that is not filed': ('reg', 'delivery: evidence/NE/NE-3/NE-3.9/NE-3.9.1/delivery-pnt-status-records.md', 'delivery: evidence/NE/NE-3/NE-3.9/NE-3.9.1/delivery-pnt.md'),
    'two indicators with one ID': ('reg', '  - { id: pdop_max, field: pdop,', '  - { id: sats_used_min, field: pdop,'),
    'a low alert reading a high percentile': ('reg', '{ id: agc_min, field: agc_level, profile: p1,', '{ id: agc_min, field: agc_level, profile: p99,'),
    'a margin the detection does not apply': ('reg', "{ id: cn0_low, field: cn0_mean_dbhz, profile: p1, op: '<', margin: 6,", "{ id: cn0_low, field: cn0_mean_dbhz, profile: p1, op: '<', margin: 3,"),
    'a default the detection does not apply': ('reg', 'margin: 50, default: 100,', 'margin: 50, default: 500,'),
    'an indicator the profile never computes': ('reg', '  - { id: clock_jump_max, field: clock_jump_ns,', '  - { id: clock_jump_max, field: clock_drift_ns,'),
    'a profile kept for the wrong span': ('reg', '  profile_days: 30\n', '  profile_days: 60\n'),
    'a minimum history the detection does not apply': ('reg', '  min_records: 1200\n', '  min_records: 600\n'),
    'a receiver flag the detection ignores': ('reg', '  spoof_state: indicated\n', '  spoof_state: multiple\n'),
    'a time tolerance the detection does not apply': ('reg', 'tolerance_us: 1000 }', 'tolerance_us: 100 }'),
    'a time reference the time register lacks': ('reg', 'reference: dc-time-01.kestrel.mil,', 'reference: dc-time-09.kestrel.mil,'),
    'a silence wait the detection does not apply': ('reg', '  silent_minutes: 15\n', '  silent_minutes: 30\n'),
    'an automated response': ('reg', '  automated_action: none\n', '  automated_action: receiver reset\n'),
    'a contingency case that does not exist': ('reg', 'validated on the bench by case PNT-05', 'validated on the bench by case PNT-09'),
    'a bench device the register lacks': ('reg', '  devices: [spare-aircraft-01, spare-gcs-01]\n', '  devices: [spare-aircraft-07, spare-gcs-01]\n'),
    'two bench cases with one ID': ('reg', '    - { id: PNT-02,', '    - { id: PNT-01,'),
    'a bench result that is neither': ('reg', 'and no KESTREL system sends a command, result: DATE-PENDING }', 'and no KESTREL system sends a command, result: passed }'),
    'a divergence compared with nothing': ('pnt.yaml', 'if(pos_div_m>pos_bound_m,', 'if(pos_div_m>100,'),
    'a signal detection with no profile fallback': ('pnt.yaml', '| eval profiled=if(records>=1200, 1, 0)', '| eval profiled=1'),
    'a detection routed away from the watch': ('pnt.yaml', '    suppress_fields: [station]\n    drilldown:\n      name: The station\'s time records', '    queue: owner\n    suppress_fields: [station]\n    drilldown:\n      name: The station\'s time records'),
    'a detection that writes': ('pnt.yaml', '      | table station last_record\n', '      | table station last_record\n      | collect index=ot\n'),
    'a rule in the file the register does not name': ('pnt.yaml', '  - name: Station stopped sending PNT time records\n', '  - name: Station stopped sending PNT records\n'),
    'a profile report that keeps unexplained days': ('ot-profiles.yaml', '[search `notable` NOT status_label="Closed - Explained" search_name IN ("GNSS signal', '[search `notable` search_name IN ("GNSS signal'),
    'a profile report missing a percentile': ('ot-profiles.yaml', ' perc1(agc_level) AS agc_level_p1', ''),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    for name, (target, old, new) in CASES.items():
        case = os.path.join(tmp, str(len(os.listdir(tmp))))
        det, rep = os.path.join(case, 'det'), os.path.join(case, 'rep')
        shutil.copytree(os.path.join(SPL, 'detections'), det)
        shutil.copytree(os.path.join(SPL, 'reports'), rep)
        regp = os.path.join(case, 'pnt.yaml')
        texts = {regp: read(os.path.join(HERE, 'pnt.yaml'))}
        path = regp if target == 'reg' else os.path.join(det if target == 'pnt.yaml' else rep, target)
        if path not in texts:
            texts[path] = read(path)
        assert texts[path].count(old) == 1, f'{name}: the case does not match {target} exactly once'
        texts[path] = texts[path].replace(old, new)
        for p, t in texts.items():
            with open(p, 'w', encoding='utf-8', newline='\n') as f:
                f.write(t)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_pnt.py'), regp, det, rep], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
r = subprocess.run([sys.executable, os.path.join(HERE, 'check_pnt.py')], capture_output=True, text=True)
if r.returncode:
    failed.append('the real register')
    print(r.stdout)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} broken setups rejected, and the real one accepted')
