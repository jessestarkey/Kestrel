# DI-5.3.1: Exploit Protection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-16 (partial) |

## What Was Done

Exploit protection now runs system-wide on every Windows host and on every RHEL host. On Windows, the defender_endpoint role writes KESTREL's exploit protection file and imports it with `Set-ProcessMitigation -PolicyFilePath`, as Microsoft documents. The file turns on DEP, bottom-up and high-entropy ASLR, control flow guard, SEHOP, and heap termination on corruption. On RHEL, the STIG already sets full address space randomization, restricted kernel pointers, and restricted process tracing, and the register names those rules so that no STIG deviation can quietly drop one.

The daily verification reads every setting back on both systems, through `Get-ProcessMitigation -System` on Windows and `sysctl` on RHEL. Windows hosts now forward the Security-Mitigations event channels, and Splunk raises a high finding when a mitigation stops a process.

The protection covers only the agentable fleet that the role reaches. Fleet equipment and the appliances the coverage baseline excludes are outside it, and the Application focus area's compiler and linker hardening holds the build half of SI-16.

Items to confirm on a live system:
- That the import leaves no running server application broken, starting with the CyberArk and Veeam services on a test host.
- The Security-Mitigations event fields on Windows Server 2022.

## Artifacts

| Artifact | Kind |
|---|---|
| [The exploit protection template](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/templates/exploit-protection.xml.j2), [its settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/defaults/main.yml), and [its tasks](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/tasks/protection_windows.yml) | Real, in this repository |
| [The Windows read-back](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/files/verify-protection.ps1) and [the RHEL read-back](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/tasks/verify_protection_linux.yml) | Real, in this repository |
| [The host protection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/host-protection.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_host_protection.py), with its test | Real, in this repository |
| [The exploit protection detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-protection.yaml) | Real, in this repository |
| The first verification run with every mitigation on | Notional, would exist in a live system |

## How It Was Verified

- The host protection check fails if any listed mitigation is off on Windows, if RHEL loses full ASLR, or if a STIG deviation deselects a rule the register relies on.
- Its test proves the first two, and the settings playbook test renders the exploit protection file and confirms each mitigation in it.
