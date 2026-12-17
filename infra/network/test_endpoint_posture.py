"""Test endpoint_posture.py's decisions. NE-2.1.3.

Run from the repository root: python infra/network/test_endpoint_posture.py
"""
import ipaddress, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from endpoint_posture import problems, subnet

net = subnet('plat-prod')
CASES = {
    'the endpoint address': (['10.20.75.12'], 0),
    'no answer': ([], 1),
    'a public address': (['52.126.10.4'], 1),
    'another spoke': (['10.20.104.9'], 1),
    'one good and one public': (['10.20.75.12', '52.126.10.4'], 1),
}
failures = []
if net != ipaddress.ip_network('10.20.75.0/24'):
    failures.append(f"Platform Prod's endpoint subnet read as {net}")
if subnet('recovery-keys') != ipaddress.ip_network('10.20.176.0/25'):
    failures.append('the recovery keys subscription\'s endpoint subnet was not read from its own root')
for name, (answers, n) in CASES.items():
    got = len(problems(net, answers))
    if got != n:
        failures.append(f'{name}: {got} problems, expected {n}')
if failures:
    sys.exit('\n'.join(failures))
print(f'{len(CASES)} resolutions decided as expected')
