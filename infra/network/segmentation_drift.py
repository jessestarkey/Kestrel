"""Compare the deployed segmentation rules with the approved-flow baseline. NE-1.5.5,
under CMP Section 8.

The segmentation-drift job exports every spoke's network security group and every
production cluster's network policies (infra/pipeline/scripts/segmentation_export.py),
and passes them here. The baseline is nsg-rules.yaml, with the spoke module's final
deny-all-inbound rule, and the namespace manifests under infra/kubernetes/namespaces,
all of which build_flows.py writes from flows.yaml. A finding is one of these:

  unapproved-rule    an inbound allow rule the baseline does not hold
  widened-rule       a baseline rule now admitting a source, destination, port, or
                     protocol it was not approved for, or a deny turned to an allow
  missing-deny       a baseline deny rule, or the final deny-all-inbound rule, gone
  missing-rule       a baseline allow rule gone, which breaks a flow but opens nothing
  unapproved-policy  a network policy in an app namespace the baseline does not hold
  changed-policy     a baseline network policy whose rules differ
  missing-policy     a baseline network policy gone, the default-deny ones included
  unread             a spoke or cluster the job could not read

Every kind but missing-rule fails the job. A drift is put right by reverting through the
change process, or by merging the change into flows.yaml if it was approved.

Usage: python segmentation_drift.py --nsgs F [--policies SPOKE=F ...] [--report out.json]
"""
import glob, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DENY_ALL = {'name': 'deny-all-inbound', 'priority': 4096, 'protocol': '*', 'sources': ['*'],
            'destinations': ['*'], 'ports': ['*'], 'access': 'Deny'}
SEVERITY = {'unapproved-rule': 'high', 'widened-rule': 'high', 'missing-deny': 'high', 'missing-rule': 'low',
            'unapproved-policy': 'high', 'changed-policy': 'high', 'missing-policy': 'high', 'unread': 'medium'}


def baseline_rules(nsg_rules):
    """Each spoke's approved inbound rules, by name."""
    out = {}
    for spoke, rules in nsg_rules.items():
        out[spoke] = {r['name']: dict(r, access=r.get('access', 'Allow')) for r in rules}
        out[spoke][DENY_ALL['name']] = dict(DENY_ALL)
    return out


def live_rule(r):
    """An ARM security rule in the baseline's shape."""
    p = r.get('properties', r)

    def both(one, many):
        return sorted(p.get(many) or ([p[one]] if p.get(one) else []))
    return {'name': r['name'], 'priority': p.get('priority'), 'protocol': p.get('protocol'), 'access': p.get('access'),
            'direction': p.get('direction', 'Inbound'),
            'sources': both('sourceAddressPrefix', 'sourceAddressPrefixes'),
            'destinations': both('destinationAddressPrefix', 'destinationAddressPrefixes'),
            'ports': both('destinationPortRange', 'destinationPortRanges')}


def wider(live, base):
    """What a live rule admits beyond its approved form."""
    out = []
    if live['access'] == 'Allow' and base['access'] == 'Deny':
        return ['a deny turned to an allow']
    if live['access'] == 'Deny':
        return []
    for field in ('sources', 'destinations', 'ports'):
        extra = sorted(set(live[field]) - set(map(str, base[field])))
        if extra:
            out.append(f"{field} {', '.join(extra)}")
    if base['protocol'] != '*' and live['protocol'] != base['protocol']:
        out.append(f"protocol {live['protocol']}")
    if live['priority'] != base['priority']:
        out.append(f"priority {base['priority']} moved to {live['priority']}")
    return out


