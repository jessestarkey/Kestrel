"""Check KESTREL's compute baselines. DI-3.2.2 to DI-3.2.5.

The rules:
  (1) Every virtual machine and every AKS node pool in the landing zone runs on a
      dedicated host group, since IL5 requires Azure Dedicated Host for virtual
      machines in the US Gov regions.
  (2) Every VM size in a subscription belongs to the family its dedicated hosts run.
  (3) Every spoke with an aks subnet has its clusters: dev, test, and stage in a dev/test
      spoke, and one cluster in a prod spoke. Platform Prod's cluster has the node pool
      the pipeline's runners select.
  (4) Every server image is built on premises and hardened by the STIG role for its
      operating system. Packer cannot place a cloud build VM on a dedicated host, so no
      image is built in the cloud by Packer. The VDI image's build VM runs on the VDI
      spoke's dedicated hosts in its build subnet, with no public address, and its
      hardening checks each download's checksum before applying the STIG GPOs. Only
      that subnet may pull from Platform Prod, over flow F41.
  (5) Every Containerfile starts from an approved upstream image or a KESTREL image,
      pinned by digest, and ends as the non-root user the runners run as.
  (6) The namespace baseline enforces the restricted Pod Security Standard and denies
      traffic both ways, only a namespace marked as an exception relaxes it, and
      kube-bench runs the newest AKS benchmark its pinned version ships.
  (7) Every management controller is addressed on its site's out-of-band network.

Run from the repository root: python infra/images/check.py [repository-root]
"""
import glob, ipaddress, os, re, sys
import yaml

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
I = os.path.join(ROOT, 'infra')
errors = []


def read(*p):
    return open(os.path.join(I, *p), encoding='utf-8').read()


def blocks(text, kind):
    """Yield (name, body) for each resource of the given type, by brace matching."""
    for m in re.finditer(r'resource "%s" "([\w-]+)" \{' % kind, text):
        depth, i = 1, m.end()
        while depth:
            depth += {'{': 1, '}': -1}.get(text[i], 0)
            i += 1
        yield m.group(1), text[m.end():i]


# (1) Dedicated hosts for every virtual machine and node pool.
for path in glob.glob(os.path.join(I, 'landing-zone', '**', '*.tf'), recursive=True):
    if '.terraform' in path:
        continue
    text = open(path, encoding='utf-8').read()
    rel = os.path.relpath(path, I)
    for kind in ('azurerm_linux_virtual_machine', 'azurerm_windows_virtual_machine'):
        for name, body in blocks(text, kind):
            if not re.search(r'^\s*dedicated_host(_group)?_id\s*=', body, re.M):
                errors.append(f'{rel}: {kind}.{name} is not placed on a dedicated host')
    for name, body in blocks(text, 'azurerm_kubernetes_cluster'):
        pool = re.search(r'default_node_pool \{(.*?)\n  \}', body, re.S)
        if not pool or 'host_group_id' not in pool.group(1):
            errors.append(f'{rel}: azurerm_kubernetes_cluster.{name} has a system pool off the dedicated hosts')
    for name, body in blocks(text, 'azurerm_kubernetes_cluster_node_pool'):
        if not re.search(r'^\s*host_group_id\s*=', body, re.M):
            errors.append(f'{rel}: azurerm_kubernetes_cluster_node_pool.{name} is not on the dedicated hosts')

# (2) VM sizes match their hosts' family.
FAMILY = {'DSv5-Type1': r'Standard_D\d+s_v5', 'DDSv5-Type1': r'Standard_D\d+ds_v5',
          'ESv5-Type1': r'Standard_E\d+s_v5', 'EDSv5-Type1': r'Standard_E\d+ds_v5'}


def sizes_fit(where, skus, sizes):
    pats = [FAMILY[s] for s in skus if s in FAMILY]
    for size in sizes:
        if not any(re.fullmatch(p, size) for p in pats):
            errors.append(f'{where}: {size} is not in the family of its dedicated hosts ({", ".join(sorted(skus)) or "none"})')


hub_vars = read('landing-zone', 'hub', 'variables.tf')
hub_tfvars = read('landing-zone', 'hub', 'kestrel.auto.tfvars')
hub_sku = re.search(r'variable "host_sku" \{.*?default\s*=\s*"([^"]+)"', hub_vars, re.S)
hub_sku = re.search(r'^host_sku\s*=\s*"([^"]+)"', hub_tfvars, re.M) or hub_sku
sizes_fit('hub', {hub_sku.group(1)} if hub_sku else set(), re.findall(r'^firewall_size\s*=\s*"([^"]+)"', hub_tfvars, re.M))

