"""Prove check_container_logging.py rejects a cluster or registry that would lose its audit.

Each case copies the files the check reads into a temporary folder outside the
repository, breaks one, and expects the check to fail for its own reason.
Run from the repository root: python infra/policy/azure/test_check_container_logging.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_container_logging.py')
FILES = ['landing-zone/modules/aks/main.tf', 'landing-zone/modules/aks/variables.tf', 'landing-zone/spoke/defender.tf',
         'landing-zone/logging/kestrel.auto.tfvars', 'response/threat-protection.yaml', 'policy/azure/log-tables.yaml',
         'policy/azure/initiatives/kestrel-resource-logging.json', 'splunk/platform.yaml', 'splunk/sources.yaml',
         'artifactory/webhooks.tf']
CASES = {
    'a cluster built outside the module': ('landing-zone/edge/extra.tf', None, 'resource "azurerm_kubernetes_cluster" "rogue" {\n}\n', 'outside the AKS module'),
    'no runtime sensor': ('landing-zone/modules/aks/main.tf', 'microsoft_defender {', 'security_profile_off {', 'Defender for Containers sensor'),
    'no Container Insights rule on the cluster': ('landing-zone/modules/aks/main.tf', 'resource "azurerm_monitor_data_collection_rule_association" "container_insights"',
                                                  'resource "azurerm_monitor_data_collection_rule_association" "other"', 'associates no Container Insights rule'),
    'Kubernetes events not collected': ('landing-zone/modules/aks/variables.tf', '"Microsoft-ContainerLogV2", "Microsoft-KubeEvents", "Microsoft-KubePodInventory",',
                                        '"Microsoft-ContainerLogV2", "Microsoft-KubePodInventory",', 'does not collect Microsoft-KubeEvents'),
    'the Containers plan off': ('landing-zone/spoke/defender.tf', 'resource_type = "Containers"', 'resource_type = "Api"', 'do not enable Defender for Containers'),
    'the plan unbound': ('response/threat-protection.yaml', 'CloudPosture, Containers, Arm, AI]', 'CloudPosture, Arm, AI]', 'response binding'),
    'pod inventory never exported': ('landing-zone/logging/kestrel.auto.tfvars', '"KubeEvents", "KubePodInventory",', '"KubeEvents",', 'KubePodInventory: does not reach'),
    'registry deletions not sent': ('artifactory/webhooks.tf', 'event_types = ["pushed", "deleted", "promoted"]', 'event_types = ["pushed", "promoted"]', 'does not send deleted'),
    'only named repositories covered': ('artifactory/webhooks.tf', 'any_local     = true', 'any_local     = false', 'every local repository'),
    'events posted in the clear': ('artifactory/webhooks.tf', 'https://dc-splunk-hf-01', 'http://dc-splunk-hf-01', 'over TLS'),
}


def setup(tmp):
    for f in FILES:
        os.makedirs(os.path.dirname(os.path.join(tmp, f)), exist_ok=True)
        shutil.copy(os.path.join(INFRA, f), os.path.join(tmp, f))


failed = []
for name, (f, old, new, expect) in CASES.items():
    tmp = tempfile.mkdtemp()
    try:
        setup(tmp)
        path = os.path.join(tmp, f)
        if old is None:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, 'w', encoding='utf-8').write(new)
        else:
            text = open(path, encoding='utf-8').read()
            assert text.count(old) >= 1, f'{name}: the case no longer matches {f}'
            open(path, 'w', encoding='utf-8').write(text.replace(old, new, 1))
        r = subprocess.run([sys.executable, CHECK, tmp], capture_output=True, text=True)
        out = r.stdout + r.stderr
        if r.returncode == 0 or expect not in out:
            failed.append(f'{name}: expected a failure naming "{expect}", got: {out.strip()[:300]}')
        else:
            print(f'rejected: {name}')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
tmp = tempfile.mkdtemp()
try:
    setup(tmp)
    r = subprocess.run([sys.executable, CHECK, tmp], capture_output=True, text=True)
    if r.returncode:
        failed.append('the sound copy failed: ' + r.stdout)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit('\n'.join(failed))
print(f'The sound files pass, and {len(CASES)} broken copies are rejected')
