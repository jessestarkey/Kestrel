"""Prove check_log_routing.py rejects logs that cannot reach Splunk.

Each case edits a copy of the files the check reads and runs the check on the copy.
Run from the repository root: python infra/policy/azure/test_check_log_routing.py
"""
import glob, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_log_routing.py')
EDGE, LOGVARS = 'landing-zone/edge/main.tf', 'landing-zone/logging/kestrel.auto.tfvars'
AKS_POLICY, INIT = 'policy/azure/definitions/kestrel-log-aks-audit.json', 'policy/azure/initiatives/kestrel-resource-logging.json'
CASES = {
    'the edge writing AzureDiagnostics': (EDGE, '  log_analytics_destination_type = "Dedicated"\n', ''),
    'the cluster audit policy accepting AzureDiagnostics': (AKS_POLICY, 'logAnalyticsDestinationType', 'logAnalyticsDestinationTypeX'),
    'a written table left out of the export': (LOGVARS, '"AKSAudit", ', ''),
    'AzureDiagnostics in the export': (LOGVARS, '"AzureActivity",', '"AzureActivity", "AzureDiagnostics",'),
    'an exported table nothing writes': (LOGVARS, '"AKSAudit",', '"AKSAudit", "AKSAuditAdmin",'),
    'Splunk not querying AzureDiagnostics': ('splunk/platform.yaml', 'query: AzureDiagnostics', 'query: AzureActivity'),
    'activity logs exported with no setting': (INIT, '"policyDefinitionName": "kestrel-log-activity"', '"policyDefinitionName": "kestrel-log-keyvault"'),
    'an Entra category with no table': (LOGVARS, '"ProvisioningLogs"', '"RiskyUsers"'),
    'a category with no table': (EDGE, 'category = "ApplicationGatewayFirewallLog"', 'category = "ApplicationGatewayUnknownLog"'),
    'a setting on an unmapped resource': (EDGE, 'target_resource_id             = azurerm_application_gateway.edge.id',
                                          'target_resource_id             = azurerm_api_management.edge.id'),
}


def copy(dst):
    """The policy files, the landing zone's configuration, and Splunk's platform file."""
    shutil.copytree(os.path.join(INFRA, 'policy', 'azure'), os.path.join(dst, 'policy', 'azure'),
                    ignore=shutil.ignore_patterns('__pycache__'))
    for path in glob.glob(os.path.join(INFRA, 'landing-zone', '**', '*.tf*'), recursive=True):
        if '.terraform' in path or path.endswith('.hcl'):
            continue
        out = os.path.join(dst, os.path.relpath(path, INFRA))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        shutil.copy(path, out)
    os.makedirs(os.path.join(dst, 'splunk'))
    shutil.copy(os.path.join(INFRA, 'splunk', 'platform.yaml'), os.path.join(dst, 'splunk', 'platform.yaml'))


failed = []
with tempfile.TemporaryDirectory() as tmp:
    base = os.path.join(tmp, 'base')
    copy(base)
    r = subprocess.run([sys.executable, CHECK, base], capture_output=True, text=True)
    if r.returncode:
        sys.exit('the unedited copy fails the check:\n' + r.stdout + r.stderr)
    for name, (rel, old, new) in CASES.items():
        work = os.path.join(tmp, 'case')
        shutil.rmtree(work, ignore_errors=True)
        shutil.copytree(base, work)
        path = os.path.join(work, rel)
        text = open(path, encoding='utf-8', newline='').read().replace('\r\n', '\n')
        if old not in text:
            sys.exit(f'{name}: the case no longer matches {rel}')
        open(path, 'w', encoding='utf-8', newline='\n').write(text.replace(old, new, 1))
        r = subprocess.run([sys.executable, CHECK, work], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        reason = (r.stderr.strip().splitlines() + ['', ''])[1].strip()
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}: {reason}")
if failed:
    sys.exit(f'{len(failed)} broken setups passed the check')
print(f'The real files pass, and {len(CASES)} broken setups are rejected')