runners = yaml.safe_load(read('pipeline', 'runners.yaml'))['defaults']
for path in sorted(glob.glob(os.path.join(I, 'landing-zone', 'spokes', '*.tfvars'))):
    spoke = os.path.basename(path)[:-7]
    if spoke == 'common':
        continue
    text = open(path, encoding='utf-8').read()
    skus = set(re.findall(r'sku\s*=\s*"([^"]+)"', text))
    sizes_fit(f'spoke {spoke}', skus, re.findall(r'vm_size\s*=\s*"([^"]+)"', text))
    # (3) Clusters per spoke.
    m = re.search(r'^clusters = \{(.*?)^\}', text, re.M | re.S)
    clusters = re.findall(r'^  ([\w-]+) = \{', m.group(1), re.M) if m else []
    has_aks = re.search(r'^\s*aks\s*=', text, re.M) is not None
    if has_aks and not clusters:
        errors.append(f'spoke {spoke}: has an aks subnet but no clusters')
    if clusters and not skus:
        errors.append(f'spoke {spoke}: has clusters but no dedicated hosts')
    if has_aks and spoke.endswith('-devtest') and sorted(clusters) != ['dev', 'stage', 'test']:
        errors.append(f'spoke {spoke}: a dev/test spoke runs dev, test, and stage clusters, not {clusters}')
    if has_aks and spoke.endswith('-prod') and len(clusters) != 1:
        errors.append(f'spoke {spoke}: a prod spoke runs one cluster, not {clusters}')
    if spoke == 'plat-prod' and not re.search(r'^\s*%s\s*=\s*\{\s*vm_size' % re.escape(runners['node_pool']), text, re.M):
        errors.append(f"spoke plat-prod: its cluster has no {runners['node_pool']} pool for the pipeline's runners")

# (4) Server images: built on premises, each hardened by its STIG role.
pkr = read('images', 'servers.pkr.hcl')
if re.search(r'source "azure-', pkr):
    errors.append('servers.pkr.hcl: an image is built in the cloud, where the build VM cannot run on a dedicated host')
sources = re.findall(r'^source "qemu" "(\w+)"', pkr, re.M)
STIG = {'rhel9': 'stig_rhel9', 'windows_server': 'stig_windows'}
for src in sources:
    prov = re.search(r'provisioner "ansible" \{\s*only\s*=\s*\["qemu\.%s"\]\s*playbook_file\s*=\s*"\$\{path\.root\}/\.\./ansible/([\w.-]+)"' % src, pkr)
    if not prov:
        errors.append(f'servers.pkr.hcl: {src} has no hardening playbook')
        continue
    play = read('ansible', prov.group(1))
    if not re.search(r'^\s*- (role: )?%s\s*$' % re.escape(STIG.get(src, '')), play, re.M):
        errors.append(f'servers.pkr.hcl: {src} is not hardened by {STIG.get(src, "a STIG role")}')
if sorted(sources) != sorted(STIG):
    errors.append(f'servers.pkr.hcl: images {sources} differ from the approved server platforms {sorted(STIG)}')

# (4, continued) The VDI image build.
vdi_sh = read('images', 'vdi', 'build-vdi-image.sh')
vdi_ps = read('images', 'vdi', 'harden-vdi.ps1')
vdi_json = yaml.safe_load(read('images', 'vdi', 'vdi-image.json'))
for flag, why in (('--host-group "$host_group"', 'its build VM is not placed on the dedicated hosts'),
                  ('--subnet "$subnet"', 'its build VM is not in the image build subnet'),
                  ('--public-ip-address ""', 'its build VM may get a public address'),
                  ('--encryption-at-host true', 'its build VM does not encrypt at the host'),
                  ('--os-disk-encryption-set "$disk_set"', 'its build VM disk is not on a customer-managed key'),
                  ('run harden-vdi.ps1', 'it does not harden the image'),
                  ('run generalize-vdi.ps1', 'it does not remove the build account and generalize')):
    if flag not in vdi_sh:
        errors.append(f'build-vdi-image.sh: {why}')
if 'Get-FileHash' not in vdi_ps or 'throw' not in vdi_ps or '/g' not in vdi_ps:
    errors.append('harden-vdi.ps1: it must check each checksum and apply the GPOs with LGPO')
for k in ('gpo_package', 'lgpo', 'endpoint_package'):
    if not re.fullmatch(r'[0-9a-f]{64}', vdi_json[k]['sha256']) or not vdi_json[k]['url'].startswith('https://' + runners['registry'] + '/'):
        errors.append(f'vdi-image.json: {k} must come from Artifactory with a SHA-256 checksum')
if not vdi_json['gpos']:
    errors.append('vdi-image.json: no STIG GPOs to apply')
vdi_t = read('landing-zone', 'spokes', 'vdi.tfvars')
sizes_fit('spoke vdi', set(re.findall(r'sku\s*=\s*"([^"]+)"', vdi_t)), [vdi_json['vm_size']])
if not re.search(r'^\s*desktops\s*=\s*\{', vdi_t, re.M):
    errors.append('vdi.tfvars: the VDI spoke has no desktops host group for its session hosts and build VM')
build_net = re.search(r'^\s*image-build\s*=\s*"([^"]+)"', vdi_t, re.M)
rb = yaml.safe_load(read('network', 'rulebase.yaml'))
if not build_net or rb['addresses'].get('vdi-image-build') != build_net.group(1):
    errors.append('the rule base and the VDI spoke disagree on the image build subnet')
