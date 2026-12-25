"""Prove response_actions.py finds what breaks the endpoint response baseline.

The cases are notional machine actions and machines as Defender for Endpoint's API
returns them, dated in 2099 so no case depends on the demo clock.
Run from the repository root: python infra/endpoint/test_response_actions.py
"""
import datetime as dt, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from response_actions import findings  # noqa: E402

RESPONSE = yaml.safe_load(open(os.path.join(HERE, 'response.yaml'), encoding='utf-8'))
NOW = dt.datetime(2099, 3, 10, 12, 0, 0)
MACHINES = [
    {'id': 'm-dc', 'computerDnsName': 'dc-adds-01.kestrel.mil', 'rbacGroupName': 'KESTREL Tier 0', 'machineTags': ['KESTREL-T0']},
    {'id': 'm-idx', 'computerDnsName': 'dc-splunk-idx-01.kestrel.mil', 'rbacGroupName': 'KESTREL Production', 'machineTags': ['KESTREL-PROD']},
    {'id': 'm-app', 'computerDnsName': 'dc-app-01.kestrel.mil', 'rbacGroupName': 'KESTREL Production', 'machineTags': ['KESTREL-PROD']},
]


def act(mid, host, kind, at, who='analyst@kestrel.mil', status='Succeeded', comment=None):
    return {'machineId': mid, 'computerDnsName': host, 'type': kind, 'creationDateTimeUtc': at, 'requestor': who, 'status': status,
            'requestorComment': comment}


def kinds(actions, machines=MACHINES):
    return sorted(f['finding'] for f in findings(actions, machines, RESPONSE, 't0-', NOW))


CASES = [
    ('a responder acting on a domain controller', [act('m-dc', 'dc-adds-01', 'Isolate', '2099-03-10T09:00:00Z')], MACHINES, ['tier0-action']),
    ('a Tier 0 administrator acting on it', [act('m-dc', 'dc-adds-01', 'RunAntiVirusScan', '2099-03-10T09:00:00Z', who='t0-opritchard@kestrel.mil')], MACHINES, []),
    ('a failed attempt on Tier 0 is not an action taken', [act('m-dc', 'dc-adds-01', 'LiveResponse', '2099-03-10T09:00:00Z', status='Failed')], MACHINES, []),
    ('an isolation six days old', [act('m-idx', 'dc-splunk-idx-01', 'Isolate', '2099-03-04T09:00:00Z')], MACHINES, ['isolation-ageing']),
    ('an isolation released since', [act('m-idx', 'dc-splunk-idx-01', 'Isolate', '2099-03-01T09:00:00Z'),
                                     act('m-idx', 'dc-splunk-idx-01', 'Unisolate', '2099-03-05T09:00:00Z')], MACHINES, []),
    ('a fresh isolation', [act('m-app', 'dc-app-01', 'Isolate', '2099-03-09T09:00:00Z')], MACHINES, []),
    ('a live response session naming its incident', [act('m-app', 'dc-app-01', 'LiveResponse', '2099-03-10T09:00:00Z', comment='Collect volatile data for INC-2099-0042')], MACHINES, []),
    ('a live response session naming none', [act('m-app', 'dc-app-01', 'LiveResponse', '2099-03-10T09:00:00Z', comment='Quick look')], MACHINES, ['live-response-uncited']),
    ('a live response session naming a malformed key', [act('m-app', 'dc-app-01', 'LiveResponse', '2099-03-10T09:00:00Z', comment='INC-2099-42')], MACHINES, ['live-response-uncited']),
    ('a host left untagged', [], MACHINES + [{'id': 'm-new', 'computerDnsName': 'dc-new-01', 'rbacGroupName': 'Ungrouped devices (default)'}], ['ungrouped']),
    ('a host in a group KESTREL does not have', [], MACHINES + [{'id': 'm-x', 'computerDnsName': 'dc-x-01', 'rbacGroupName': 'Servers'}], ['unknown-group']),
]

failed = []
for name, actions, machines, want in CASES:
    got = kinds(actions, machines)
    if got != want:
        failed.append(f'{name}: expected {want}, got {got}')
    else:
        print(f'found {want or "nothing"}: {name}')
if failed:
    sys.exit('\n'.join(failed))
print(f'{len(CASES)} cases found as the response baseline requires')
