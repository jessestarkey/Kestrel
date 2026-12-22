"""Prove check_ot_telemetry.py rejects an OT telemetry register that breaks a rule.

Each case edits a copy of ot-telemetry.yaml, written outside the repository, and runs the
check on it. The real file is never changed.
Run from the repository root: python infra/network/test_check_ot_telemetry.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'ot-telemetry.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'an input that polls': ('    format: station\n    normalized_by', '    format: station\n    passive: false\n    normalized_by'),
    'an input into a source outside DE-2.8': ('    splunk_source: ground-segment-hosts\n    format: station', '    splunk_source: station-link-health\n    format: station'),
    'an input with no parser': ('    format: rfc3164\n', '    format: rfc5426\n'),
    'a station event outside the schema': ('  mode: mode-change\n', '  mode: flight-mode\n'),
    'a station result outside the schema': ('ok: success,', 'ok: passed,'),
    'a device resolved by address': ('  resolve_by: [hostname, mac]\n', '  resolve_by: [hostname, mac, ip]\n'),
    'an undecodable protocol the zone model lacks': ('  - { application: kestrel-uas-command, part:', '  - { application: kestrel-uas-video, part:'),
    'a layout with a gap': ('      user: [30, 46]\n', '      user: [31, 46]\n'),
    'a layout with no code column': ('      code: [46, 50]\n      result: [50, 51]\n', '      result: [46, 51]\n'),
    'a code outside the schema': ("      '0300': configuration-change\n", "      '0300': reboot\n"),
    'a legacy system shown connected': ('  payload-workstation:\n    connected: false\n', '  payload-workstation:\n    connected: true\n'),
    'a format source that is not filed': ('source: evidence/DE-2.8.3/delivery-legacy-log-format.md', 'source: evidence/DE-2.8.3/delivery-format.md'),
    'an intermediary on no conduit': ('copies the workstation\'s closed log file over conduit C4 each hour', 'copies the workstation\'s closed log file each hour'),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case does not match ot-telemetry.yaml exactly once'
        path = os.path.join(tmp, 'ot-telemetry.yaml')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ot_telemetry.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ot_telemetry.py')], capture_output=True, text=True)
if r.returncode:
    failed.append('the real register')
    print(r.stdout)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} broken registers rejected, and the real one accepted')
