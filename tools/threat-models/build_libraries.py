"""Build the threat model libraries' boundaries and node pools from KESTREL's code.

The boundary and shared runtime libraries describe what the landing zone, the flow
baseline, and the segment plan build, so a model copies a boundary that exists. This
script writes the generated files. The perimeters, the hosts and desktops, the technical
assets, and the data assets are written by hand, and check_libraries.py tests them all.

Generated:
  06-boundaries-lib/02-cloud-networks.yml      the hub and every spoke, with their subnets
  06-boundaries-lib/03-clusters-and-namespaces.yml  every AKS cluster and its namespaces
  06-boundaries-lib/04-on-premises-segments.yml     the data center and alternate site segments
  07-shared-runtimes-lib/01-aks-node-pools.yml       every cluster's node pools

Run from the repository root: python tools/threat-models/build_libraries.py [--check] [--root DIR]
"""
import glob, os, re, sys
import yaml

ROOT = (sys.argv[sys.argv.index('--root') + 1] if '--root' in sys.argv
        else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
LIB = os.path.join(ROOT, 'threat-models', 'models', 'central-security-repo', 'libraries')
LZ = os.path.join(ROOT, 'infra', 'landing-zone')
NL = chr(10)
FLOWS = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'flows.yaml'), encoding='utf-8'))
SEGMENTS = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'segments.yaml'), encoding='utf-8'))['segments']
PLATFORM_NAMESPACES = {
    'aks-istio-ingress': 'The internal Istio ingress gateway, which receives traffic from the DMZ edge and routes it to each app namespace over mutual TLS.',
    'aks-istio-system': 'The Istio control plane, which issues each sidecar its workload certificate.',
    'kube-system': 'The cluster add-ons Microsoft manages, including the Secrets Store CSI driver that mounts Key Vault secrets into pods.',
    'gatekeeper-system': 'Gatekeeper and Ratify, which admit only signed images from Artifactory and only pods that meet the admission rules.',
}
NAMES = {'dmz': 'DMZ', 'vdi': 'VDI', 'plat-prod': 'Platform Prod', 'plat-devtest': 'Platform Dev/Test',
         'ml-prod': 'ML Prod', 'ml-devtest': 'ML Dev/Test', 'mt1-prod': 'Mission Team 1 Prod',
         'mt1-devtest': 'Mission Team 1 Dev/Test', 'mt2-prod': 'Mission Team 2 Prod',
         'mt2-devtest': 'Mission Team 2 Dev/Test', 'recovery-keys': 'Recovery Keys', 'hub': 'Hub'}


def tfvars(path):
    t = open(path, encoding='utf-8').read()
    return re.sub('#[^' + NL + ']*', '', t)


def subnets(text):
    block = re.search('^subnets = [{](.*?)^[}]', text, re.M | re.S)
    return dict(re.findall('^ +"?([A-Za-z][A-Za-z0-9-]*)"? *= *"([0-9./]+)"', block.group(1), re.M)) if block else {}


def clusters(text):
    block = re.search('^clusters = [{](.*?)^[}]', text, re.M | re.S)
    if not block:
        return {}
    out = {}
    for name, body in re.findall('^  ([a-z0-9]+) = [{](.*?)^  [}]', block.group(1), re.M | re.S):
        system = re.search('system_pool *= *[{] *vm_size *= *"([^"]+)"', body)
        users = re.findall('([a-z0-9]+) *= *[{] *vm_size *= *"([^"]+)", *min_count *= *([0-9]+), *max_count *= *([0-9]+)', body)
        out[name] = {'system': system.group(1), 'user': {u: {'vm_size': v, 'min': int(a), 'max': int(b)} for u, v, a, b in users}}
    return out


