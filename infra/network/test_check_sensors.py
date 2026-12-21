"""Prove check_sensors.py rejects a register that breaks one of its rules.

Each case edits a copy of sensors.yaml and runs the check on the copy.
Run from the repository root: python infra/network/test_check_sensors.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_sensors.py')
ORIG = open(os.path.join(HERE, 'sensors.yaml'), encoding='utf-8').read()
EXTRA = ('\n  - id: dc-sensor-05\n    site: data_center\n    placement: tap\n    boundary: x\n    watches: [dc-backup]\n'
         '    why_not_inline: x\n')
CASES = {
    'a segment no sensor watches': ('    watches: [it-ot-dmz]\n', '    watches: []\n'),
    'a sensor watching another site': ('    watches: [alt-infrastructure, alt-tier0, alt-backup]\n', '    watches: [alt-infrastructure, alt-tier0, alt-backup, dc-backup]\n'),
    'a sensor watching an unknown segment': ('    watches: [it-ot-dmz]\n', '    watches: [it-ot-dmz, dc-nowhere]\n'),
    'an unwatched segment with no reason': ('  dc-oob-management: Management sessions only, recorded by the privileged access platform and the firewalls' + chr(39) + ' logs\n', ''),
    'a segment both watched and unwatched': ('not_watched:\n', 'not_watched:\n  dc-backup: Quiet\n'),
    'an inline sensor that fails closed': ('    placement: tap\n    boundary: The IT/OT DMZ', '    placement: inline\n    boundary: The IT/OT DMZ'),
    'a tap with no reason against inline': ('    why_not_inline: An inline failure would cut the operating sites from mission planning and recordings during a flight\n', ''),
    'a SPAN sensor with no feed': ('    feed: A SPAN session on the site switch of the firewall pair' + chr(39) + 's inside ports\n', ''),
    'more sensors than the license': ('# Segments no sensor watches', EXTRA.lstrip('\n') + '\n# Segments no sensor watches'),
    'a license not in the register': ('license: C14\n', 'license: C99\n'),
    'a source not in the platform': ('source: network-sensors\n', 'source: sensor-records\n'),
    'sensors that block': ('  mode: detection-only\n', '  mode: prevention\n'),
    'Suricata with no rule sets': ('      rulesets: [Corelight Labs rules, The licensed commercial signature feed the Corelight fleet manager distributes]\n', '      rulesets: []\n'),
    'Zeek with no notices': ('      content: [The protocol analyzers' + chr(39) + ' notices, Corelight' + chr(39) + 's packages for scans and protocol anomalies]\n', '      content: []\n'),
    'a detection file that does not exist': ('  detections: infra/splunk/detections/network-intrusion.yaml\n', '  detections: infra/splunk/detections/nids.yaml\n'),
    'a triage record that does not exist': ('  triage: infra/response/anomaly-triage.yaml\n', '  triage: infra/response/triage.yaml\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'sensors.yaml')
    open(path, 'w', encoding='utf-8').write(ORIG)
    if subprocess.run([sys.executable, CHECK, path], capture_output=True).returncode:
        sys.exit('the unbroken register fails the check')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches sensors.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
