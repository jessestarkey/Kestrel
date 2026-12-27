"""Prove check_anomaly_triage.py rejects a record that breaks one of its rules.

Each case edits a copy of anomaly-triage.yaml in a temporary folder and runs the check on
the copy.
Run from the repository root: python infra/response/test_check_anomaly_triage.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_anomaly_triage.py')
ORIG = open(os.path.join(HERE, 'anomaly-triage.yaml'), encoding='utf-8').read()
CASES = {
    'a detection file that does not exist': ('  - { file: infra/splunk/detections/ot-admission.yaml, scope: ground_segment }\n', '  - { file: infra/splunk/detections/ot-nac.yaml, scope: ground_segment }\n'),
    'a scope with no adjudicator': ('  - { file: infra/splunk/detections/intrusion-prevention.yaml, scope: it }\n', '  - { file: infra/splunk/detections/intrusion-prevention.yaml, scope: cloud }\n'),
    'the sensor detections left out': ('  - { file: infra/splunk/detections/network-intrusion.yaml, scope: it }\n', ''),
    'KESTREL triaging first': ('  by: The CSSP\n', '  by: The Security Team\n'),
    'no triage time': ('  within_minutes: 30\n', ''),
    'a CSSP delivery that does not exist': ('  delivery: evidence/DE/DE-1/DE-1.7/DE-1.7.3/delivery-cssp-anomaly-triage.md\n', '  delivery: evidence/DE/DE-1/DE-1.7/DE-1.7.3/delivery-missing.md\n'),
    'an adjudicator from no performer team': ('    team: Platform Team\n', '    team: Network Team\n'),
    'a ground segment adjudicator paged elsewhere': ('    reached_through: The fleet operations watch\n', '    reached_through: The Security Team queue\n'),
    'a sensor with no evidence at triage': ('    register: infra/network/ot-sensors.yaml\n', '    register: infra/network/ot-zones.yaml\n'),
    'evidence with no hold time': ('    held_for: About 72 hours of capture on each sensor' + chr(39) + 's disk\n', ''),
    'a promotion rule that differs from the IRP': ('  - It touches a command and control path to an aircraft.\n', '  - It touches an aircraft.\n'),
    'a promotion rule dropped': ('  - The adjudicator confirms it as malicious.\n', ''),
    'a containment record that does not exist': ('  ot_containment: infra/response/fleet-containment.yaml\n', '  ot_containment: infra/response/ot-containment.yaml\n'),
}

failed = []
tmp = tempfile.mkdtemp()
path = os.path.join(tmp, 'anomaly-triage.yaml')
open(path, 'w', encoding='utf-8').write(ORIG)
if subprocess.run([sys.executable, CHECK, path], capture_output=True).returncode:
    sys.exit('the unbroken record fails the check')
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches anomaly-triage.yaml'
    open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
os.remove(path)
os.rmdir(tmp)
if failed:
    sys.exit(f'{len(failed)} broken records passed the check')
print(f'{len(CASES)} broken records rejected')