def spokes():
    out = {'hub': {'subnets': subnets(tfvars(os.path.join(LZ, 'hub', 'kestrel.auto.tfvars'))), 'clusters': {}}}
    for f in sorted(glob.glob(os.path.join(LZ, 'spokes', '*.tfvars'))):
        t = tfvars(f)
        name = re.search('^name *= *"([^"]+)"', t, re.M)
        if name:
            out[name.group(1)] = {'subnets': subnets(t), 'clusters': clusters(t)}
    rk = tfvars(os.path.join(LZ, 'recovery-keys', 'kestrel.auto.tfvars'))
    pe = re.search('^private_endpoint_prefix *= *"([0-9./]+)"', rk, re.M).group(1)
    out['recovery-keys'] = {'subnets': {'private-endpoints': pe}, 'clusters': {}}
    return out


SPOKES = spokes()


ACRONYMS = {'aks': 'AKS', 'ml': 'ML', 'dns': 'DNS', 'apim': 'APIM', 'cds': 'CDS', 'vdi': 'VDI', 'llm': 'LLM',
            'oob': 'OOB', 'it': 'IT', 'ot': 'OT', 'dmz': 'DMZ', 'api': 'API', 'tier0': 'Tier 0',
            'mt1': 'Mission Team 1', 'mt2': 'Mission Team 2'}


def title(text):
    return ' '.join(ACRONYMS.get(w.lower(), w if w[:1].isupper() else w.capitalize()) for w in re.split('[-_ ]', text) if w)


def zone(spoke):
    return 'zone:dmz' if spoke in ('hub', 'dmz') else 'zone:restricted'


def boundary(id_, desc, type_, tags, nested=None):
    return {'id': id_, 'description': desc, 'type': type_, 'tags': tags,
            'technical_assets_inside': [], 'trust_boundaries_nested': nested or []}


def cluster_id(spoke, cluster):
    return f'aks-{spoke}-{cluster}'


def cloud_networks():
    out = {}
    for spoke, s in SPOKES.items():
        nested = []
        for sub, cidr in s['subnets'].items():
            sid = f'snet-{spoke}-{sub.lower()}'
            inner = [cluster_id(spoke, c) for c in s['clusters']] if sub == 'aks' else []
            kind = 'its NSG admits only the flows the approved-flow baseline and the rule base allow' if spoke != 'hub' else 'it carries the firewall pair' + chr(39) + 's interfaces'
            out[f'{NAMES[spoke]} {title(sub)} Subnet'] = boundary(sid, f'The {sub} subnet of the {NAMES[spoke]} network, {cidr}, where {kind}.',
                                                                   'network-cloud-security-group', [zone(spoke), 'icon:azure-subnet'] + (['icon:azure-nsg'] if spoke != 'hub' else []), inner)
            nested.append(sid)
        desc = ('The cloud hub network, holding the VM-Series firewall pair that inspects all traffic between the spokes, the circuits, and the internet.'
                if spoke == 'hub' else f'The {NAMES[spoke]} spoke network. It peers only with the hub, and its routes send all traffic leaving it through the hub firewalls.')
        out[f'{NAMES[spoke]} VNet'] = boundary(f'vnet-{spoke}', desc, 'network-cloud-security-group', [zone(spoke), 'icon:azure-vnet'], nested)
    return out


def apps_for(spoke):
    return [a['name'] for a in FLOWS['spokes'].get(spoke, {}).get('apps', [])]


def clusters_and_namespaces():
    out = {}
    for spoke, s in SPOKES.items():
        many = len(s['clusters']) > 1
        for c in s['clusters']:
            cid = cluster_id(spoke, c)
            nested = []
            for ns in list(PLATFORM_NAMESPACES) + apps_for(spoke):
                nid = f'ns-{spoke}-{c}-{ns}' if many else f'ns-{spoke}-{ns}'
                desc = PLATFORM_NAMESPACES.get(ns) or (
                    f'The {ns} app' + chr(39) + 's namespace. It starts from the default-deny baseline and allows only the flows the approved-flow baseline maps for the app.')
                label = f'{NAMES[spoke]} {title(c) + " " if many else ""}{title(ns)} Namespace'
                out[label] = boundary(nid, desc, 'network-policy-namespace-isolation', ['icon:k8s-namespace'])
                nested.append(nid)
            out[f'{NAMES[spoke]} {title(c)} AKS Cluster'] = boundary(
                cid, f'The {c} AKS cluster in {NAMES[spoke]}: a private API server, Entra ID authentication with local accounts disabled, Azure CNI Overlay with Cilium policy, and egress only through the hub firewall.',
                'network-cloud-security-group', [zone(spoke), 'icon:azure-aks'], nested)
    return out


