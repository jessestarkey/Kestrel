"""Prove check_ot_drift.py rejects a broken capture register or drift detection.

Each case edits a copy of ot-drift.yaml or of its detections, written outside the
repository, and runs the check on it.
Run from the repository root: python infra/network/test_check_ot_drift.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_ot_drift.py')
REG = open(os.path.join(HERE, 'ot-drift.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
DET = open(os.path.join(ROOT, 'infra', 'splunk', 'detections', 'ot-drift.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'a connected class left out': ('reg', '  Launch and recovery equipment:\n    passive: [protocols]\n', '  Launch and recover:\n    passive: [protocols]\n'),
    'an attribute the comparison lacks': ('reg', '    window_export: [model_package]\n', '    window_export: [model_package, flight_hours]\n'),
    'station firmware read passively': ('reg', '  Ground control stations:\n    passive: [protocols]\n    window_export: [firmware, settings]\n', '  Ground control stations:\n    passive: [protocols, firmware]\n    window_export: [settings]\n'),
    'terminal firmware never captured': ('reg', '  Command and payload datalinks:\n    passive: [protocols]\n    window_export: [firmware, settings]\n', '  Command and payload datalinks:\n    passive: [protocols]\n    window_export: [settings]\n'),
    'a class whose protocols are not watched': ('reg', '  Operating site services:\n    passive: [protocols]\n', '  Operating site services:\n    passive: []\n'),
    'an export on a schedule the zone model lacks': ('reg', '    window: maintenance-window\n', '    window: weekly\n'),
    'an export limit shorter than a week': ('reg', '    max_age_days: 8\n', '    max_age_days: 3\n'),
    'an export source not filed': ('reg', '  exports_source: evidence/DI/DI-4/DI-4.7/DI-4.7.1/delivery-configuration-exports.md\n', '  exports_source: evidence/DI/DI-4/DI-4.7/DI-4.7.1/exports.md\n'),
    'settings named with no export to carry them': ('reg', '    window_export: [firmware, settings]\n    settings:\n      maintenance_accounts: 1\n', '    window_export: [firmware]\n    settings:\n      maintenance_accounts: 1\n'),
    'a finding type the schema lacks': ('reg', '  event_type: configuration-drift\n', '  event_type: drift\n'),
    'automatic remediation': ('reg', '  automatic_remediation: false\n', '  automatic_remediation: true\n'),
    'a detection off the fleet watch': ('det', '    severity: high\n    security_domain: endpoint\n    queue: fleet-operations-watch\n', '    severity: high\n    security_domain: endpoint\n    queue: owner\n'),
    'a detection that writes records': ('det', '      | table last_reported site asset', '      | outputlookup kestrel_drift.csv\n      | table last_reported site asset'),
    'no detection for unread devices': ('det', 'event_type="configuration-drift" signature="capture.*"', 'event_type="configuration-drift" signature="stale"'),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    for name, (which, old, new) in CASES.items():
        text = REG if which == 'reg' else DET
        assert text.count(old) == 1, f'{name}: the case does not match exactly once'
        reg, det = os.path.join(tmp, 'ot-drift.yaml'), os.path.join(tmp, 'ot-drift-detections.yaml')
        with open(reg, 'w', encoding='utf-8', newline='\n') as f:
            f.write(REG.replace(old, new) if which == 'reg' else REG)
        with open(det, 'w', encoding='utf-8', newline='\n') as f:
            f.write(DET.replace(old, new) if which == 'det' else DET)
        r = subprocess.run([sys.executable, CHECK, reg, det], capture_output=True, text=True)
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