# The image build subnet reaches Platform Prod alone, for F41. The host pools reach it
# only by their own addresses, under the flows the remote access register gives them
# (NE-2.7.4), so no rule may name the whole spoke.
pool_flows = {'F51', 'F54'}
for r in rb['rules']:
    if 'vdi' in r.get('from', []) and r['action'] == 'allow' and 'plat-prod' in r.get('to', []):
        build_rule = r['source'] == ['vdi-image-build'] and r['flows'] == ['F41']
        pool_rule = all(s.startswith('vdi-pool-') for s in r['source']) and set(r['flows']) <= pool_flows
        if not (build_rule or pool_rule):
            errors.append(f"rule {r['name']}: only the image build subnet, for F41, or the host pools, for F51 and F54, may reach Platform Prod from the VDI spoke")

# (5) Containerfiles.
bases = yaml.safe_load(read('images', 'containers', 'base-images.yaml'))
allowed = list(bases['upstream']) + [i['published'] for i in bases['images'].values()]
for path in sorted(glob.glob(os.path.join(ROOT, '**', 'Containerfile'), recursive=True) + glob.glob(os.path.join(ROOT, '**', 'Dockerfile'), recursive=True)):
    rel = os.path.relpath(path, ROOT)
    text = open(path, encoding='utf-8').read()
    for ref in re.findall(r'^FROM\s+(\S+)', text, re.M):
        image, _, digest = ref.partition('@')
        if image not in allowed or not re.fullmatch(r'sha256:[0-9a-f]{64}', digest):
            errors.append(f'{rel}: FROM {ref} is not an approved base pinned by digest')
    users = re.findall(r'^USER\s+(\S+)', text, re.M)
    if not users or users[-1] != str(bases['non_root_uid']):
        errors.append(f"{rel}: the image must end as user {bases['non_root_uid']}")
    if re.search(r'^ADD\s+https?://', text, re.M):
        errors.append(f'{rel}: ADD from a URL bypasses the mirror')
if runners['run_as_user'] != bases['non_root_uid']:
    errors.append("runners.yaml: the runners' run_as_user differs from the base images' user")
if runners['image'].rsplit(':', 1)[0] not in [i['published'] for i in bases['images'].values()]:
    errors.append("runners.yaml: the runners' default image is not a KESTREL image")

# (6) Kubernetes baseline.
KUBE_BENCH = {'v0.17.0': ['aks-1.0', 'aks-1.7', 'aks-1.8']}
docs = []
for path in sorted(glob.glob(os.path.join(I, 'kubernetes', 'baseline', '*.yaml'))):
    docs += [d for d in yaml.safe_load_all(open(path, encoding='utf-8')) if d]
for d in docs:
    if d['kind'] == 'Namespace':
        labels = d['metadata'].get('labels', {})
        if labels.get('pod-security.kubernetes.io/enforce') != 'restricted' and 'kestrel.mil/baseline-exception' not in labels:
            errors.append(f"namespace {d['metadata']['name']}: relaxes the restricted standard without being marked an exception")
        deny = [p for p in docs if p['kind'] == 'NetworkPolicy' and p['metadata']['namespace'] == d['metadata']['name']
                and p['spec']['podSelector'] == {} and sorted(p['spec'].get('policyTypes', [])) == ['Egress', 'Ingress']
                and not p['spec'].get('ingress') and not p['spec'].get('egress')]
        if not deny:
            errors.append(f"namespace {d['metadata']['name']}: has no policy denying all traffic both ways")
    if d['kind'] == 'CronJob' and d['metadata']['name'] == 'kube-bench':
        c = d['spec']['jobTemplate']['spec']['template']['spec']['containers'][0]
        tag = c['image'].rsplit(':', 1)[1]
        bench = c['command'][c['command'].index('--benchmark') + 1]
        if not c['image'].startswith(runners['registry'] + '/') or tag not in KUBE_BENCH:
            errors.append(f"kube-bench: {c['image']} is not a pinned version from Artifactory")
        elif bench != KUBE_BENCH[tag][-1]:
            errors.append(f'kube-bench: runs {bench}, not {KUBE_BENCH[tag][-1]}, the newest AKS benchmark {tag} ships')

# (7) Management controllers on the out-of-band networks.
inv = yaml.safe_load(read('ansible', 'inventories', 'datacenter', 'hosts.yml'))
segs = yaml.safe_load(read('network', 'segments.yaml'))['segments']
oob = {s['site']: ipaddress.ip_network(s['range']) for s in segs if s.get('out_of_band')}
SITE = {'datacenter_bmcs': 'data_center', 'alternate_site_bmcs': 'alternate_site'}
for group, g in inv['bmcs']['children'].items():
    net = oob.get(SITE.get(group))
    for host, hv in (g.get('hosts') or {}).items():
        if not net or ipaddress.ip_address(hv['bmc_address']) not in net:
            errors.append(f"{host}: {hv['bmc_address']} is not on its site's out-of-band management network")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
n_bmc = sum(len(g.get('hosts') or {}) for g in inv['bmcs']['children'].values())
print(f'Compute baselines hold: {len(sources)} server images and the VDI image, {len(bases["images"])} container images, '
      f'every VM and node pool on dedicated hosts, and {n_bmc} management controllers on out-of-band networks.')
