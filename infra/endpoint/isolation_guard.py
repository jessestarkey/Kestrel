"""Decide whether a Splunk SOAR playbook may isolate a host. DI-5.5.4, under IRP Section 5.

The isolation playbook calls this before it calls Defender for Endpoint's isolate API.
Microsoft scopes a user's token to device groups but not an application permission, so
the playbook's own identity could otherwise isolate any device. The guard reads the
machine record the API returns (computerDnsName, rbacGroupName, machineTags) and answers
with one of three decisions:
  isolate   the host's device group allows unattended isolation, which IRP Section 5
            allows only outside production
  approval  the playbook waits for the Security Team's approval in the playbook
  refuse    no playbook may isolate the host, and the reason says what to do instead
A host refuses when its device group is unknown or prohibited, when it carries the Tier 0
tag outside the Tier 0 group, or when the containment register prohibits the asset. The
containment register can only make a decision stricter, never looser.

Run: python infra/endpoint/isolation_guard.py machine.json [response.yaml] [containment.yaml]
It prints the decision as JSON and exits 0 for isolate, 3 for approval, and 4 for refuse.
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ORDER = {'automatic': 0, 'approval': 1, 'prohibited': 2}
DECISION = {'automatic': 'isolate', 'approval': 'approval', 'prohibited': 'refuse'}
EXIT = {'isolate': 0, 'approval': 3, 'refuse': 4}


def decide(machine, response, containment):
    host = str(machine.get('computerDnsName') or '').split('.')[0].lower()
    group = machine.get('rbacGroupName')
    tags = set(machine.get('machineTags') or [])
    groups = {g['name']: g for g in response.get('device_groups') or []}
    tier0 = next((g for g in groups.values() if g.get('rank') == 1), {})
    g = groups.get(group)
    if not host:
        return {'decision': 'refuse', 'host': host, 'reason': 'The machine record names no host'}
    if g is None:
        return {'decision': 'refuse', 'host': host, 'reason': f'{group!r} is not a KESTREL device group, so the host is treated as Tier 0'}
    if tier0.get('tag') in tags and group != tier0.get('name'):
        return {'decision': 'refuse', 'host': host, 'reason': f"The host carries the Tier 0 tag but sits in {group}, so a Tier 0 administrator acts on it"}
    level = g.get('playbook', 'prohibited')
    why = g.get('reason') or f"Its device group {group} allows it under the IRP row: {g.get('irp_row')}"
    asset = next((a for a in containment.get('assets') or [] if str(a.get('asset', '')).lower() == host), None)
    if asset and ORDER.get(asset.get('disposition'), 2) > ORDER.get(level, 2):
        level = asset.get('disposition') if asset.get('disposition') in ORDER else 'prohibited'
        why = f"The containment register sets {host} to {level}: {asset.get('instead') or asset.get('reason')}"
    out = {'decision': DECISION[level], 'host': host, 'device_group': group, 'reason': why}
    if level != 'prohibited':
        out['isolation_type'] = (response.get('actions') or {}).get('isolate', {}).get('isolation_type', 'Full')
    return out


def load(path, default):
    return yaml.safe_load(open(path or default, encoding='utf-8')) or {}


if __name__ == '__main__':
    args = sys.argv[1:] + [None] * 3
    if not args[0]:
        sys.exit(__doc__)
    machine = json.load(open(args[0], encoding='utf-8'))
    response = load(args[1], os.path.join(HERE, 'response.yaml'))
    containment = load(args[2], os.path.join(ROOT, 'infra', 'response', 'containment.yaml'))
    result = decide(machine, response, containment)
    print(json.dumps(result, indent=2))
    sys.exit(EXIT[result['decision']])
