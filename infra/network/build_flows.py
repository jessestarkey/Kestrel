"""Build each spoke's NSG rules and each app's namespace from flows.yaml. NE-1.5.2.

Writes infra/network/nsg-rules.yaml, which the spoke root reads, and one namespace file
per app under infra/kubernetes/namespaces/<spoke>/. A spoke's inbound rules come from
three places: the platform's own needs, the flows between its subnets, and the rule
base's allow rules into it, so an NSG never admits a flow the hub firewall refuses.
With --check, it fails if a committed file differs from what it would write.

Run from the repository root: python infra/network/build_flows.py [--check]
"""
import glob, ipaddress, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
NL = chr(10)
FLOWS = yaml.safe_load(open(os.path.join(HERE, 'flows.yaml'), encoding='utf-8'))
RB = yaml.safe_load(open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
BASELINE = open(os.path.join(ROOT, 'infra', 'kubernetes', 'baseline', 'namespace.yaml'), encoding='utf-8').read()
NSG_OUT = os.path.join(HERE, 'nsg-rules.yaml')
NS_DIR = os.path.join(ROOT, 'infra', 'kubernetes', 'namespaces')
SERVICE_TAGS = {'AzureLoadBalancer', 'GatewayManager', 'VirtualNetwork', 'Internet'}


def spoke_subnets():
    out = {}
    for f in glob.glob(os.path.join(ROOT, 'infra', 'landing-zone', 'spokes', '*.tfvars')):
        t = open(f, encoding='utf-8').read()
        name = re.search(r'^name\s*=\s*"([^"]+)"', t, re.M)
        block = re.search(r'^subnets = \{(.*?)^\}', t, re.M | re.S)
        if name and block:
            out[name.group(1)] = dict(re.findall(r'^\s*"?([\w-]+)"?\s*=\s*"([\d./]+)"', block.group(1), re.M))
    rk = os.path.join(ROOT, 'infra', 'landing-zone', 'recovery-keys', 'kestrel.auto.tfvars')
    pe = re.search(r'^private_endpoint_prefix\s*=\s*"([\d./]+)"', open(rk, encoding='utf-8').read(), re.M)
    out['recovery-keys'] = {'private-endpoints': pe.group(1)}
    return out


SUBNETS = spoke_subnets()


def resolve(name, spoke):
    """A flow endpoint's address prefixes, seen from inside the given spoke."""
    if name == '*' or name == 'any':
        return ['*']
    if name in SERVICE_TAGS:
        return [name]
    if name == 'pod_cidr':
        return [FLOWS['pod_cidr']]
    if name in SUBNETS.get(spoke, {}):
        return [SUBNETS[spoke][name]]
    if name in RB['addresses']:
        return [RB['addresses'][name]]
    raise SystemExit(f'{spoke}: {name} is neither a subnet of this spoke nor a rule base address')


def port_groups(names):
    """Group ports by protocol, as one NSG rule per protocol needs."""
    groups = {}
    for n in names:
        for p in (FLOWS['ports'][n] if n in FLOWS['ports'] else [n]):
            proto, rng = p.split('/')
            groups.setdefault({'tcp': 'Tcp', 'udp': 'Udp', 'icmp': 'Icmp', '*': '*'}[proto], []).append(rng)
    return {k: sorted(set(v), key=str) for k, v in sorted(groups.items())}


def within(prefix, space):
    return prefix != '*' and ipaddress.ip_network(prefix).subnet_of(ipaddress.ip_network(space))


def vault_endpoints(spoke):
    """The vaults whose private endpoints sit in this spoke's endpoint subnet, by name."""
    pe = SUBNETS.get(spoke, {}).get('private-endpoints')
    return sorted((n, a) for n, a in RB['addresses'].items() if n.startswith('kv-') and pe and within(a, pe))


def nsg_rules():
    out = {}
    space = {n: RB['addresses'][n] for n in SUBNETS if n in RB['addresses']}
    for spoke in sorted(SUBNETS):
        cfg = FLOWS['spokes'].get(spoke, {})
        rules, prio = [], {'vault': 100, 'platform': 150, 'internal': 200, 'firewall': 300}

        def add(kind, name, src, dst, ports, cites):
            for proto, rng in port_groups(ports).items():
                rules.append({'name': f"{name}-{proto.lower().replace('*', 'any')}", 'priority': prio[kind],
                              'protocol': proto, 'sources': src, 'destinations': dst, 'ports': rng, 'cites': cites})
                prio[kind] += 1

        for name, ip in vault_endpoints(spoke):
            src = set()
            if name == f'kv-kestrel-{spoke}':
                for f in cfg.get('internal', []):
                    if f['to'] == 'private-endpoints' and 'ssl' in f['ports']:
                        src |= {SUBNETS[spoke][s] for s in f['from']}
            for r in RB['rules']:
                if r['action'] == 'allow' and name in r['destination']:
                    src |= {p for s in r['source'] for p in resolve(s, spoke)}
            add('vault', f'vault-{name}-admit', sorted(src), [ip], ['ssl'], 'DA-3.11.1')
            rules.append({'name': f'vault-{name}-deny-any', 'priority': prio['vault'], 'protocol': '*',
                          'sources': ['*'], 'destinations': [ip], 'ports': ['*'], 'cites': 'DA-3.11.1',
                          'access': 'Deny'})
            prio['vault'] += 1

        for r in FLOWS['platform_rules']['all_subnets']:
            add('platform', r['name'], resolve(r['source'], spoke), ['*'], r['ports'], 'platform')
        if 'aks' in SUBNETS[spoke]:
            for r in FLOWS['platform_rules']['aks']:
                src = SUBNETS[spoke]['aks'] if r['source'] == 'subnet' else FLOWS['pod_cidr']
                dst = FLOWS['pod_cidr'] if r.get('destination') == 'pod_cidr' else SUBNETS[spoke]['aks']
                add('platform', r['name'], [src], [dst], r['ports'], 'platform')
        if cfg.get('application_gateway'):
            for r in FLOWS['platform_rules']['application_gateway']:
                add('platform', r['name'], [r['source']], [SUBNETS[spoke][cfg['application_gateway']]], r['ports'], 'platform')
        for i, f in enumerate(cfg.get('internal', [])):
            src = [SUBNETS[spoke][s] for s in f['from']]
            add('internal', f"internal-{i + 1}-to-{f['to']}", src, [SUBNETS[spoke][f['to']]], f['ports'], f['serves'])
        for r in RB['rules']:
            if r['action'] != 'allow' or spoke not in r['to']:
                continue
            dst = [p for d in r['destination'] for p in resolve(d, spoke) if within(p, space[spoke])]
            src = sorted({p for s in r['source'] for p in resolve(s, spoke)})
            if dst:
                add('firewall', f"fw-{r['name']}", src, dst, r['applications'], ', '.join(r['flows']))
        out[spoke] = rules
    return out


def slug(text):
    # Kubernetes label values allow only letters, digits, dashes, dots, and underscores.
    return re.sub('[^a-z0-9]+', '-', text.lower()).strip('-')


def policy(name, ns, spec):
    return yaml.safe_dump({'apiVersion': 'networking.k8s.io/v1', 'kind': 'NetworkPolicy',
                           'metadata': {'name': name, 'namespace': ns}, 'spec': spec}, sort_keys=False)


def k8s_ports(names):
    return [{'protocol': proto.upper(), 'port': int(rng) if rng.isdigit() else rng}
            for proto, rngs in port_groups(names).items() for rng in rngs]


def namespace(spoke, cfg, app):
    ns = app['name']
    labels = {'kestrel.mil/team': slug(cfg['team']), 'kestrel.mil/environment': cfg['environment'], 'kestrel.mil/app': ns}
    if cfg.get('payload_vendor'):
        labels['kestrel.mil/payload-vendor'] = slug(cfg['payload_vendor'])
    head = (f"# {app['serves']}, in {spoke}. Generated by infra/network/build_flows.py from flows.yaml:" + NL +
            '# do not edit. NE-1.5.2. The baseline denies all traffic both ways, and the policies' + NL +
            '# after it allow only the flows the app maps.' + NL)
    body = BASELINE[BASELINE.index('apiVersion:'):].replace('name: workload', f'name: {ns}').replace('namespace: workload', f'namespace: {ns}')
    label_text = ''.join(f'    {k}: {v}' + NL for k, v in labels.items())
    body = body.replace('  labels:' + NL, '  labels:' + NL + label_text, 1)
    docs = []
    for src in app.get('ingress', []):
        peer = 'aks-istio-ingress' if src == 'gateway' else src
        docs.append(policy(f'allow-from-{peer}', ns, {'podSelector': {}, 'policyTypes': ['Ingress'], 'ingress': [
            {'from': [{'namespaceSelector': {'matchLabels': {'kubernetes.io/metadata.name': peer}}}], 'ports': k8s_ports(['app'])}]}))
    apps = {a['name'] for a in cfg['apps']}
    targets = [e['to'] for e in app.get('egress', [])]
    for e in app.get('egress', []):
        name = f"allow-to-{e['to']}" + ('-' + '-'.join(e['ports']) if targets.count(e['to']) > 1 else '')
        if e['to'] in apps:
            to = [{'namespaceSelector': {'matchLabels': {'kubernetes.io/metadata.name': e['to']}}}]
        else:
            to = [{'ipBlock': {'cidr': p}} for p in resolve(e['to'], spoke)]
        docs.append(policy(name, ns, {'podSelector': {}, 'policyTypes': ['Egress'], 'egress': [{'to': to, 'ports': k8s_ports(e['ports'])}]}))
    return head + body.rstrip() + NL + ''.join('---' + NL + d for d in docs)


def outputs():
    files = {NSG_OUT: '# Generated by infra/network/build_flows.py from flows.yaml and rulebase.yaml: do not' + NL +
             '# edit. Each spoke' + chr(39) + 's NSG inbound rules, which the spoke root reads. NE-1.5.2.' + NL +
             yaml.safe_dump(nsg_rules(), sort_keys=False, width=200)}
    for spoke, cfg in FLOWS['spokes'].items():
        for app in cfg.get('apps', []):
            if not app.get('manifest'):
                files[os.path.join(NS_DIR, spoke, app['name'] + '.yaml')] = namespace(spoke, cfg, app)
    return files


files = outputs()
if '--check' in sys.argv:
    stale = [p for p, t in files.items() if not os.path.exists(p) or open(p, encoding='utf-8').read() != t]
    extra = [p for p in glob.glob(os.path.join(NS_DIR, '*', '*.yaml')) if p not in files]
    if stale or extra:
        sys.exit('stale or stray generated files: ' + ', '.join(os.path.relpath(p, ROOT) for p in stale + extra) + ' (run python infra/network/build_flows.py)')
    print(f'{len(files) - 1} namespaces and every spoke' + chr(39) + 's NSG rules match flows.yaml')
else:
    for p in glob.glob(os.path.join(NS_DIR, '*', '*.yaml')):
        if p not in files:
            os.remove(p)
    for p, t in files.items():
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8', newline=NL).write(t)
    print(f'wrote {len(files) - 1} namespaces and NSG rules for {len(nsg_rules())} spokes')
