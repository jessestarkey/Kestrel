"""Check that every managed service logs to the security workspace. DE-2.2.8 and DE-2.3.5.

Each managed service in the service integration register must be covered by a logging
definition in the resource logging initiative, or by a diagnostic setting its own module
deploys, or both. The initiative must be assigned with the identity, roles, and
remediation a deployIfNotExists definition needs.

Run from the repository root: python infra/policy/azure/check_logging.py [initiative]
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
init = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'initiatives', 'kestrel-resource-logging.json'), encoding='utf-8'))
in_init = {r['policyDefinitionName'] for r in init['properties']['policyDefinitions']}
services = yaml.safe_load(open(os.path.join(INFRA, 'network', 'service-integration.yaml'), encoding='utf-8'))['services']
read = lambda *p: open(os.path.join(INFRA, 'landing-zone', *p), encoding='utf-8').read()
errors = []

# How each managed service logs: the definitions that deploy or check its diagnostic
# setting, and the module that sets one when it builds the service.
COVER = {
    'app-gateway': ([], ('edge', 'main.tf')),
    'api-management': (['kestrel-log-api-management'], None),
    'aks-': (['kestrel-log-aks-audit'], ('modules', 'aks', 'main.tf')),
    'aml-training': (['kestrel-log-ml-workspace'], None),
    'aci-agent-tools': (['kestrel-log-container-instances'], None),
    'foundation-model': (['kestrel-log-ai-services'], None),
    'report-index': (['kestrel-log-search'], None),
    'agent-memory': (['kestrel-log-search'], None),
    'portal-database': (['kestrel-log-sql-database', 'kestrel-log-sql-auditing'], None),
    'spoke-vaults': (['kestrel-log-keyvault'], ('modules', 'key-vault', 'main.tf')),
    'security-export': (['kestrel-log-eventhub'], None),
    'vuln-database': ([], ('databases', 'main.tf')),
    'confluence-database': ([], ('databases', 'main.tf')),
    'confluence-shared-home': ([], ('file-shares', 'main.tf')),
    'security-workspace': (['kestrel-log-workspace'], None),
    'evidence-repository': (['kestrel-log-storage-blob'], None),
    'backup-store': (['kestrel-log-storage-blob'], None),
}
for s in services:
    key = next((k for k in COVER if s['id'] == k or (k.endswith('-') and s['id'].startswith(k))), None)
    if not key:
        errors.append(f"{s['id']}: a managed service with no logging coverage recorded")
        continue
    defs, module = COVER[key]
    for d in defs:
        if d not in in_init:
            errors.append(f"{s['id']}: {d} is not in the resource logging initiative")
        elif not os.path.exists(os.path.join(HERE, 'definitions', f'{d}.json')):
            errors.append(f"{s['id']}: {d} has no definition file")
    if module and 'azurerm_monitor_diagnostic_setting' not in read(*module):
        errors.append(f"{s['id']}: its module deploys no diagnostic setting")
    if not defs and not module:
        errors.append(f"{s['id']}: neither a definition nor its module logs it")

# The AKS module's setting must carry the API server audit log.
if not re.search(r'category\s*=\s*"kube-audit"', read('modules', 'aks', 'main.tf')):
    errors.append('the AKS module does not send kube-audit')

# Storage's data-plane logs, the platform's own workspace, and its Event Hub export.
for d in ('kestrel-log-storage-blob', 'kestrel-log-storage-file', 'kestrel-log-storage-queue', 'kestrel-log-storage-table',
          'kestrel-log-workspace', 'kestrel-log-eventhub'):
    if d not in in_init:
        errors.append(f'{d} is not in the resource logging initiative')

mgmt = read('management', 'main.tf')
block = re.search(r'"kestrel-logging" = \{(.*?)\n    \}', mgmt, re.S)
if not block or not all(x in block.group(1) for x in ('identity   = true', 'remediate = true', 'logAnalytics')):
    errors.append('the logging initiative is not assigned with an identity, remediation, and the workspace')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(services)} managed services log to the security workspace, through {len(in_init)} logging definitions and their modules.')
