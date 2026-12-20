"""Prove isolation_guard.py lets a playbook isolate only where IRP Section 5 allows.

Each case is a machine record as Defender for Endpoint's API returns it, and the
decision the guard must reach. Run from the repository root:
    python infra/endpoint/test_isolation_guard.py
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from isolation_guard import decide  # noqa: E402

RESPONSE = yaml.safe_load(open(os.path.join(HERE, 'response.yaml'), encoding='utf-8'))
CONTAINMENT = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'response', 'containment.yaml'), encoding='utf-8'))
# A notional dev/test host, and the containment register made to prohibit it.
STRICT = {'assets': [{'asset': 'dt-build-07', 'disposition': 'prohibited', 'reason': 'Holds the only copy of a test fixture', 'instead': 'Stop its workload'}]}
LOOSE = {'assets': [{'asset': 'dc-splunk-idx-01', 'disposition': 'automatic', 'reason': 'Notional'}]}


def m(host, group, tags=()):
    return {'computerDnsName': f'{host}.kestrel.mil', 'rbacGroupName': group, 'machineTags': list(tags)}


CASES = [
    ('a domain controller in Tier 0', m('dc-adds-01', 'KESTREL Tier 0', ['KESTREL-T0']), CONTAINMENT, 'refuse'),
    ('a production indexer', m('dc-splunk-idx-01', 'KESTREL Production', ['KESTREL-PROD']), CONTAINMENT, 'approval'),
    ('a non-production host', m('dt-build-07', 'KESTREL Non-Production', ['KESTREL-NONPROD']), CONTAINMENT, 'isolate'),
    ('an untagged device', m('unknown-01', 'Ungrouped devices (default)'), CONTAINMENT, 'refuse'),
    ('a group KESTREL does not have', m('dc-app-01', 'Servers'), CONTAINMENT, 'refuse'),
    ('a Tier 0 tag outside the Tier 0 group', m('dc-ca-01', 'KESTREL Production', ['KESTREL-T0']), CONTAINMENT, 'refuse'),
    ('a non-production host the register prohibits', m('dt-build-07', 'KESTREL Non-Production', ['KESTREL-NONPROD']), STRICT, 'refuse'),
    ('a register that tries to loosen production', m('dc-splunk-idx-01', 'KESTREL Production', ['KESTREL-PROD']), LOOSE, 'approval'),
    ('a hub firewall the register prohibits', m('vm-hub-fw1', 'KESTREL Production', ['KESTREL-PROD']), CONTAINMENT, 'refuse'),
    ('a record with no host', {'rbacGroupName': 'KESTREL Non-Production'}, CONTAINMENT, 'refuse'),
]

failed = []
for name, machine, containment, want in CASES:
    got = decide(machine, RESPONSE, containment)
    if got['decision'] != want or not got.get('reason'):
        failed.append(f"{name}: expected {want}, got {got}")
    else:
        print(f'{want}: {name}')
    if got['decision'] != 'refuse' and got.get('isolation_type') != 'Full':
        failed.append(f'{name}: isolation must be full')
if failed:
    sys.exit('\n'.join(failed))
print(f'{len(CASES)} machine records decided as IRP Section 5 allows')
