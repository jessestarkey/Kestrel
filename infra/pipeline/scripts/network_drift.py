"""Report drift between the network devices' live configuration and the repository.
NE-1.1.4, under CMP Section 8.

The network-drift job plans each network root (Panorama's rule base and the ACI
fabric's policy) against the live devices with the committed code, and passes each
plan's JSON here. Drift is any change the plan would make, and any resource OpenTofu saw
change outside it since the last apply (resource_drift). Either means a device's live
configuration no longer matches the approved baseline, so the job fails and Splunk
raises a finding from the job event.

Usage: python3.12 infra/pipeline/scripts/network_drift.py <root>=<plan.json> ... [--report out.json]
"""
import json, sys

IGNORED = {'no-op', 'read'}


def drift(plan):
    """Each drifted or changing resource in one plan, as (address, actions, where)."""
    out = []
    for r in plan.get('resource_drift', []):
        out.append((r['address'], r['change']['actions'], 'changed outside OpenTofu'))
    for r in plan.get('resource_changes', []):
        acts = r['change']['actions']
        if not set(acts) <= IGNORED:
            out.append((r['address'], acts, 'differs from the repository'))
    return out


def main(argv):
    report_path = None
    if '--report' in argv:
        i = argv.index('--report')
        report_path = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if not argv:
        sys.exit('name at least one root=plan.json')
    report, total = {}, 0
    for arg in argv:
        root, _, path = arg.partition('=')
        found = drift(json.load(open(path, encoding='utf-8')))
        report[root] = [{'address': a, 'actions': x, 'finding': w} for a, x, w in found]
        total += len(found)
        for a, x, w in found:
            print(f'{root}: {a} {"/".join(x)}, {w}')
    if report_path:
        json.dump(report, open(report_path, 'w', encoding='utf-8'), indent=2)
    print(f'{total} drifted resources across {len(argv)} network roots')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
