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
         'mt2-devtest': 'Mission Team 2 Dev/Test', 'recovery-keys': 'Recovery', 'hub': 'Hub'}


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
            'mt1': 'Mission Team 1', 'mt2': 'Mission Team 2', 'gitlab': 'GitLab'}


def title(text):
    return ' '.join(ACRONYMS.get(w.lower(), w if w[:1].isupper() else w.capitalize()) for w in re.split('[-_ ]', text) if w)


def zone(spoke):
    return 'zone:dmz' if spoke in ('hub', 'dmz') else 'zone:restricted'


def boundary(id_, desc, type_, tags, nested=None):
    return {'id': id_, 'description': desc, 'type': type_, 'tags': tags,
            'technical_assets_inside': [], 'trust_boundaries_nested': nested or []}


def cluster_id(spoke, cluster):
    # A cluster other than prod shares its name with its control plane asset (aks-<spoke>-<cluster>),
    # and Threagile refuses a boundary and an asset with one id, so its boundary takes a suffix.
    return f'aks-{spoke}-{cluster}' if cluster == 'prod' else f'aks-{spoke}-{cluster}-cluster'


def cluster_label(spoke, cluster):
    """A prod spoke's single cluster takes the spoke's name, as the AKS module names it."""
    return NAMES[spoke] if cluster == 'prod' else f'{NAMES[spoke]} {title(cluster)}'


def cluster_name(spoke, cluster):
    return spoke if cluster == 'prod' else f'{spoke}-{cluster}'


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
            out[f'{cluster_label(spoke, c)} AKS Cluster'] = boundary(
                cid, f'The {c} AKS cluster in {NAMES[spoke]}: a private API server, Entra ID authentication with local accounts disabled, Azure CNI Overlay with Cilium policy, and egress only through the hub firewall.',
                'network-cloud-security-group', [zone(spoke), 'icon:azure-aks'], nested)
    return out


def on_premises():
    out = {}
    for x in SEGMENTS:
        # Each operating site keeps its own segments, so its number goes in the title, or os1 and os2 collide.
        site = {'data_center': 'Data Center', 'alternate_site': 'Alternate Site'}.get(x['site']) or f'Operating Site {x["id"][2]}'
        how = ('an ACI endpoint group in an enforced VRF, reached by other segments only through the contracts the approved-flow baseline maps'
               if x['site'] == 'data_center' else 'a zone on the alternate site firewall, under the hubs' + chr(39) + ' shared rule base'
               if x['site'] == 'alternate_site' else 'a zone on the site' + chr(39) + 's ground segment firewall')
        out[f'{site} {title(x["id"].split("-", 1)[1])} Segment'] = boundary(
            f'seg-{x["id"]}', f'{x["holds"]}. {x["range"]}, as {how}.', 'network-virtual-lan',
            ['zone:dmz' if x['id'] == 'it-ot-dmz' else 'zone:restricted'])
    return out


def node_pools():
    out = {}
    for spoke, s in SPOKES.items():
        many = len(s['clusters']) > 1
        for c, p in s['clusters'].items():
            prefix = f'{cluster_label(spoke, c)} '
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


# ---------------------------------------------------------------------------------------
# Technical assets and dedicated hosts: one entry per resource the code declares.
# ---------------------------------------------------------------------------------------
TYPES = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'threat-models', 'asset-types.yaml'), encoding='utf-8'))


def tf_name(root, rtype, label):
    """The literal name a root gives one of its resources."""
    for f in sorted(glob.glob(os.path.join(LZ, root, '*.tf'))):
        m = re.search('^resource "' + rtype + '" "' + label + '" [{](.*?)^[}]', open(f, encoding='utf-8').read(), re.M | re.S)
        if m:
            return re.search('^  name += "([^"]+)"', m.group(1), re.M).group(1)
    raise SystemExit(f'{root}: declares no {rtype}.{label}')


def tfvars_map(root, var):
    """Each entry of a map variable in a root's values, with its string and number fields."""
    t = tfvars(os.path.join(LZ, root, 'kestrel.auto.tfvars'))
    block = re.search('^' + var + ' = [{](.*?)^[}]', t, re.M | re.S).group(1)
    return {k: dict(re.findall('([a-z_]+) += "?([^",' + NL + ']+)"?', body))
            for k, body in re.findall('^  ([a-z0-9-]+) = [{](.*?)^  [}]', block, re.M | re.S)}