def nsg_findings(nsgs, base):
    found, seen = [], set()
    for nsg in nsgs:
        spoke = nsg['name'][len('nsg-'):] if nsg.get('name', '').startswith('nsg-') else None
        if spoke not in base:
            continue
        seen.add(spoke)
        approved = base[spoke]
        live = {r['name']: live_rule(r) for r in (nsg.get('properties') or {}).get('securityRules', [])}
        for name, r in live.items():
            if r['direction'] != 'Inbound':
                continue
            if name not in approved:
                if r['access'] == 'Allow':
                    found.append({'kind': 'unapproved-rule', 'spoke': spoke, 'object': name,
                                  'detail': f"admits {', '.join(r['sources'])} to {', '.join(r['destinations'])} on {', '.join(r['ports'])}"})
                continue
            w = wider(r, approved[name])
            if w:
                kind = 'missing-deny' if approved[name]['access'] == 'Deny' and r['access'] == 'Allow' else 'widened-rule'
                found.append({'kind': kind, 'spoke': spoke, 'object': name, 'detail': '; '.join(w)})
        for name, b in approved.items():
            if name not in live:
                kind = 'missing-deny' if b['access'] == 'Deny' else 'missing-rule'
                found.append({'kind': kind, 'spoke': spoke, 'object': name, 'detail': 'not deployed'})
    for spoke in sorted(set(base) - seen):
        found.append({'kind': 'unread', 'spoke': spoke, 'object': f'nsg-{spoke}', 'detail': 'the export holds no network security group for this spoke'})
    return found


def baseline_policies(ns_dir, spoke):
    """The approved network policies in one spoke's cluster, by namespace and name."""
    out = {}
    for path in glob.glob(os.path.join(ns_dir, spoke, '*.yaml')):
        for doc in yaml.safe_load_all(open(path, encoding='utf-8')):
            if doc and doc.get('kind') == 'NetworkPolicy':
                out[(doc['metadata']['namespace'], doc['metadata']['name'])] = doc.get('spec') or {}
    return out


def canon(spec):
    return json.dumps(spec or {}, sort_keys=True, default=str)


def policy_findings(spoke, live_items, base):
    found = []
    namespaces = {ns for ns, _ in base}
    live = {(p['metadata']['namespace'], p['metadata']['name']): p.get('spec') or {} for p in live_items}
    for key, spec in live.items():
        if key[0] not in namespaces:
            continue
        if key not in base:
            found.append({'kind': 'unapproved-policy', 'spoke': spoke, 'object': '/'.join(key), 'detail': 'not in the baseline'})
        elif canon(spec) != canon(base[key]):
            found.append({'kind': 'changed-policy', 'spoke': spoke, 'object': '/'.join(key), 'detail': 'its rules differ from the baseline'})
    for key in base:
        if key not in live:
            found.append({'kind': 'missing-policy', 'spoke': spoke, 'object': '/'.join(key), 'detail': 'not deployed'})
    return found


def run(nsgs, policies, nsg_rules, ns_dir):
    found = nsg_findings(nsgs, baseline_rules(nsg_rules))
    for spoke, items in sorted(policies.items()):
        found += policy_findings(spoke, items, baseline_policies(ns_dir, spoke))
    for f in found:
        f['severity'] = SEVERITY[f['kind']]
    return found


def main(argv):
    def take(flag, many=False):
        vals = [argv[i + 1] for i, a in enumerate(argv) if a == flag]
        return vals if many else (vals[0] if vals else None)
    if not take('--nsgs'):
        sys.exit(__doc__.strip().splitlines()[-1])
    nsgs = json.load(open(take('--nsgs'), encoding='utf-8'))['items']
    policies = {}
    for arg in take('--policies', many=True):
        spoke, _, path = arg.partition('=')
        policies[spoke] = json.load(open(path, encoding='utf-8'))['items']
    nsg_rules = yaml.safe_load(open(os.environ.get('SEGMENTATION_NSG_RULES') or os.path.join(HERE, 'nsg-rules.yaml'), encoding='utf-8'))
    ns_dir = os.environ.get('SEGMENTATION_NAMESPACES') or os.path.join(ROOT, 'infra', 'kubernetes', 'namespaces')
    found = run(nsgs, policies, nsg_rules, ns_dir)
    if take('--report'):
        json.dump({'findings': found, 'spokes_read': sorted({n['name'][4:] for n in nsgs}), 'clusters_read': sorted(policies)},
                  open(take('--report'), 'w', encoding='utf-8'), indent=1)
    for f in found:
        print(f"{f['severity']}: {f['spoke']}: {f['kind']}: {f['object']}: {f['detail']}")
    failing = [f for f in found if f['kind'] != 'missing-rule']
    print(f'{len(nsgs)} network security groups and {len(policies)} clusters compared, {len(failing)} findings that fail the scan')
    return 1 if failing else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
