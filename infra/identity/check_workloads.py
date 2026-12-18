"""Check KESTREL's cloud workload identities. ID-3.1.1 and ID-3.1.3.

The rules:
  (1) Every identity names a selected mechanism, a spoke that exists, and, for AKS
      workload identity, one of that spoke's clusters, a namespace, and a service account.
  (2) Every pipeline runner has its own identity for its namespace's job service account.
  (3) Every service account annotated for workload identity matches a registered one.
  (4) The cluster-wide Entra policy selects only labeled pods, and lets them reach only
      the registered Entra hosts, on 443.
  (5) No pod policy opens egress to the instance metadata endpoint or to every address.
  (6) The AKS baseline issues OIDC tokens, runs workload identity, turns on the FQDN
      security features, and carries no service principal secret.
  (7) The pipeline's sign-in template uses workload identity, never a secret.
  (8) Every vault grant names one key or secret the spoke's vault holds, with a user
      role only. DA-3.10.
  (9) Every Azure role is Contributor or Reader on one spoke. A team's pipeline reaches
      only dev/test spokes, and only the release pipeline reaches a prod spoke. Every
      identity with a grant or role has a principal ID in the spokes' common values.
      AP-2.22.
  (10) Only the evidence filing job's runner holds an evidence grant, and only append, so
      no identity can delete an artifact from the program evidence repository. CO-1.3.1.
  (11) Only the landing zone runner holds roles at the management group, and only
      Contributor and Role Based Access Control Administrator, which the management root
      limits to the delegate roles. DI-2.1.1.
  (12) Only the release runner holds Microsoft Graph roles, and only User.Read.All and
      GroupMember.Read.All, for the merge separation check. The Entra root holds its
      principal ID, the same as the spokes' common values, and only the release runner's
      namespace may reach Graph. AP-4.3.2.

Run from the repository root: python infra/identity/check_workloads.py [register]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'workloads.yaml'), encoding='utf-8'))
runners = yaml.safe_load(open(os.path.join(INFRA, 'pipeline', 'runners.yaml'), encoding='utf-8'))
errors = []
mech = reg['mechanisms']['aks-workload-identity']


def clusters(spoke):
    path = os.path.join(INFRA, 'landing-zone', 'spokes', f'{spoke}.tfvars')
    if not os.path.exists(path):
        return None
    t = open(path, encoding='utf-8').read()
    m = re.search(r'^clusters = \{\n(.*?)^\}', t, re.M | re.S)
    return set(re.findall(r'^  ([a-z0-9-]+) = \{', m.group(1), re.M)) if m else set()


# (1) Identities.
names, bindings = set(), set()
for w in reg['identities']:
    if w['name'] in names:
        errors.append(f"{w['name']}: registered twice")
    names.add(w['name'])
    if w['mechanism'] not in reg['mechanisms']:
        errors.append(f"{w['name']}: mechanism {w['mechanism']} is not a selected one")
    have = clusters(w['spoke'])
    if have is None:
        errors.append(f"{w['name']}: spoke {w['spoke']} does not exist")
    elif w['mechanism'] == 'aks-workload-identity':
        if w.get('cluster') not in have:
            errors.append(f"{w['name']}: {w['spoke']} has no cluster {w.get('cluster')}")
        if not w.get('namespace') or not w.get('service_account'):
            errors.append(f"{w['name']}: needs its namespace and service account")
        bindings.add((w.get('namespace'), w.get('service_account')))

# (2) Runners.
for r in runners['runners']:
    if (f"gitlab-runner-{r['id']}", f"job-{r['id']}") not in bindings:
        errors.append(f"runner {r['id']}: has no workload identity for its job service account")

# (3) and (5) Manifests.
manifests = glob.glob(os.path.join(INFRA, 'pipeline', 'manifests', '*.yaml')) + glob.glob(os.path.join(INFRA, 'kubernetes', '**', '*.yaml'), recursive=True)
docs = []
for path in manifests:
    docs += [(path, d) for d in yaml.safe_load_all(open(path, encoding='utf-8')) if d and 'kind' in d]  # Helm values files are not manifests
for path, d in docs:
    md = d.get('metadata', {})
    if d['kind'] == 'ServiceAccount' and mech['sa_annotation'] in md.get('annotations', {}):
        if (md.get('namespace'), md['name']) not in bindings:
            errors.append(f"{md.get('namespace')}/{md['name']}: annotated for workload identity, but not registered")
    text = yaml.safe_dump(d.get('spec', {}))
    if re.search(r'169\.254\.169\.254|0\.0\.0\.0/0', text):
        errors.append(f"{os.path.basename(path)} {md.get('name')}: opens egress to the metadata endpoint or every address")

# (4) The Entra policy.
pol = [d for _, d in docs if d['kind'] == 'CiliumClusterwideNetworkPolicy' and d['metadata']['name'] == 'entra-token-egress']
if len(pol) != 1:
    errors.append('the cluster-wide Entra token policy is missing')
else:
    spec = pol[0]['spec']
    if spec.get('endpointSelector', {}).get('matchLabels') != {mech['pod_label']: 'true'}:
        errors.append('the Entra policy must select only pods labeled for workload identity')
    fq = [e for e in spec['egress'] if 'toFQDNs' in e]
    hosts = sorted(f.get('matchName', f.get('matchPattern')) for e in fq for f in e['toFQDNs'])
    ports = {(p['port'], p['protocol']) for e in fq for tp in e.get('toPorts', []) for p in tp['ports']}
    if hosts != sorted(reg['entra_hosts']) or ports != {('443', 'TCP')}:
        errors.append(f'the Entra policy must reach only {reg["entra_hosts"]} on 443, not {hosts} on {sorted(ports)}')

# (6) The AKS baseline.
aks = open(os.path.join(INFRA, 'landing-zone', 'modules', 'aks', 'main.tf'), encoding='utf-8').read()
for setting in ('oidc_issuer_enabled                 = true', 'workload_identity_enabled           = true', 'security_enabled      = true'):
    if setting not in aks:
        errors.append(f'the AKS baseline must set {setting.split()[0]} to true')
if 'service_principal' in aks or 'client_secret' in aks:
    errors.append('the AKS baseline must not carry a service principal secret')

# (7) The pipeline's sign-in template uses workload identity, never a secret.
tpl = open(os.path.join(INFRA, 'pipeline', 'templates', 'azure-workload-identity.gitlab-ci.yml'), encoding='utf-8').read()
if 'ARM_USE_AKS_WORKLOAD_IDENTITY: "true"' not in tpl or re.search(r'CLIENT_SECRET|CLIENT_CERTIFICATE|--password', tpl):
    errors.append('the pipeline sign-in template must use the federated token and no secret')

# (8) and (9) Vault grants and Azure roles.
common = open(os.path.join(INFRA, 'landing-zone', 'spokes', 'common.tfvars'), encoding='utf-8').read()
principals = set(re.findall(r'^  ([a-z0-9-]+)\s*=\s*"[0-9a-f-]{36}"', common.split('workload_principal_ids')[-1], re.M))
ROTATED = {s['name'] for s in yaml.safe_load(open(os.path.join(INFRA, 'identity', 'secrets.yaml'), encoding='utf-8'))['secrets'] if s['rotation'] == 'rotator'}
USER_ROLES = {'Key Vault Crypto User', 'Key Vault Crypto Service Encryption User', 'Key Vault Secrets User'}
for w in reg['identities']:
    grants, roles, evidence = w.get('vault_grants', []), w.get('azure_roles', []), w.get('evidence_grants', [])
    if evidence and (evidence != ['append'] or w['name'] not in ('runner-platform', 'runner-release')):
        errors.append(f"{w['name']}: only the evidence filing and collection jobs' runners may hold an evidence grant, and only append, not {evidence}")
    mg = w.get('management_group_roles', [])
    if mg and (w['name'] != 'runner-landing-zone' or set(mg) - {'Contributor', 'Role Based Access Control Administrator'}):
        errors.append(f"{w['name']}: only the landing zone runner may hold management group roles, and only Contributor and the limited delegate role, not {mg}")
    if (grants or roles or evidence or mg) and w['name'] not in principals:
        errors.append(f"{w['name']}: has grants but no principal ID in spokes/common.tfvars")
    for g in grants:
        path = os.path.join(INFRA, 'landing-zone', 'spokes', f"{g['spoke']}.tfvars")
        if g['role'] == 'Key Vault Secrets Officer' and w['name'] == 'secret-rotator' and g['kind'] == 'secret':
            # The rotator alone may write, and only the secrets the register assigns it.
            if g['name'] not in ROTATED:
                errors.append(f"secret-rotator: may write only the secrets infra/identity/secrets.yaml rotates, not {g['name']}")
        elif g['kind'] not in ('key', 'secret') or g['role'] not in USER_ROLES:
            errors.append(f"{w['name']}: may hold only a user role on one key or secret, not {g['role']} on a {g['kind']}")
        elif not os.path.exists(path) or not re.search(rf"^  {re.escape(g['name'])}\s*=", open(path, encoding='utf-8').read(), re.M):
            errors.append(f"{w['name']}: {g['spoke']}'s vault holds no {g['kind']} named {g['name']}")
    for r in roles:
        if r['role'] not in ('Contributor', 'Reader'):
            errors.append(f"{w['name']}: {r['role']} is broader than a pipeline needs")
        if clusters(r['spoke']) is None:
            errors.append(f"{w['name']}: spoke {r['spoke']} does not exist")
        elif not r['spoke'].endswith('-devtest') and w['name'] != 'runner-release':
            errors.append(f"{w['name']}: only the release pipeline may reach {r['spoke']}")

# (12) Microsoft Graph roles.
GRAPH_READ = {'User.Read.All', 'GroupMember.Read.All'}
entra_vars = open(os.path.join(HERE, 'entra', 'kestrel.auto.tfvars'), encoding='utf-8').read()
entra_ids = dict(re.findall(r'^  ([a-z0-9-]+)\s*=\s*"([0-9a-f-]{36})"', entra_vars.split('workload_principal_ids')[-1], re.M))
common_ids = dict(re.findall(r'^  ([a-z0-9-]+)\s*=\s*"([0-9a-f-]{36})"', common.split('workload_principal_ids')[-1], re.M))
for w in reg['identities']:
    g = w.get('graph_roles', [])
    if g and (w['name'] != 'runner-release' or set(g) - GRAPH_READ):
        errors.append(f"{w['name']}: only the release runner may hold Graph roles, and only {sorted(GRAPH_READ)}, not {g}")
    if g and entra_ids.get(w['name']) != common_ids.get(w['name']):
        errors.append(f"{w['name']}: the Entra root's principal ID must match spokes/common.tfvars")
graph_pol = [d for _, d in docs if d['kind'] == 'CiliumClusterwideNetworkPolicy' and d['metadata']['name'] == 'release-runner-graph-egress']
if any(w.get('graph_roles') for w in reg['identities']) and (len(graph_pol) != 1 or graph_pol[0]['spec']['endpointSelector']['matchLabels'] !=
        {'k8s:io.kubernetes.pod.namespace': 'gitlab-runner-release', mech['pod_label']: 'true'}):
    errors.append('only the release runner namespace\'s labeled pods may reach Graph, through release-runner-graph-egress')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(reg['identities'])} workload identities, every runner federated, and pods reach only {', '.join(reg['entra_hosts'])} for tokens")