def hosts(spoke):
    t = tfvars(os.path.join(LZ, 'spokes', spoke + '.tfvars'))
    block = re.search('^hosts = [{](.*?)^[}]', t, re.M | re.S)
    return dict(re.findall('^ +([a-z0-9-]+) = [{] *group *= *"([^"]+)"', block.group(1), re.M)) if block else {}


def fill(text, values):
    return text.format(**values) if isinstance(text, str) else text


def asset(kind, values, id_, traces, group='resources'):
    t = TYPES[group][kind]
    a = {k: fill(v, values) for k, v in t['asset'].items()}
    title_ = fill(t['title'], values)
    comments = list(traces)
    if t.get('component'):
        comments.insert(0, ('component', t['component']))
    if t.get('service'):
        comments.insert(1 if t.get('component') else 0, ('service', t['service']))
    return title_, dict({'id': id_}, **a), comments


def pe(out, target_title, target_name, pe_name, subnet_spoke, trace, target_asset):
    values = {'name': pe_name, 'target': target_title, 'target_name': target_name,
              'subnet': f'{NAMES[subnet_spoke]} {title("private-endpoints")} Subnet'}
    t, a, c = asset('private-endpoint', values, pe_name, [trace])
    for k in ('confidentiality', 'integrity', 'availability'):
        a[k] = target_asset[k]
    out[t] = (a, c)


