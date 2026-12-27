# DI-5.4.10: Boot Integrity and Device Health Attestation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-03, on the demo clock |
| Story | [DI-5.4](https://github.com/jessestarkey/Kestrel/issues/293) |
| Issue | [#303](https://github.com/jessestarkey/Kestrel/issues/303) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-112](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(9) (partial), SI-7(10) (partial), SI-6 (partial) |

## What Was Done

Boot integrity now has a check at every layer KESTREL runs. The physical servers already had to report Secure Boot and an enabled TPM through Redfish, and the server images were already built and booted with Secure Boot firmware and a vTPM. What was missing was a check that each running server actually booted that way, and the result of the Trusted Launch pilot that CCB-2027-075 required.

The defender_endpoint role's verification now checks boot integrity on every host it reaches. On RHEL, mokutil must report Secure Boot enabled for the current boot, and the kernel must report a TPM 2.0. On Windows, Confirm-SecureBootUEFI must return true, and Win32_Tpm must report an enabled, activated TPM 2.0. The daily verification job runs it, so a server whose firmware or KVM guest definition lacks either fails the job and surfaces for reconciliation. The privileged access workstations also report Secure Boot and TPM health to Intune through their compliance policy.

The pilot answered the condition. Azure Government support confirmed Trusted Launch on dedicated hosts in both US Gov regions, and a pilot session host on the VDI spoke's hosts booted with Secure Boot and a vTPM (see [the delivery record](delivery-trusted-launch.md)). The endpoint coverage baseline records the VDI session hosts' boot setting as in-place, and the provider register records the item as confirmed.

The endpoint coverage check now fails if the verification stops checking Secure Boot or the TPM on either system, or if the role stops requiring them.

Two parts remain outside this activity. First, remote attestation of a cloud virtual machine's boot comes from Defender for Cloud, which CCB-2027-075 holds, so Trusted Launch hosts are not attested remotely until it lifts. Second, AKS node pools take Trusted Launch only after KESTREL moves past its pinned azurerm 4.14. On premises, the daily check reads each host's own report of its boot, which is local verification rather than remote measured-boot attestation.

Items to confirm on a live system:
- The first daily verification run's list of hosts that fail the boot check, and the reconciliation of each.
- That mokutil and the TPM's sysfs version file are present on the installed RHEL 9 image.
- Whether the DoD tenant's Defender Vulnerability Management reports its Secure Boot recommendation, scid-2100, which needs the Defender Vulnerability Management add-on.

## Artifacts

| Artifact | Kind |
|---|---|
| [The defender_endpoint role's verification](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/defender_endpoint/tasks) and [the daily verification playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-endpoint-protection.yml) | Real, in this repository |
| [The endpoint coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/coverage.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check.py), with its test | Real, in this repository |
| [The provider authorization register](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/providers.yaml), item `trusted-launch-dedicated-hosts` | Real, in this repository |
| [The Trusted Launch delivery record](delivery-trusted-launch.md) | Notional |
| The pilot session host's security profile, and the first verification run's results | Notional |

## How It Was Verified

- The endpoint coverage check fails if a class's in-place boot setting is not in the file it names, including the verification's Secure Boot check.
- It fails if the RHEL or Windows verification stops reading Secure Boot or the TPM, or if the role stops requiring a TPM 2.0.
- ansible-lint passes on the role.
- Microsoft's Trusted Launch documentation lists every Azure Government region and does not name dedicated hosts among its unsupported features.
