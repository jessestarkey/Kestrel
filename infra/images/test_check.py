"""Prove check.py rejects compute baselines that break one of its rules.

Each case copies infra/ to a temporary root, makes one edit, and runs the check there.
Run from the repository root: python infra/images/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
CASES = {
    'a firewall off the dedicated hosts': ('landing-zone/hub/main.tf', '  dedicated_host_group_id         = module.hosts.group_ids["zone${each.value}"]\n', ''),
    'a user pool off the dedicated hosts': ('landing-zone/modules/aks/main.tf', '  host_group_id           = var.host_group_id\n', ''),
    'a node size outside the hosts\' family': ('landing-zone/spokes/mt1-prod.tfvars', '{ vm_size = "Standard_D8s_v5", min_count = 2', '{ vm_size = "Standard_E8s_v5", min_count = 2'),
    'a firewall size outside the hub hosts\' family': ('landing-zone/hub/kestrel.auto.tfvars', 'firewall_size    = "Standard_D16s_v5"', 'firewall_size    = "Standard_E104i_v5"'),
    'a dev/test spoke missing its stage cluster': ('landing-zone/spokes/mt2-devtest.tfvars', '  stage = {', '  qa = {'),
    'no runners pool in Platform Prod': ('landing-zone/spokes/plat-prod.tfvars', '      runners = {', '      jobs = {'),
    'an image built in the cloud': ('images/servers.pkr.hcl', 'source "qemu" "windows_server" {', 'source "azure-arm" "vdi" {\n}\n\nsource "qemu" "windows_server" {'),
    'a server image without its STIG role': ('ansible/image-rhel9.yml', '    - role: stig_rhel9\n', '    - role: common\n'),
    'a base image pinned by tag': ('images/containers/build-base/Containerfile', 'kestrel-ubi9-minimal@sha256:1111111111111111111111111111111111111111111111111111111111111111', 'kestrel-ubi9-minimal:2027.08'),
    'an image from outside the approved bases': ('images/containers/ubi9-minimal/Containerfile', 'artifactory.kestrel.mil/ironbank/ironbank/redhat/ubi/ubi9-minimal@', 'docker.io/library/alpine@'),
    'an image that ends as root': ('images/containers/build-base/Containerfile', '\nUSER 10001\n', '\n'),
    'a namespace without the restricted standard': ('kubernetes/baseline/namespace.yaml', '    pod-security.kubernetes.io/enforce: restricted\n', '    pod-security.kubernetes.io/enforce: baseline\n'),
    'a namespace that only denies ingress': ('kubernetes/baseline/namespace.yaml', 'name: default-deny\n  namespace: workload\nspec:\n  podSelector: {}\n  policyTypes: [Ingress, Egress]', 'name: default-deny\n  namespace: workload\nspec:\n  podSelector: {}\n  policyTypes: [Ingress]'),
    'kube-bench on an old benchmark': ('kubernetes/baseline/kube-bench.yaml', '"--benchmark", "aks-1.8"', '"--benchmark", "aks-1.0"'),
    'kube-bench on latest': ('kubernetes/baseline/kube-bench.yaml', 'kube-bench:v0.17.0', 'kube-bench:latest'),
    'a VDI build VM off the dedicated hosts': ('images/vdi/build-vdi-image.sh', '--host-group "$host_group" --subnet', '--subnet'),
    'a VDI build disk on platform keys': ('images/vdi/build-vdi-image.sh', ' --os-disk-encryption-set "$disk_set"', ''),
    'a VDI build VM with a public address': ('images/vdi/build-vdi-image.sh', '--public-ip-address "" --nsg ""', '--nsg ""'),
    'a VDI image that is never generalized': ('images/vdi/build-vdi-image.sh', 'run generalize-vdi.ps1 KESTREL-GENERALIZE-OK "BuildAccount=$account"', ''),
    'VDI hardening that skips the checksum': ('images/vdi/harden-vdi.ps1', '$hash = (Get-FileHash -Path $zip -Algorithm SHA256).Hash', '$hash = $item.Sha256'),
    'a GPO package from outside Artifactory': ('images/vdi/vdi-image.json', '"url": "https://artifactory.kestrel.mil/artifactory/disa/', '"url": "https://example.com/disa/'),
    'a VDI build size outside the hosts\' family': ('images/vdi/vdi-image.json', '"vm_size": "Standard_D8s_v5"', '"vm_size": "Standard_NV12ads_A10_v5"'),
    'the whole VDI spoke allowed into Platform Prod': ('network/rulebase.yaml', 'source: [vdi-image-build]', 'source: [vdi]'),
    'a controller on a production network': ('ansible/inventories/datacenter/hosts.yml', 'dc-kvm-03-bmc.kestrel.mil: { bmc_address: 10.10.250.13 }', 'dc-kvm-03-bmc.kestrel.mil: { bmc_address: 10.10.5.13 }'),
}

ignore = shutil.ignore_patterns('.terraform', '.terraform.lock.hcl', '.ansible', '__pycache__', 'results')
failed = []
for name, (rel, old, new) in CASES.items():
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(INFRA, os.path.join(tmp, 'infra'), ignore=ignore)
        path = os.path.join(tmp, 'infra', rel)
        text = open(path, encoding='utf-8').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
        open(path, 'w', encoding='utf-8').write(text.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), tmp], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken baselines passed the check')
print(f'{len(CASES)} broken baselines rejected')