def cloud_resources():
    out = {}
    hub = open(os.path.join(LZ, 'hub', 'main.tf'), encoding='utf-8').read()
    fws = dict(re.findall('([a-z0-9]+) = "([0-9])"', re.search('firewalls *= *[{]([^}]*)[}]', hub).group(1)))
    for fw, zone in fws.items():
        name = f'vm-hub-{fw}'
        t, a, c = asset('firewall', {'name': name, 'zone': zone, 'KEY': fw.upper()}, name,
                        [('iac', f'infra/landing-zone/hub azurerm_linux_virtual_machine.firewall["{fw}"]')])
        out[t] = (a, c)
    lb = tf_name('hub', 'azurerm_lb', 'firewalls')
    t, a, c = asset('firewall-lb', {'name': lb}, lb, [('iac', 'infra/landing-zone/hub azurerm_lb.firewalls')])
    out[t] = (a, c)
    agw = tf_name('edge', 'azurerm_application_gateway', 'edge')
    waf = tf_name('edge', 'azurerm_web_application_firewall_policy', 'edge')
    t, a, c = asset('app-gateway', {'name': agw, 'policy': waf}, agw, [('iac', 'infra/landing-zone/edge azurerm_application_gateway.edge')])
    out[t] = (a, c)
    # Each spoke's vault and recovery vault, and the hub's, with their private endpoints.
    for spoke in [s for s in SPOKES if s != 'recovery-keys']:
        root, vars_ = ('infra/landing-zone/hub', '') if spoke == 'hub' else ('infra/landing-zone/spoke', f' (infra/landing-zone/spokes/{spoke}.tfvars)')
        for kind, name, module, subnet_spoke in (('key-vault', f'kv-kestrel-{spoke}', 'key_vault', 'plat-prod' if spoke == 'hub' else spoke),
                                                 ('recovery-vault', f'kv-kdr-{spoke}', 'recovery_vault', 'recovery-keys')):
            values = {'name': name, 'spoke': NAMES[spoke], 'pe': f'pe-{name}'}
            t, a, c = asset(kind, values, name, [('iac', f'{root} module.{module}.azurerm_key_vault.this{vars_}')])
            out[t] = (a, c)
            pe(out, t, name, f'pe-{name}', subnet_spoke, ('iac', f'{root} module.{module}.azurerm_private_endpoint.vault{vars_}'), a)
    labels = TYPES['labels']
    for k, v in tfvars_map('databases', 'servers').items():
        name = f'psql-kestrel-{k}'
        values = {'name': name, 'version': v['version'], 'label': labels[k], 'pe': f'pe-{name}'}
        t, a, c = asset('postgres', values, name, [('service', TYPES['services']['postgres'][k]),
                                                     ('iac', f'infra/landing-zone/databases azurerm_postgresql_flexible_server.this["{k}"]')])
        out[t] = (a, c)
        pe(out, t, name, f'pe-{name}', 'plat-prod', ('iac', f'infra/landing-zone/databases azurerm_private_endpoint.server["{k}"]'), a)
    for k, v in tfvars_map('file-shares', 'shares').items():
        name = v['account_name']
        values = {'name': name, 'share': v['share_name'], 'label': labels[k], 'pe': f'pe-{name}'}
        t, a, c = asset('nfs-share', values, name, [('service', TYPES['services']['nfs-share'][k]),
                                                      ('iac', f'infra/landing-zone/file-shares azurerm_storage_account.share["{k}"]')])
        out[t] = (a, c)
        pe(out, t, name, f'pe-{name}', 'plat-prod', ('iac', f'infra/landing-zone/file-shares azurerm_private_endpoint.share["{k}"]'), a)
    law = tf_name('logging', 'azurerm_log_analytics_workspace', 'security')
    t, a, c = asset('log-analytics', {'name': law}, law, [('iac', 'infra/landing-zone/logging azurerm_log_analytics_workspace.security')])
    out[t] = (a, c)
    ampls = tf_name('logging', 'azurerm_private_endpoint', 'monitor')
    pe(out, t, law, ampls, 'plat-prod', ('iac', 'infra/landing-zone/logging azurerm_private_endpoint.monitor'), a)
    evh = tf_name('logging', 'azurerm_eventhub_namespace', 'export')
    t, a, c = asset('event-hub', {'name': evh, 'pe': f'pe-{evh}'}, evh, [('iac', 'infra/landing-zone/logging azurerm_eventhub_namespace.export')])
    out[t] = (a, c)
    pe(out, t, evh, f'pe-{evh}', 'plat-prod', ('iac', 'infra/landing-zone/logging azurerm_private_endpoint.export'), a)
    st = tf_name('logging', 'azurerm_storage_account', 'flow_logs')
    t, a, c = asset('flow-log-storage', {'name': st}, st, [('iac', 'infra/landing-zone/logging azurerm_storage_account.flow_logs')])
    out[t] = (a, c)
    ev = tf_name('evidence', 'azurerm_storage_account', 'evidence')
    t, a, c = asset('evidence-storage', {'name': ev, 'pe': f'pe-{ev}'}, ev, [('iac', 'infra/landing-zone/evidence azurerm_storage_account.evidence')])
    out[t] = (a, c)
    pe(out, t, ev, f'pe-{ev}', 'plat-prod', ('iac', 'infra/landing-zone/evidence azurerm_private_endpoint.evidence'), a)
    bk = tf_name('backup', 'azurerm_storage_account', 'backup')
    t, a, c = asset('backup-storage', {'name': bk, 'pe': f'pe-{bk}'}, bk, [('iac', 'infra/landing-zone/backup azurerm_storage_account.backup')])
    out[t] = (a, c)
    pe(out, t, bk, f'pe-{bk}', 'recovery-keys', ('iac', 'infra/landing-zone/backup azurerm_private_endpoint.backup'), a)
    gal = tf_name('vdi-images', 'azurerm_shared_image_gallery', 'vdi')
    t, a, c = asset('image-gallery', {'name': gal}, gal.replace('_', '-'), [('iac', 'infra/landing-zone/vdi-images azurerm_shared_image_gallery.vdi')])
    out[t] = (a, c)
    return out


def cluster_services():
    out = {}
    for spoke, s in SPOKES.items():
        for c in s['clusters']:
            name = f'aks-{cluster_name(spoke, c)}'
            values = {'name': name, 'cluster': cluster_label(spoke, c), 'spoke': NAMES[spoke]}
            address = f'infra/landing-zone/spoke module.aks["{c}"].azurerm_kubernetes_cluster.this'
            for kind, id_, block in (('aks-control-plane', name, ''), ('istio-ingress', f'istio-ingress-{cluster_name(spoke, c)}', ' service_mesh_profile'),
                                     ('csi-driver', f'secrets-csi-{cluster_name(spoke, c)}', ' key_vault_secrets_provider')):
                trace = ('iac', f'{address}{block} (infra/landing-zone/spokes/{spoke}.tfvars)')
                t, a, cm = asset(kind, values, id_, [trace])
                out[t] = (a, cm)
    return out


