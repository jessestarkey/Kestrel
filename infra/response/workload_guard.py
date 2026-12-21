"""Decide whether a Splunk SOAR playbook may move a cloud workload into quarantine.
RS-3.1.1 and RS-3.1.3, under IRP Section 5.

The workload-quarantine step calls this with the asset's name before it tags the
workload's address into the Panorama quarantine group. Quarantine always waits for the
Security Team in the cloud, so the guard answers with one of two decisions:
  approval  the playbook waits for approval, and the request names the approver the
            containment register sets, or the ISSM for an asset it does not list
  refuse    the register prohibits the asset, and the reason names the manual containment
Every fleet asset is listed as prohibited, so it refuses, and so does an empty name.

Run: python infra/response/workload_guard.py <asset> [containment.yaml]
It prints the decision as JSON and exits 3 for approval and 4 for refuse.
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
EXIT = {'approval': 3, 'refuse': 4}
ROW = 'Move a cloud workload into a Panorama quarantine policy'


def decide(asset, containment):
    name = str(asset or '').strip().lower()
    if not name:
        return {'decision': 'refuse', 'reason': 'The request names no asset'}
    a = next((x for x in containment.get('assets') or [] if str(x.get('asset', '')).lower() == name), None)
    if a is None:
        return {'decision': 'approval', 'asset': name, 'approver': 'The ISSM',
                'reason': 'The containment register does not list this asset, so its disposition is undecided and the ISSM approves'}
    if a.get('disposition') != 'approval' or a.get('irp_row') != ROW:
        return {'decision': 'refuse', 'asset': name, 'reason': a.get('instead') or a.get('reason') or 'The register does not allow quarantine for this asset'}
    return {'decision': 'approval', 'asset': name, 'approver': a.get('approver'), 'reason': a.get('reason')}


if __name__ == '__main__':
    args = sys.argv[1:] + [None, None]
    if not args[0]:
        sys.exit(__doc__)
    reg = yaml.safe_load(open(args[1] or os.path.join(HERE, 'containment.yaml'), encoding='utf-8'))
    out = decide(args[0], reg)
    print(json.dumps(out, indent=2))
    sys.exit(EXIT[out['decision']])
