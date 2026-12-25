"""Prove check_indicators.py rejects a broken indicator register.

Each case edits a copy of indicators.yaml and expects the check to fail for its own
reason. Expiry cases are built from the demo clock, so they hold as it moves.
Run from the repository root: python infra/endpoint/test_check_indicators.py
"""
import datetime, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ORIG = open(os.path.join(HERE, 'indicators.yaml'), encoding='utf-8').read()
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
LAST = '    expires: 2030-09-30\n    approved_by: Security Team\n\n# Attributes'
CASES = {
    'a hash of the wrong length': ('    value: 3395856ce81f2b7382dee72602f798b642f14140\n', '    value: 3395856ce81f2b7382dee72602f798b642f1414\n', 'hex digits'),
    'an allow indicator': ('    action: BlockAndRemediate\n    severity: High\n', '    action: Allowed\n    severity: High\n', 'never allows'),
    'an internal address': ('    value: 203.0.113.66\n', '    value: 10.10.4.20\n', 'internal address'),
    'an address range': ('    value: 203.0.113.66\n', '    value: 203.0.113.0/24\n', 'takes no ranges'),
    'a wildcard domain': ('    value: kestrel-ioc-test.invalid\n', '    value: "*.kestrel-ioc-test.invalid"\n', 'without wildcards'),
    'an unknown source': ('reported by the CSSP\n    source: CSSP\n', 'reported by the CSSP\n    source: A forum post\n', 'source the register does not know'),
    'an indicator no one approved': ('    title: Network indicator test address\n    source: Test\n    # Renewed on 2029-09-12, when the Security Team re-ran the end-to-end block test.\n    expires: 2030-09-15\n    approved_by: Security Team\n',
                                     '    title: Network indicator test address\n    source: Test\n    # Renewed on 2029-09-12, when the Security Team re-ran the end-to-end block test.\n    expires: 2030-09-15\n    approved_by: Platform Team\n', 'approved by the Security Team'),
    'an expired indicator': (LAST, LAST.replace('2030-09-30', (clock - datetime.timedelta(days=1)).isoformat()), 'expired on'),
    'an indicator that escapes re-review': (LAST, LAST.replace('2030-09-30', (clock + datetime.timedelta(days=400)).isoformat()), 'escape re-review'),
    'a duplicate ID': ('  - id: IOC-F-0002\n', '  - id: IOC-F-0001\n', 'used twice'),
    'an attribute rule with no detection': ('  - id: IOC-A-0001\n', '  - id: IOC-A-0002\n', 'no Splunk detection'),
    'YARA rules sent nowhere': ('  delivered_to: ClamAV in the pipeline', '  delivered_to: Defender for Endpoint in the pipeline', 'YARA rules go to'),
    'a commercial API host': ('api: https://api-gov.securitycenter.microsoft.us/', 'api: https://api.securitycenter.microsoft.com/', 'GCC High and DoD API'),
    'a raised tenant limit': ('tenant_limit: 15000', 'tenant_limit: 30000', 'Microsoft sets at 15,000'),
}
check = os.path.join(HERE, 'check_indicators.py')
failed = []
for name, (old, new, expect) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches indicators.yaml'
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'indicators.yaml')
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, check, path], capture_output=True, text=True)
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check or failed for another reason')
print(f'{len(CASES)} broken cases rejected, each for its own reason')