def on_premises():
    out = {}
    for x in SEGMENTS:
        site = 'Data Center' if x['site'] == 'data_center' else 'Alternate Site'
        how = ('an ACI endpoint group in an enforced VRF, reached by other segments only through the contracts the approved-flow baseline maps'
               if x['site'] == 'data_center' else 'a zone on the alternate site firewall, under the hubs' + chr(39) + ' shared rule base')
        out[f'{site} {title(x["id"].split("-", 1)[1])} Segment'] = boundary(
            f'seg-{x["id"]}', f'{x["holds"]}. {x["range"]}, as {how}.', 'network-virtual-lan',
            ['zone:dmz' if x['id'] == 'it-ot-dmz' else 'zone:restricted'])
    return out


def node_pools():
    out = {}
    for spoke, s in SPOKES.items():
        many = len(s['clusters']) > 1
        for c, p in s['clusters'].items():
            prefix = f'{NAMES[spoke]} {title(c) + " " if many else ""}'
            pools = {'system': f'the system pool of {p["system"]} nodes, which runs only the cluster' + chr(39) + 's add-ons'}
            for u, v in p['user'].items():
                pools[u] = f'the {u} pool of {v["vm_size"]} nodes, scaling from {v["min"]} to {v["max"]}'
            for u, desc in pools.items():
                out[f'{prefix}{title(u)} Node Pool'] = {
                    'id': f'pool-{spoke}-{c}-{u}' if many else f'pool-{spoke}-{u}',
                    'description': f'The {c} cluster in {NAMES[spoke]}: {desc}. Every node runs the hardened AKS node image with host encryption, and pods share its kernel.',
                    'tags': ['scope:ato-boundary', 'zone:restricted', 'compliance:fips-validated'],
                    'technical_assets_running': []}
    return out


HEAD = ('# Generated by tools/threat-models/build_libraries.py from KESTREL' + chr(39) + 's code: do not edit.' + NL +
        '# Copy the entries a model needs into its own fragment, then list the assets inside each' + NL +
        '# boundary and drop nested boundaries the model does not use.' + NL)


def files():
    dump = lambda key, d: HEAD + yaml.safe_dump({key: d}, sort_keys=False, width=110, allow_unicode=True)
    return {
        os.path.join(LIB, '06-boundaries-lib', '02-cloud-networks.yml'): dump('trust_boundaries', cloud_networks()),
        os.path.join(LIB, '06-boundaries-lib', '03-clusters-and-namespaces.yml'): dump('trust_boundaries', clusters_and_namespaces()),
        os.path.join(LIB, '06-boundaries-lib', '04-on-premises-segments.yml'): dump('trust_boundaries', on_premises()),
        os.path.join(LIB, '07-shared-runtimes-lib', '01-aks-node-pools.yml'): dump('shared_runtimes', node_pools()),
    }


if __name__ == '__main__':
    out = files()
    if '--check' in sys.argv:
        stale = [p for p, t in out.items() if not os.path.exists(p) or open(p, encoding='utf-8').read() != t]
        if stale:
            sys.exit('stale generated libraries: ' + ', '.join(os.path.relpath(p, ROOT) for p in stale) + ' (run python tools/threat-models/build_libraries.py)')
        print(f'{len(out)} generated libraries match the code')
    else:
        for p, t in out.items():
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'w', encoding='utf-8', newline=NL).write(t)
        print('wrote ' + ', '.join(os.path.relpath(p, LIB) for p in out))
