"""Check that every cluster and registry gets its audit configuration at provisioning.
DE-2.3.2 to DE-2.3.4.

The rules:
  (1) Every AKS cluster is built from the AKS module, so it cannot be built without its
      logging.
  (2) The module sends the API server audit log, runs the Defender for Containers sensor
      against the security workspace, and associates a Container Insights rule that
      collects container output, Kubernetes events, and the pod and container inventories.
  (3) Every spoke enables the Containers plan, and the response binding covers it, so a
      runtime detection opens or joins an incident record.
  (4) Each Container Insights table reaches the k8s index, by export and routing or by a
      Splunk query.
  (5) Artifactory's webhooks send every local repository's image push, deletion, and
      promotion, and every file deployment, move, copy, and deletion, to the collector
      with a sourcetype the source register defines in the k8s index. Container registries
      in Azure are logged by the resource logging initiative.

Run from the repository root: python infra/policy/azure/check_container_logging.py [infra-dir]
"""
import glob, json, os, re, sys
import yaml

INFRA = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LZ = os.path.join(INFRA, 'landing-zone')
read = lambda *p: open(os.path.join(INFRA, *p), encoding='utf-8').read()
errors = []
STREAMS = ['Microsoft-ContainerLogV2', 'Microsoft-KubeEvents', 'Microsoft-KubePodInventory', 'Microsoft-ContainerInventory']

# (1) No cluster outside the module.
for path in glob.glob(os.path.join(LZ, '**', '*.tf'), recursive=True):
    rel = os.path.relpath(path, LZ).replace(os.sep, '/')
    if '.terraform' in rel or rel.startswith('modules/aks/'):
        continue
    if 'resource "azurerm_kubernetes_cluster"' in open(path, encoding='utf-8').read():
        errors.append(f'{rel}: builds an AKS cluster outside the AKS module, so its logging is not inherited')

# (2) The module.
aks, aks_vars = read('landing-zone', 'modules', 'aks', 'main.tf'), read('landing-zone', 'modules', 'aks', 'variables.tf')
if not re.search(r'category\s*=\s*"kube-audit"', aks):
    errors.append('the AKS module does not send kube-audit')
if not re.search(r'microsoft_defender\s*\{\s*log_analytics_workspace_id\s*=\s*var\.log_analytics_workspace_id', aks):
    errors.append('the AKS module does not run the Defender for Containers sensor against the security workspace')
if not re.search(r'resource "azurerm_monitor_data_collection_rule_association" "container_insights"', aks) \
        or 'target_resource_id      = azurerm_kubernetes_cluster.this.id' not in aks:
    errors.append('the AKS module associates no Container Insights rule with the cluster')
m = re.search(r'variable "container_insights_streams" \{.*?default\s*=\s*\[(.*?)\]', aks_vars, re.S)
streams = re.findall(r'"([\w-]+)"', m.group(1)) if m else []
for s in STREAMS:
    if s not in streams:
        errors.append(f'the AKS module does not collect {s} by default')
    if f'"{s}"' not in (re.search(r'validation \{(.*?)\n  \}', aks_vars[aks_vars.find('container_insights_streams'):], re.S) or [None, ''])[1]:
        errors.append(f'the AKS module lets a cluster drop {s}')

# (3) The Containers plan and its binding.
if not re.search(r'resource_type\s*=\s*"Containers"', read('landing-zone', 'spoke', 'defender.tf')):
    errors.append('the spokes do not enable Defender for Containers')
bind = yaml.safe_load(read('response', 'threat-protection.yaml'))['binding']
if 'Containers' not in bind['plans'] or not any(r['match'].startswith('K8S') for r in bind['runbook_for']):
    errors.append('the response binding does not cover Defender for Containers and route its K8S alerts to a runbook')

# (4) Container Insights tables reach the k8s index.
tables = yaml.safe_load(read('policy', 'azure', 'log-tables.yaml')).get('container_insights') or {}
platform = yaml.safe_load(read('splunk', 'platform.yaml'))['cloud_inputs']
routed = set(platform['route_tables'].get('k8s', []))
queried = {q['query'].split('|')[0].strip() for q in platform['kql'] if q['index'] == 'k8s'}
exported = set(re.findall(r'"(\w+)"', re.search(r'exported_tables\s*=\s*\[(.*?)\]', read('landing-zone', 'logging', 'kestrel.auto.tfvars'), re.S).group(1)))
for s in streams:
    t = tables.get(s)
    if not t:
        errors.append(f'{s}: no table in log-tables.yaml')
    elif not ((t in exported and t in routed) or t in queried):
        errors.append(f'{t}: does not reach the k8s index, by export and routing or by a query')

# (5) Registries.
hooks = read('artifactory', 'webhooks.tf')
sources = {x['id']: x for x in yaml.safe_load(read('splunk', 'sources.yaml'))['sources']}
for rtype, events in (('artifactory_docker_webhook', {'pushed', 'deleted', 'promoted'}),
                      ('artifactory_artifact_webhook', {'deployed', 'deleted', 'moved', 'copied'})):
    b = re.search(r'resource "' + rtype + r'" "\w+" \{(.*?)\n\}', hooks, re.S)
    if not b:
        errors.append(f'Artifactory has no {rtype}')
        continue
    got = set(re.findall(r'"(\w+)"', re.search(r'event_types\s*=\s*\[(.*?)\]', b.group(1)).group(1)))
    if events - got:
        errors.append(f'{rtype}: does not send {", ".join(sorted(events - got))}')
    if not re.search(r'any_local\s*=\s*true', b.group(1)):
        errors.append(f'{rtype}: does not cover every local repository')
url = re.search(r'hec_registry_url\s*=\s*"([^"]+)"', hooks)
st = re.search(r'sourcetype=([^&"]+)', url.group(1)).group(1) if url else None
src = [x for x in sources.values() if st in ([x['parser'].get('sourcetype')] if isinstance(x['parser'].get('sourcetype'), str) else x['parser'].get('sourcetype') or [])]
if not url or not url.group(1).startswith('https://') or not src or src[0]['index'] != 'k8s' or 'index=k8s' not in url.group(1):
    errors.append('the registry webhooks do not post over TLS to a source the register defines in the k8s index')
init = json.loads(read('policy', 'azure', 'initiatives', 'kestrel-resource-logging.json'))
if 'kestrel-log-container-registry' not in {r['policyDefinitionName'] for r in init['properties']['policyDefinitions']}:
    errors.append('container registries in Azure are not in the resource logging initiative')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'Every cluster inherits its audit log, runtime sensor, and {len(streams)} Container Insights streams from the AKS module, '
      'and every registry event reaches Splunk')