def cluster_apps():
    out = {}
    for spoke, cfg in FLOWS['spokes'].items():
        # The app runs in the spoke's prod cluster, its only cluster (ML Prod's serving cluster), or its dev cluster.
        names = list(SPOKES[spoke]['clusters'])
        cluster = 'prod' if 'prod' in names else names[0] if len(names) == 1 else 'dev'
        for app in cfg.get('apps', []):
            t = TYPES['apps'][app['name']]
            a = dict({'id': f'{app["name"]}-{spoke}'}, **t['asset'])
            a['description'] = (t['asset']['description'] + f' This instance runs in the {app["name"]} namespace of the {cluster_label(spoke, cluster)} cluster.')
            comments = [('component', app['serves']), ('iac', f'infra/network/flows.yaml spokes.{spoke}.apps.{app["name"]}')]
            deploy = f'infra/kubernetes/{app["name"]}/values.yaml'
            if os.path.exists(os.path.join(ROOT, deploy)):
                comments.append(('iac', deploy))
            out[f'{NAMES[spoke]} {t["title"]}'] = (a, comments)
    # Backup jobs that run in an application's namespace, from infra/backup/jobs.yaml.
    for job in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'backup', 'jobs.yaml'), encoding='utf-8'))['jobs']:
        if job['platform'] != 'kubernetes':
            continue
        t = TYPES['jobs'][job['id']]
        a = dict({'id': f'{t["title"].lower().replace(" ", "-").replace("-job", "")}-plat-prod'}, **t['asset'])
        out[f'Platform Prod {t["title"]}'] = (a, [('iac', f'infra/backup/jobs.yaml jobs.{job["id"]}'), ('iac', job['manifest'])])
    return out


def dedicated_hosts():
    out = {}
    hub = {f'zone{z}': f'zone{z}' for z in re.findall('"([0-9])"', re.search('firewalls *= *[{]([^}]*)[}]', open(os.path.join(LZ, 'hub', 'main.tf'), encoding='utf-8').read()).group(1))}
    purpose = {'nodes': 'AKS nodes', 'desktops': 'virtual desktops'}
    for spoke, hs in [('hub', hub)] + [(sp, hosts(sp)) for sp in SPOKES if sp not in ('hub', 'recovery-keys')]:
        for h, group in hs.items():
            name = f'host-{spoke}-{h}'
            what = 'one hub firewall' if spoke == 'hub' else f'{NAMES[spoke]}' + chr(39) + f's {purpose.get(group, group)}'
            out[f'{NAMES[spoke]} Dedicated Host {h}'] = ({
                'id': name,
                'description': f'Dedicated host {name} in host group hg-{spoke}-{group}. Only {what} run on it, so no other tenant shares its hardware, as IL5 requires.',
                'tags': ['scope:ato-boundary', 'zone:restricted'],
                'technical_assets_running': []},
                [('iac', f'infra/landing-zone/{"hub" if spoke == "hub" else "spoke"} module.hosts.azurerm_dedicated_host.this["{h}"]' + ('' if spoke == 'hub' else f' (infra/landing-zone/spokes/{spoke}.tfvars)'))])
    return out


def dump_traced(key, entries, head):
    lines = [head + key + ':']
    for t, (a, comments) in entries.items():
        lines.append('')
        lines += [f'  # {k}: {v}' for k, v in comments]
        body = yaml.safe_dump({t: a}, sort_keys=False, width=110, allow_unicode=True)
        lines += ['  ' + l if l else l for l in body.rstrip().split(NL)]
    return NL.join(lines) + NL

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
        os.path.join(LIB, '07-shared-runtimes-lib', '02-dedicated-hosts.yml'): dump_traced('shared_runtimes', dedicated_hosts(), HEAD),
        os.path.join(LIB, '05-tech-assets-lib', '10-cloud-resources.yml'): dump_traced('technical_assets', cloud_resources(), HEAD),
        os.path.join(LIB, '05-tech-assets-lib', '11-cluster-services.yml'): dump_traced('technical_assets', cluster_services(), HEAD),
        os.path.join(LIB, '05-tech-assets-lib', '12-cluster-apps.yml'): dump_traced('technical_assets', cluster_apps(), HEAD),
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
