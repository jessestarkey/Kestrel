"""Decide whether a Splunk SOAR playbook may quarantine a data center host in the fabric, or
release a quarantine. RS-3.2.1, under IRP Section 5 and isolation.yaml.

The aci-quarantine, aci-release, and workload-release steps call this before they act.
Every answer is one of two decisions, since both rows wait for the Security Team:
  approval  the playbook waits for approval from the approver named
  refuse    the reason names the containment used instead
A quarantine is refused for a segment isolation.yaml excludes, for an asset the
containment register prohibits, and for an address outside the segment named. A release
is refused until the incident lead's release is on the incident record.

Run: python infra/response/isolation_guard.py <action> <asset> <address> <segment> [released]
It prints the decision as JSON and exits 3 for approval and 4 for refuse.
"""
import ipaddress, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
EXIT = {'approval': 3, 'refuse': 4}
CONTAIN, RELEASE = 'aci-quarantine', {'aci-release', 'workload-release'}


def decide(action, asset, address, segment, released, iso, containment, segments):
    name = str(asset or '').strip().lower()
    if action not in RELEASE | {CONTAIN}:
        return {'decision': 'refuse', 'reason': f'{action!r} is not a fabric quarantine or release action'}
    if not name:
        return {'decision': 'refuse', 'reason': 'The request names no asset'}
    if action in RELEASE:
        if released is not True:
            return {'decision': 'refuse', 'asset': name, 'reason': "The incident lead's release is not on the incident record"}
        return {'decision': 'approval', 'asset': name, 'approver': 'The on-call ISSO or the ISSM',
                'reason': 'A release returns the host to its segment, so a person confirms eradication first'}
    fabric = iso['enforcement_points']['fabric']
    excluded = {e['segment']: e for e in fabric.get('excluded') or []}
    if segment in excluded:
        return {'decision': 'refuse', 'asset': name, 'reason': f"{segment}: {excluded[segment]['reason']}. {excluded[segment]['instead']}"}
    seg = next((s for s in segments if s['id'] == segment and s['site'] == 'data_center'), None)
    if seg is None:
        return {'decision': 'refuse', 'asset': name, 'reason': f'{segment!r} is not a data center segment'}
    try:
        inside = ipaddress.ip_address(address) in ipaddress.ip_network(seg['range'])
    except ValueError:
        inside = False
    if not inside:
        return {'decision': 'refuse', 'asset': name, 'reason': f'{address!r} is not an address in {segment}'}
    a = next((x for x in containment.get('assets') or [] if str(x.get('asset', '')).lower() == name), None)
    if a and a.get('disposition') == 'prohibited':
        return {'decision': 'refuse', 'asset': name, 'reason': a.get('instead') or a.get('reason')}
    return {'decision': 'approval', 'asset': name, 'group': f"{segment}{fabric['group_suffix']}",
            'approver': (a or {}).get('approver') or 'The ISSM',
            'reason': (a or {}).get('reason') or 'The containment register does not list this asset, so the ISSM approves'}


if __name__ == '__main__':
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    y = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
    out = decide(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], len(sys.argv) > 5 and sys.argv[5] == 'released',
                 y('infra', 'response', 'isolation.yaml'), y('infra', 'response', 'containment.yaml'),
                 y('infra', 'network', 'segments.yaml')['segments'])
    print(json.dumps(out, indent=2))
    sys.exit(EXIT[out['decision']])
