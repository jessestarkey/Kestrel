# DI-5.3.4: Security Function Isolation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-3 (full) |

## What Was Done

Each host's security functions now run apart from the rest of its operating system. On Windows, the defender_endpoint role turns on virtualization-based security with memory integrity on every server and privileged access workstation, and Credential Guard with its UEFI lock on every one but the domain controllers. Memory integrity keeps an unsigned driver from reaching the kernel, where it could switch off the protected Defender processes. Credential Guard keeps credential secrets in the isolated environment, away from LSASS. The platform requirement is Secure Boot alone, since Microsoft documents that Azure virtual machines do not run memory integrity with DMA protection.

On RHEL, SELinux runs enforcing under the STIG, and Secure Boot brings kernel lockdown in integrity mode, which keeps root from changing the running kernel or loading an unsigned module. The daily verification reads each back: `Win32_DeviceGuard` on Windows, and `getenforce` and the kernel's lockdown file on RHEL. The settings take effect at the next restart, which the patch window provides, and the verification fails a host until they run.

Microsoft documents memory integrity in Hyper-V guests, but not in other hypervisors. The Windows servers in the data center run on KVM, and whether a KVM guest runs virtualization-based security depends on the guest definition exposing virtualization to it. The verification will show any host where it does not.

Items to confirm on a live system:
- Virtualization-based security and memory integrity running on a Windows Server 2022 guest on the KVM hosts, and the guest definition change if not.
- Microsoft's guidance for Credential Guard on domain controllers, which this design leaves off.
- Kernel lockdown in integrity mode on a RHEL 9 host booted with Secure Boot.

## Artifacts

| Artifact | Kind |
|---|---|
| [The isolation settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/defaults/main.yml) and [their tasks](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/tasks/protection_windows.yml) | Real, in this repository |
| [The Windows read-back](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/files/verify-protection.ps1) and [the RHEL read-back](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/tasks/verify_protection_linux.yml) | Real, in this repository |
| [The host protection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/host-protection.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_host_protection.py), with its test | Real, in this repository |
| The first verification run with isolation running on every host | Notional, would exist in a live system |

## How It Was Verified

- The host protection check fails if memory integrity is off, if DMA protection is required, if Credential Guard is left off anywhere but the domain controllers, or if SELinux is not enforcing.
- Its test proves each of those, and the settings playbook test confirms the isolation values.
