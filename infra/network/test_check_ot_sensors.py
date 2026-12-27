"""Prove check_ot_sensors.py rejects a sensor register that breaks a rule.

Each case edits a copy of ot-sensors.yaml, written outside the repository, and runs the
check on it. The real file is never changed.
Run from the repository root: python infra/network/test_check_ot_sensors.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'ot-sensors.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'Smart Polling turned on': ('  smart_polling: disabled\n', '  smart_polling: enabled\n'),
    'an endpoint agent deployed': ('  arc_agents: none\n', '  arc_agents: stations\n'),
    'an addressed capture port': ('  capture_ports_addressed: false\n', '  capture_ports_addressed: true\n'),
    'a profile hiding learned behavior': ('  security_profile: HIGH\n', '  security_profile: MEDIUM\n'),
    'an inline sensor': ('  - id: os1-guardian-01\n    site: os1\n    phase: 3\n    placement: span', '  - id: os1-guardian-01\n    site: os1\n    phase: 3\n    placement: inline'),
    'a zone left unwatched': ('    feed: As os1, on that site\'s core switch\n    management: The site services zone\n    watches: [aircraft-datalinks, stations, launch-recovery, site-services]',
                              '    feed: As os1, on that site\'s core switch\n    management: The site services zone\n    watches: [aircraft-datalinks, stations, site-services]'),
    'a live zone recorded as unwatched': ('not_watched:\n', 'not_watched:\n  launch-recovery: Too far from the switch\n'),
    'a sensor at an unknown site': ('    site: os2\n', '    site: os3\n'),
    'no bench sensor in Phase 2': ('    site: bench\n    phase: 2\n', '    site: bench\n    phase: 3\n'),
    'a bench management port no device holds': ('    management: bench-sw-01 Gi1/0/7\n', '    management: bench-sw-01 Gi1/0/9\n'),
    'a control application with no decoder': ('    - { application: kestrel-launch-control,', '    - { application: kestrel-launcher,'),
    'a decoder source that is not filed': ('source: evidence/NE/NE-2/NE-2.11/NE-2.11.2/delivery-command-icd.md', 'source: evidence/NE/NE-2/NE-2.11/NE-2.11.2/delivery-icd.md'),
    'a class with no fingerprint': ('  Launch and recovery equipment:\n', '  Launch equipment:\n'),
    'an identity taken only from a record': ('    identity: { from: passive, how: The tail number in the telemetry preamble }', '    identity: { from: record, how: The fleet record }'),
    'firmware from nowhere': ('    firmware: { from: record, how: The appliance\'s version in the maintenance record }', '    firmware: { from: guess, how: Unknown }'),
    'a coverage detection that does not exist': ('  detection: Ground segment zone with no sensor telemetry', '  detection: Ground segment zone gone quiet'),
    'a coverage detection file that is missing': ('  detection_file: infra/splunk/detections/ot-coverage.yaml', '  detection_file: infra/splunk/detections/ot-cover.yaml'),
    'an alert the detection reads but sensors omit': ('alerts: [VI:NEW-LINK, VI:NEW-NODE,', 'alerts: [VI:NEW-NODE,'),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case does not match ot-sensors.yaml exactly once'
        path = os.path.join(tmp, 'ot-sensors.yaml')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ot_sensors.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ot_sensors.py')], capture_output=True, text=True)
if r.returncode:
    failed.append('the real register')
    print(r.stdout)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} broken registers rejected, and the real one accepted')
