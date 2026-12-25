"""Prove check_service_firewalls.py rejects code or a register that breaks one of its rules.

Each case copies the files the check reads into a scratch repository, breaks one, and
runs the check against the copy.
Run from the repository root: python infra/network/test_check_service_firewalls.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_service_firewalls.py')
REG = 'infra/network/service-firewalls.yaml'
EVIDENCE = 'infra/landing-zone/evidence/main.tf'
LOGGING = 'infra/landing-zone/logging/main.tf'
DATABASES = 'infra/landing-zone/databases/main.tf'

# Each case: the file it breaks, the text it replaces, and the replacement.
CASES = {
    'a storage account with no firewall block': (EVIDENCE, '  network_rules {\n    default_action = "Deny"\n    bypass         = ["None"]\n  }\n', ''),
    'a firewall that allows by default': (EVIDENCE, 'default_action = "Deny"', 'default_action = "Allow"'),
    'a firewall that admits an IP range': (EVIDENCE, '    bypass         = ["None"]\n', '    bypass         = ["None"]\n    ip_rules       = ["203.0.113.0/24"]\n'),
    'trusted services let through without an exception': (EVIDENCE, 'bypass         = ["None"]', 'bypass         = ["AzureServices"]'),
    'a namespace trusting Azure services': (LOGGING, 'trusted_service_access_enabled = false', 'trusted_service_access_enabled = true'),
    'a public database server': (DATABASES, 'public_network_access_enabled = false', 'public_network_access_enabled = true'),
    'a workspace queried from the internet': (LOGGING, 'internet_query_enabled       = false\n  tags                         = var.tags\n}\n\n# Premium', 'internet_query_enabled       = true\n  tags                         = var.tags\n}\n\n# Premium'),
    'a firewall rule resource': (DATABASES, 'resource "azurerm_postgresql_flexible_server_database" "this" {',
                                 'resource "azurerm_postgresql_flexible_server_firewall_rule" "office" {\n  name = "office"\n}\n\nresource "azurerm_postgresql_flexible_server_database" "this" {'),
    'a service with no entry': (REG, '  - id: evidence-repository\n    integration: evidence-repository\n    resource: { root: infra/landing-zone/evidence, type: azurerm_storage_account, name: evidence }\n',
                                '  - id: evidence-repository\n    integration: evidence-repository\n    planned: { phase: 2, type: azurerm_storage_account }\n'),
    'a private endpoint service left out': (REG, '    integration: report-index\n', '    integration: null\n'),
    'an exception the board never granted': (REG, '    exception: CCB-2027-022\n', '    exception: CCB-2027-999\n'),
    'a source no rule carries': (REG, '      - { from: dc-backup, flows: [F20] }', '      - { from: dc-backup, flows: [F49] }'),
    'a subnet the spoke lacks': (REG, '      - { from: own-spoke, subnets: [aks, workloads] }', '      - { from: own-spoke, subnets: [aks, gpu] }'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    for name, (rel, old, new) in CASES.items():
        repo = os.path.join(tmp, name.replace(' ', '-'))
        for d in ('infra/network', 'infra/landing-zone'):
            shutil.copytree(os.path.join(ROOT, d), os.path.join(repo, d), ignore=shutil.ignore_patterns('.terraform*'))
        os.makedirs(os.path.join(repo, 'infra', 'policy'))
        shutil.copy(os.path.join(ROOT, 'infra', 'policy', 'exemptions.yaml'), os.path.join(repo, 'infra', 'policy'))
        path = os.path.join(repo, rel)
        text = open(path, encoding='utf-8').read().replace('\r\n', '\n')
        assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
        open(path, 'w', encoding='utf-8').write(text.replace(old, new))
        r = subprocess.run([sys.executable, CHECK, os.path.join(repo, REG), repo], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken setups passed the check')
print(f'{len(CASES)} broken setups rejected')
