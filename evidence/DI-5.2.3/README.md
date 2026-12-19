# DI-5.2.3: Network Protection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-3 (partial) |

## What Was Done

Network protection now blocks connections to malicious addresses and domains on every Windows server and privileged access workstation. The defender_endpoint role sets `EnableNetworkProtection` to block, and on Windows Server it also sets `AllowNetworkProtectionOnWinServer`, which Microsoft requires there. The same setting enforces the custom network indicators of DI-5.4.5 and the web protection of DI-5.2.4.

RHEL differs, because Microsoft's Linux network protection detects suspicious outbound connections, and Microsoft states it does not yet block them. The register records RHEL as detect, with the hub firewalls' threat prevention and the DNS resolvers' malicious domain filtering blocking the same connections on the network. Splunk raises a medium finding on every Windows block or audit event, 1126 or 1125, and the forwarders now send the exploit protection channels as well.

No SC-7 is claimed, since boundary protection belongs to the Network and Environment focus area.

Items to confirm on a live system:
- That network protection is available in the DoD tenant, and that a Windows Server host blocks a test indicator.
- The event IDs network protection writes on the installed engine.

## Artifacts

| Artifact | Kind |
|---|---|
| [The host protection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/host-protection.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_host_protection.py), with its test | Real, in this repository |
| [The defender_endpoint role's protection tasks](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/tasks/protection_windows.yml) and [the daily read-back](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/files/verify-protection.ps1) | Real, in this repository |
| [The network protection detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-protection.yaml) | Real, in this repository |
| [CMP, Section 7](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#7-endpoint-security-controls) | Real, in this repository |
| The first block event from a Windows host | Notional, would exist in a live system |

## How It Was Verified

- The host protection check fails if network protection does not block on Windows, servers included, or if the RHEL detect mode loses its reason or cover.
- Its test proves each of those, and the settings playbook test confirms both values.
