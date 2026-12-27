# DA-2.4.1: Encryption for VMs and Storage

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-09-30, on the demo clock |
| Story | [DA-2.4](https://github.com/jessestarkey/Kestrel/issues/1017) |
| Issue | [#1018](https://github.com/jessestarkey/Kestrel/issues/1018) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-28 (partial), SC-28(1) (partial) |

## What Was Done

An Azure Policy initiative at the KESTREL management group denies a virtual machine, scale set, or node pool without encryption at the host. It also denies any disk, cluster, storage account, SQL server, AI Search service, AI services account, or container group without a customer-managed key, and reports any Machine Learning workspace without one. Each rule mirrors one of Microsoft's built-in definitions. Conftest rules stop the same gaps in each OpenTofu plan.

Deny would have blocked two things KESTREL already builds, so both now use customer-managed disk keys. The hub firewalls' disks use the hub's fw-disks key, through a disk encryption set and a new hub vault with its recovery vault. The VDI build VM's disk uses the VDI spoke's desktop-disks key.

On premises, each KVM host keeps its guests' disks on one LUKS2 volume, AES-XTS with a 512-bit key, bound through Clevis to the host's TPM 2.0. The image build host keeps its image library the same way. Guests do not encrypt their own partitions, a deviation from the RHEL 9 STIG's CAT I rule RHEL-09-231190 that the board approved. StorageGRID and Veeam encrypt under keys from the HSMs when they are built.

## Artifacts

| Artifact | Kind |
|---|---|
| [The encryption at rest initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-encryption-at-rest.json) and its [definitions](https://github.com/jessestarkey/Kestrel/tree/main/infra/policy/azure/definitions), assigned by the [management root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/main.tf) | Real, in this repository |
| [The Conftest encryption rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/encryption.rego) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/plan_test.rego) | Real, in this repository |
| [The cloud hub](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/hub) and [the VDI gallery root](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/vdi-images), with their disk encryption sets | Real, in this repository |
| [The kvm_storage_encryption role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/kvm_storage_encryption), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/encrypt-kvm-storage.yml), and the deviation in [the RHEL 9 image playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/image-rhel9.yml) | Real, in this repository |
| [KMP, Section 2, Key Ownership and Vault Infrastructure](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#2-key-ownership-and-vault-infrastructure) | Real, in this repository |
| [Decision CCB-2027-018](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The initiative's compliance state in Azure Policy, and each KVM host's Clevis binding | Notional, would exist in a live system |

## How It Was Verified

- The policy check confirms every definition and the initiative are consistent. The Conftest tests confirm a VM without host encryption, a VM, cluster, or node pool off customer-managed keys, and storage or SQL on platform keys are each denied.
- The hub's tests confirm each firewall disk uses the hub's disk encryption set and imported key, and the gallery's tests do the same for the VDI disks. The compute check rejects a VDI build disk on platform keys.
- The KVM storage settings test confirms the volume unlocks only on the host's Secure Boot state, and that partition encryption is the guests' only, approved deviation. They run in the Validate infrastructure workflow.
