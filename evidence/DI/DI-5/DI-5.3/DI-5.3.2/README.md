# DI-5.3.2: Tamper Protection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [DI-5.3](https://github.com/jessestarkey/Kestrel/issues/288) |
| Issue | [#290](https://github.com/jessestarkey/Kestrel/issues/290) |
| Performed by | Tier 0 administrators, with the Security Team |
| Approved by | Configuration Control Board, CCB-2027-093 |
| Controls supported | SI-7 (partial) |

## What Was Done

Tamper protection is turned on tenant-wide in the Microsoft 365 DoD tenant for every Windows host. After that, a local administrator, a script, or Group Policy cannot switch off Defender's real-time protection or remove the agent. Microsoft records a blocked Group Policy change as Event ID 5013.

The coverage register now names the setting's owner, the Tier 0 Identity Administrators, through Entra's Security Administrator role. Each change needs the Security Team's approval through a change record. The check fails if any other group holds a role that can change the setting.

KESTREL EDR Responders also hold Security Operator, which can change it. They are recorded as an interim holder until ID-4.1.2 moves them to a Defender role without that permission.

On Red Hat Enterprise Linux, Microsoft offers tamper protection only in audit mode, in preview. Each RHEL class records audit mode, and the check fails a Linux class that claims to block. To make up the difference, Splunk raises a high alert for every tampering attempt on any host. Tier 0 RHEL hosts also keep AIDE file integrity monitoring over the agent's files.

The daily verification playbook confirms tamper protection on each Windows host through `IsTamperProtected`, and audit mode on each RHEL host through `mdatp health`.

Items to confirm on a live system:
- The tenant-wide setting in the Defender portal, shown as on for Windows devices.
- That each RHEL 9 kernel supports eBPF with BTF, and that each host reaches the Defender configuration endpoint tamper protection needs.
- A test tamper attempt on a non-production host reaching Splunk as a high alert.

## Artifacts

| Artifact | Kind |
|---|---|
| [The endpoint coverage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/coverage.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check.py), with its test | Real, in this repository |
| [The daily verification playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-endpoint-protection.yml) and [its tasks](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/defender_endpoint/tasks) | Real, in this repository |
| [The tampering detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-protection.yaml) | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 7, version 0.23 | Real, in this repository |
| The tenant setting, and the first test tamper alert | Notional |
