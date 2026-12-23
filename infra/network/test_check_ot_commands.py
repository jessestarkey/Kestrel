"""Prove check_ot_commands.py rejects a command register that breaks a rule.

Each case edits a copy of ot-commands.yaml, written outside the repository, and runs the
check on it. The real file is never changed.
Run from the repository root: python infra/network/test_check_ot_commands.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'ot-commands.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'a parent outside the zone model': ('  parent: kestrel-launch-control\n', '  parent: kestrel-launcher\n'),
    'a parent pattern under seven bytes': ("  parent_pattern: 'KLRC\\x01 00 00\\x'", "  parent_pattern: 'KLRC\\x01\\x'"),
    'two commands on one opcode': ("{ app: klc-disarm, opcode: '0021',", "{ app: klc-disarm, opcode: '0020',"),
    'an application name too long for PAN-OS': ('{ app: klc-interlock-override,', '{ app: klc-launcher-safety-interlock-override,'),
    'an unknown class': ("opcode: '0010', class: status,", "opcode: '0010', class: telemetry,"),
    'a tuning review already passed': ("class: status, mode: block, does: Reads the launcher's wind", "class: status, mode: detect, review: 2027-Q1, does: Reads the launcher's wind"),
    'a command under tuning with no review': ("class: status, mode: block, does: Reads the launcher's wind", "class: status, mode: detect, does: Reads the launcher's wind"),
    'a prohibited command left under tuning': ("opcode: '00f1', class: prohibited, mode: block,", "opcode: '00f1', class: prohibited, mode: detect, review: 2099-Q1,"),
    'a role allowed maintenance at all times': ('    allowed: [status, launch, recovery]\n', '    allowed: [status, launch, recovery, maintenance]\n'),
    'a maintenance window allowing prohibited commands': ('    maintenance: [maintenance]\n', '    maintenance: [maintenance, prohibited]\n'),
    'two roles in one block': ('    block: 2\n', '    block: 1\n'),
    'a schedule the zone model lacks': ('maintenance_schedule: maintenance-window', 'maintenance_schedule: weekend-window'),
    'a fail-open point with no fallback': ('    fallback_rule: c2-launch-control-fallback\n', ''),
    'a fail-closed point with no deny rule': ('    deny_rule: deny-control-system-to-dmz\n', ''),
    'a point with no disposition owner': ('    decided_with: The operations lead\n  - id: dmz-control-traffic', '  - id: dmz-control-traffic'),
    'C1 neither inspected nor explained': ('not_inspected:\n  C1:', 'not_inspected:\n  C9:'),
    'a compensating detection that does not exist': ('compensating: [Ground segment command inspection fell back', 'compensating: [Command inspection fell back'),
    'overflow forwarded with no fail-open point': ('    failure: open\n', '    failure: closed\n    deny_rule: c2-launch-control-unapproved\n'),
    'a detection file outside the human-only list': ('detections: infra/splunk/detections/ot-commands.yaml', 'detections: infra/splunk/detections/time.yaml'),
    # The first review is filed, so the case also points the check at a folder with none.
    'the first tuning review overdue': ('  reviews: infra/network/dpi-tuning\n  cadence: Periodic (Quarterly)\n  first_due: 2029-03-31',
                                        '  reviews: infra/network/no-reviews-filed\n  cadence: Periodic (Quarterly)\n  first_due: 2027-01-31'),
    'a tuning cadence other than quarterly': ('  cadence: Periodic (Quarterly)', '  cadence: Periodic (Annual)'),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case does not match ot-commands.yaml exactly once'
        path = os.path.join(tmp, 'ot-commands.yaml')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ot_commands.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ot_commands.py')], capture_output=True, text=True)
if r.returncode:
    failed.append('the real register')
    print(r.stdout)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} broken registers rejected, and the real one accepted')
