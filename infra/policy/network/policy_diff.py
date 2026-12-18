"""Show a reviewer every network policy rule a merge request adds, broadens, or removes.
AP-2.17.2, under ASP Section 3.

The policy gate's network-policy-diff job runs this on any merge request that changes the
approved namespaces (infra/kubernetes/namespaces/) or the flow map they are generated
from. It compares the namespaces at the merge base with those in the merge request, rule
by rule. A rule is a direction, one peer, and one port set, so a rule that gains a peer
or loses its port limit shows as its own line.

  added      a new rule, or a new policy
  broadened  an added rule that admits any peer, every namespace, any port, or an address
             range wider than a /24, or a default-deny policy that changed or went away
  removed    a rule or a policy that is gone, which narrows access

The diff goes to the reviewers, the Platform Team and the Security Team under the code
owners file, rather than blocking. A rule engine cannot tell a legitimate new flow from an
over-permissive one. The job exits 3 when anything was added or broadened, which the
pipeline shows as a warning, and 0 otherwise.

  python policy_diff.py BASE_DIR HEAD_DIR [--report network-policy-diff.md]
"""
import glob, ipaddress, json, os, sys
import yaml


def policies(d):
    out = {}
    for path in glob.glob(os.path.join(d, '*', '*.yaml')):
        with open(path, encoding='utf-8') as f:
            docs = list(yaml.safe_load_all(f))
        for doc in docs:
            if doc and doc.get('kind') in ('NetworkPolicy', 'CiliumNetworkPolicy'):
                env = os.path.basename(os.path.dirname(path))
                out[(env, doc['metadata']['namespace'], doc['metadata']['name'])] = doc
    return out


def rules(p):
    """Each (direction, selector, peer, ports) a policy allows, as comparable strings."""
    spec = p.get('spec') or {}
    sel = json.dumps(spec.get('podSelector', spec.get('endpointSelector')), sort_keys=True)
    out = set()
    for direction, peer_key in (('ingress', 'from'), ('egress', 'to')):
        for r in spec.get(direction) or []:
            peers = r.get(peer_key) or [None]
            ports = json.dumps(r.get('ports'), sort_keys=True)
            for peer in peers:
                out.add((direction, sel, json.dumps(peer, sort_keys=True), ports))
    return out


def default_deny(p):
    s = p.get('spec') or {}
    return s.get('podSelector') == {} and not s.get('ingress') and not s.get('egress')


def broad(rule):
    _, _, peer, ports = rule
    peer = json.loads(peer)
    if peer is None or ports == 'null':
        return True
    if peer.get('namespaceSelector') == {}:
        return True
    cidr = (peer.get('ipBlock') or {}).get('cidr')
    return bool(cidr) and ipaddress.ip_network(cidr, strict=False).prefixlen < 24


def diff(base, head):
    b, h = policies(base), policies(head)
    out = []
    for key in sorted(set(b) | set(h)):
        old, new = b.get(key), h.get(key)
        if old and default_deny(old) and (not new or not default_deny(new)):
            out.append(('broadened', key, 'the default-deny policy changed or was removed'))
            continue
        ro, rn = rules(old) if old else set(), rules(new) if new else set()
        for r in sorted(rn - ro):
            out.append(('broadened' if broad(r) else 'added', key, f'{r[0]} peer {r[2]} ports {r[3]}'))
        for r in sorted(ro - rn):
            out.append(('removed', key, f'{r[0]} peer {r[2]} ports {r[3]}'))
    return out


def markdown(changes):
    if not changes:
        return '# Network policy changes\n\nNo rule was added, broadened, or removed.\n'
    lines = ['# Network policy changes', '', 'Each added or broadened rule widens a flow. Approve it only if Communication Requirements Mapping (NE-1.5) records the flow.', '',
             '| Change | Environment | Namespace | Policy | Rule |', '|---|---|---|---|---|']
    order = {'broadened': 0, 'added': 1, 'removed': 2}
    for kind, (env, ns, name), what in sorted(changes, key=lambda c: (order[c[0]], c[1])):
        lines.append(f'| {kind} | {env} | {ns} | {name} | {what} |')
    return '\n'.join(lines) + '\n'


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    changes = diff(argv[0], argv[1])
    o = dict(zip(argv[2::2], argv[3::2]))
    text = markdown(changes)
    if '--report' in o:
        open(o['--report'], 'w', encoding='utf-8').write(text)
    print(text)
    sys.exit(3 if any(c[0] in ('added', 'broadened') for c in changes) else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
