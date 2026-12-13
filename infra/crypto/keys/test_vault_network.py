"""Prove vault_network.py fails a vault whose network posture has drifted.

Run from the repository root: python infra/crypto/keys/test_vault_network.py
"""
import copy, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vault_network as vn  # noqa: E402

GOOD = {'properties': {
    'publicNetworkAccess': 'Disabled',
    'networkAcls': {'defaultAction': 'Deny', 'bypass': 'None'},
    'privateEndpointConnections': [{'privateLinkServiceConnectionState': {'status': 'Approved'}}],
}}
assert vn.problems('10.20.75.250', '10.20.75.250', GOOD) == [], 'a good vault must pass'
rb = yaml.safe_load(open(vn.RULEBASE, encoding='utf-8'))
assert len(vn.vaults(rb)) == 22 and ('kv-kestrel-plat-prod', '10.20.75.250') in vn.vaults(rb), 'every vault in the rule base is checked'


def drifted(path, value):
    s = copy.deepcopy(GOOD)
    node = s['properties']
    for k in path[:-1]:
        node = node[k]
    node[path[-1]] = value
    return s


CASES = {
    'a name resolving to a public address': ('10.20.75.250', '52.227.1.10', GOOD),
    'a name that does not resolve': ('10.20.75.250', None, GOOD),
    'settings that cannot be read': ('10.20.75.250', '10.20.75.250', None),
    'public network access left on': ('10.20.75.250', '10.20.75.250', drifted(['publicNetworkAccess'], 'Enabled')),
    'a firewall that allows by default': ('10.20.75.250', '10.20.75.250', drifted(['networkAcls', 'defaultAction'], 'Allow')),
    'a trusted-services exemption': ('10.20.75.250', '10.20.75.250', drifted(['networkAcls', 'bypass'], 'AzureServices')),
    'a second private endpoint': ('10.20.75.250', '10.20.75.250', drifted(['privateEndpointConnections'], GOOD['properties']['privateEndpointConnections'] * 2)),
    'a pending private endpoint': ('10.20.75.250', '10.20.75.250', drifted(['privateEndpointConnections'], [{'privateLinkServiceConnectionState': {'status': 'Pending'}}])),
}
missed = [n for n, args in CASES.items() if not vn.problems(*args)]
for n, args in CASES.items():
    print(f"{'rejected' if vn.problems(*args) else 'ACCEPTED'}: {n}")
if missed:
    sys.exit(f'{len(missed)} drifted vaults passed')
print(f'{len(CASES)} drifted vaults rejected')
