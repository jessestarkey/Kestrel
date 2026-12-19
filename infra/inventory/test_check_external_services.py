"""Prove check_external_services.py rejects a broken external runtime service inventory.

Each case edits a copy of the inventory, in a temporary folder outside the repository,
and expects the check to fail.
Run from the repository root: python infra/inventory/test_check_external_services.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REG = open(os.path.join(HERE, 'external-services.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'a provider outside the register': ('    service: Azure AI Search, the finished report index\n    provider: azure', '    service: Azure AI Search, the finished report index\n    provider: acme-cloud'),
    'residency outside the SA-9(5) parameter': ('    residency: [US Gov Virginia]\n    retention: The index', '    residency: [US East]\n    retention: The index'),
    'Microsoft 365 data held in an Azure region': ('    residency: [Microsoft 365 DoD]', '    residency: [US Gov Virginia]'),
    'no incident notification terms': ('    incident_notification: The provider\'s IL5 terms, through its incident notification to the AO\'s designated contacts\n    egress: { private_endpoint: report-index }', '    egress: { private_endpoint: report-index }'),
    'a consumer that does not exist': ('      analyst-portal: {', '      ghost-app: {'),
    'a consumer with no credential': ('data: [CUI], credential: the portal\'s workload identity, through Entra authentication }', 'data: [CUI] }'),
    'a data class intake does not offer': ('      alert-triage: { purpose: Drafts a triage summary for each alert, data: [CUI]', '      alert-triage: { purpose: Drafts a triage summary for each alert, data: [Secret]'),
    'a service in use with no private endpoint': ('    egress: { private_endpoint: portal-database }', '    egress: { rule: anything }'),
    'a planned service with no phase': ('    status: planned\n    phase: 3\n', '    status: planned\n'),
    'a private endpoint nobody accounts for': ('  backup-store: The backup service writes to it, under the backup coverage baseline\n', ''),
    'a platform endpoint that is also an egress': ('  spoke-vaults: Applications read', '  report-index: Applications call it\n  spoke-vaults: Applications read'),
    'a model API caller missing': ('      alert-triage: { purpose: Drafts a triage summary for each alert, data: [CUI], credential: the alert triage service\'s managed identity }\n', ''),
}


def run(text):
    tmp = tempfile.mkdtemp()
    try:
        p = os.path.join(tmp, 'external-services.yaml')
        open(p, 'w', encoding='utf-8').write(text)
        return subprocess.run([sys.executable, os.path.join(HERE, 'check_external_services.py'), p], capture_output=True, text=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


r = run(REG)
if r.returncode:
    sys.exit(f'the sound inventory failed the check:\n{r.stdout}')
failed = []
for name, (old, new) in CASES.items():
    assert REG.count(old) == 1, f'{name}: the case no longer matches the inventory'
    r = run(REG.replace(old, new))
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken inventories passed the check')
print(f'{len(CASES)} broken inventories rejected')
