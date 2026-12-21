"""Prove check_datalinks.py rejects a datalink register that breaks a rule.

Each case edits a copy of datalinks.yaml, written outside the repository, and runs the
check on it. The real file is never changed.
Run from the repository root: python infra/network/test_check_datalinks.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'datalinks.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'a module outside the inventory': ('module: datalink-crypto', 'module: datalink-radio'),
    'an algorithm outside CNSA': ('  encryption: AES-256-GCM\n', '  encryption: AES-128-GCM\n'),
    'a link on a rule the zone model lacks': ('    conduit_rule: c1-command-uplink\n', '    conduit_rule: c1-uplink\n'),
    'a link carrying the wrong flow': ('    flow: F2\n', '    flow: F3\n'),
    'a downlink left unencrypted': ('    direction: Aircraft to station\n    confidentiality: true\n', '    direction: Aircraft to station\n    confidentiality: false\n'),
    'an uplink accepting replays inside a window': ('      window: 0\n', '      window: 16\n'),
    'a link with no key epoch': ('      epoch: As the uplink\n', ''),
    'a key class the KMP does not rotate': ('{ name: Datalink traffic keys,', '{ name: Datalink session keys,'),
    'a card set the security world lacks': ('  card_set: datalink\n', '  card_set: fleet-datalink\n'),
    'a bench device the register lacks': ('  devices: [spare-aircraft-01,', '  devices: [spare-aircraft-02,'),
    'no bench case for uplink replay': ('{ id: DL-02, link: command-uplink, property: replay,', '{ id: DL-02, link: command-uplink, property: integrity,'),
    'no bench case for a link anomaly': ('{ id: DL-10, link: both, property: link_anomaly,', '{ id: DL-10, link: both, property: integrity,'),
    'a bench case with no expected result': ('expect: The aircraft executes it once, ', ''),
    'an indicator no detection tests': ('{ field: snr_drop_db,', '{ field: snr_loss_db,'),
    'a threshold the detection does not use': ('means: Seconds without carrier lock, threshold: 5,', 'means: Seconds without carrier lock, threshold: 3,'),
    'tag failures alarming late': ('means: Frames whose GCM tag failed, threshold: 1,', 'means: Frames whose GCM tag failed, threshold: 5,'),
    'a source Splunk does not have': ('  source: station-link-health\n', '  source: station-links\n'),
    'a detection file outside the human-only list': ('  detection: infra/splunk/detections/datalink-links.yaml', '  detection: infra/splunk/detections/time.yaml'),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case does not match datalinks.yaml exactly once'
        path = os.path.join(tmp, 'datalinks.yaml')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_datalinks.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
r = subprocess.run([sys.executable, os.path.join(HERE, 'check_datalinks.py')], capture_output=True, text=True)
if r.returncode:
    failed.append('the real register')
    print(r.stdout)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} broken registers rejected, and the real one accepted')
