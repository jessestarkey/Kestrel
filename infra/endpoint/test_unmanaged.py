"""Prove unmanaged.py sorts discovered devices correctly. DI-5.4.9.

Each case is a discovered device and the result the reconciliation must give it.
Run from the repository root: python infra/endpoint/test_unmanaged.py
"""
import json, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import unmanaged  # noqa: E402

expected = unmanaged.expected_sensor_hosts(os.path.join(HERE, 'coverage.yaml'),
                                           os.path.join(os.path.dirname(os.path.dirname(HERE)), 'infra', 'ansible', 'inventories', 'datacenter', 'hosts.yml'))
inventory = [{'name': 'dc-adds-01'}, {'name': 'dc-kvm-01-bmc', 'ip': '10.10.250.11'}, {'name': 'dc-nios-gm-01'}]
CASES = [
    ('an onboarded host', {'DeviceName': 'dc-splunk-idx-01.kestrel.mil', 'OnboardingStatus': 'Onboarded'}, None),
    ('a domain controller whose sensor is missing', {'DeviceName': 'dc-adds-01.kestrel.mil', 'OnboardingStatus': 'Can be onboarded'}, 'coverage-gap'),
    ('a server in a class that onboards, absent from Assets', {'DeviceName': 'dc-app-02', 'OnboardingStatus': 'Can be onboarded'}, 'coverage-gap'),
    ('a management controller recorded by address', {'DeviceName': '', 'IPAddress': '10.10.250.11', 'OnboardingStatus': 'Unsupported'}, 'recorded'),
    ('the Grid Master, recorded by name', {'DeviceName': 'DC-NIOS-GM-01', 'OnboardingStatus': 'Unsupported'}, 'recorded'),
    ('an unknown laptop', {'DeviceName': 'DESKTOP-7Q2K', 'IPAddress': '10.10.4.77', 'OnboardingStatus': 'Can be onboarded'}, 'unrecorded'),
    ('an unknown device with no name', {'IPAddress': '10.10.4.78', 'OnboardingStatus': 'Insufficient info'}, 'unrecorded'),
]
failed = []
for name, device, want in CASES:
    got = unmanaged.reconcile([device], inventory, expected, '2099-01-01T00:00:00Z')
    res = got[0]['result'] if got else None
    ok = res == want
    failed += [] if ok else [name]
    print(f"{'ok' if ok else 'WRONG'}: {name}" + ('' if ok else f' gave {res}, not {want}'))

# The run writes only the devices that need reconciliation, and a run line.
tmp = tempfile.mkdtemp()
try:
    d, i, out = (os.path.join(tmp, n) for n in ('d.json', 'i.json', 'out.json'))
    json.dump({'Results': [c[1] for c in CASES]}, open(d, 'w', encoding='utf-8'))
    json.dump(inventory, open(i, 'w', encoding='utf-8'))
    unmanaged.main([out, '--discovered', d, '--inventory', i, '--now', '2099-01-01T00:00:00Z'])
    lines = [json.loads(x) for x in open(out, encoding='utf-8')]
    if [x['result'] for x in lines if x['kind'] == 'device'] != ['coverage-gap', 'coverage-gap', 'unrecorded', 'unrecorded'] or lines[-1] != {
            'time': '2099-01-01T00:00:00Z', 'kind': 'run', 'devices': 6, 'findings': 4}:
        failed.append('the run file')
        print('WRONG: the run file', lines)
finally:
    shutil.rmtree(tmp)
if failed:
    sys.exit(f'{len(failed)} cases sorted wrongly')
print(f'{len(CASES)} devices sorted, and the run file holds only the findings')
