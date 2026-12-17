"""Test network_drift.py on plan JSON shaped as OpenTofu writes it. NE-1.1.4.

Run from the repository root: python infra/pipeline/scripts/test_network_drift.py
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, 'network_drift.py')


def change(addr, actions):
    return {'address': addr, 'change': {'actions': actions}}


CLEAN = {'format_version': '1.2', 'resource_changes': [change('panos_security_policy.rules', ['no-op'])]}
CASES = {
    'a rule edited on Panorama': ({'resource_drift': [change('panos_security_policy.rules', ['update'])],
                                   'resource_changes': [change('panos_security_policy.rules', ['update'])]}, 1, 2),
    'an address object deleted on the device': ({'resource_changes': [change('panos_addresses.kestrel', ['create'])]}, 1, 1),
    'an endpoint group replaced': ({'resource_changes': [change('aci_application_epg.segment["dc-mgmt"]', ['delete', 'create'])]}, 1, 1),
    'a data source read only': ({'resource_changes': [change('data.aci_tenant.common', ['read'])]}, 0, 0),
    'nothing changed': (CLEAN, 0, 0),
}
failures = []
with tempfile.TemporaryDirectory() as d:
    for name, (plan, code, count) in CASES.items():
        p = os.path.join(d, 'plan.json')
        rep = os.path.join(d, 'report.json')
        json.dump(plan, open(p, 'w', encoding='utf-8'))
        r = subprocess.run([sys.executable, SCRIPT, f'panorama={p}', '--report', rep], capture_output=True, text=True)
        got = len(json.load(open(rep, encoding='utf-8'))['panorama'])
        if r.returncode != code or got != count:
            failures.append(f'{name}: exit {r.returncode} with {got} findings, expected exit {code} with {count}')
        else:
            print(f'decided: {name}')
if failures:
    sys.exit('\n'.join(failures))
print(f'{len(CASES)} plans decided as expected')
