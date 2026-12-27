"""Prove check_unpatchable.py rejects a broken compensating control pattern.

Each case edits a copy of unpatchable.yaml or of the detections it names, written outside
the repository, and runs the check on it. Cases match stable fields, never a placeholder
the board fills.
Run from the repository root: python infra/vpmp/test_check_unpatchable.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_unpatchable.py')
REG = open(os.path.join(HERE, 'unpatchable.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
DET = open(os.path.join(ROOT, 'infra', 'splunk', 'detections', 'ot-unpatchable.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'a class outside the compensating baseline': ('reg', '    class: Payload processing workstation\n', '    class: Ground control stations\n'),
    'a zone the model lacks': ('reg', '    zone: payload-workstation\n', '    zone: legacy\n'),
    'a zone shared with stations': ('reg', '    zone: payload-workstation\n', '    zone: stations\n'),
    'a conduit touching the zone left out': ('reg', '    conduits: [C4, C6]\n', '    conduits: [C4]\n'),
    'a conduit that does not reach the zone': ('reg', '    conduits: [C4, C6]\n', '    conduits: [C4, C5, C6]\n'),
    'connected while its conduits are disabled': ('reg', '    connected: false\n', '    connected: true\n'),
    'a flaw with no threat ID': ('reg', 'threat_ids: [95117]', 'threat_ids: []'),
    'a flaws source not filed': ('reg', 'flaws_source: evidence/DI/DI-4/DI-4.9/DI-4.9.2/delivery-workstation-flaws.md', 'flaws_source: evidence/DI/DI-4/DI-4.9/DI-4.9.2/flaws.md'),
    'low matches left to the default': ('reg', 'severity: [critical, high, medium, low], action: reset-both', 'severity: [critical, high, medium], action: reset-both'),
    'a flaw pinned only to alert': ('reg', '  pinned_action: reset-both\n', '  pinned_action: alert\n'),
    'monitoring no tighter than the fleet': ('reg', '    search_minutes: 5\n', '    search_minutes: 15\n'),
    'only learned sensor alerts raised': ('reg', '    guardian_alerts: all\n', '    guardian_alerts: learned\n'),
    'a validation on a device not on the bench': ('reg', '  device: spare-gcs-01\n', '  device: os1-gcs-01\n'),
    'a validation control that failed': ('reg', 'with C4 and C6 enabled on the bench copy only, result: passed', 'with C4 and C6 enabled on the bench copy only, result: failed'),
    'a validation record not filed': ('reg', '  record: evidence/DI/DI-4/DI-4.9/DI-4.9.1/pattern-validation.md\n', '  record: evidence/DI/DI-4/DI-4.9/DI-4.9.1/validation.md\n'),
    'a detection off the fleet watch': ('det', '    severity: critical\n    security_domain: network\n    queue: fleet-operations-watch\n', '    severity: critical\n    security_domain: network\n    queue: owner\n'),
    'a detection at medium severity': ('det', '    severity: critical\n', '    severity: medium\n'),
    'a detection on the fleet interval': ('det', '    severity: critical\n    security_domain: network\n    queue: fleet-operations-watch\n    schedule: "*/5 * * * *"\n', '    severity: critical\n    security_domain: network\n    queue: fleet-operations-watch\n    schedule: "*/15 * * * *"\n'),
    'a detection missing a conduit rule': ('det', 'rule IN ("c4-recordings-to-workstation", "c6-workstation-staging")', 'rule IN ("c4-recordings-to-workstation")'),
    'a detection filtering severities': ('det', 'log_subtype IN ("vulnerability", "spyware") rule IN', 'log_subtype IN ("vulnerability", "spyware") severity IN ("critical", "high") rule IN'),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    for name, (which, old, new) in CASES.items():
        text = REG if which == 'reg' else DET
        assert text.count(old) == 1, f'{name}: the case does not match exactly once'
        reg, det = os.path.join(tmp, 'unpatchable.yaml'), os.path.join(tmp, 'ot-unpatchable.yaml')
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
