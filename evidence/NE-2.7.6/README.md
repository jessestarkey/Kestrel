# NE-2.7.6: Virtual Desktop Monitoring and Alerting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-17(1) (partial) |

## What Was Done

Every host pool and the VDI workspace now send their diagnostics to the security workspace, which exports the WVD tables to Splunk. The categories cover connections, errors, checkpoints, management, host registrations, network data, and feeds.

Splunk raises an account failing to connect five times in 15 minutes, and an account holding sessions from two client addresses within an hour. It also raises a session host registering under a name the VDI root never gives, and 26 hours without a checkpoint.

The remote access register names the categories, and its check holds the VDI root and the detections to them.

Items to confirm on a live system:
- The WVD tables carry UserName, ClientSideIPAddress, SessionHostName, and CodeSymbolic as the detections read them, owned by the Security Team, by 2028-09-30.
- Data export accepts the WVD tables in Azure Government, owned by the Platform Team, by 2028-09-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The remote access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/remote-access.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_remote_access.py), and its test | Real, in this repository |
| [The VDI root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/vdi/main.tf) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/vdi/tests/vdi.tftest.hcl) | Real, in this repository |
| [The log table register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/log-tables.yaml) and [the logging root's exported tables](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/logging/kestrel.auto.tfvars) | Real, in this repository |
| [The VDI detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/vdi-sessions.yaml) | Real, in this repository |
| [CMP, Section 10, Boundary and API Protection](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#10-boundary-and-api-protection) | Real, in this repository |
| The WVD records in Splunk and any findings they raise | Notional, would exist in a live system |

## How It Was Verified

- The remote access check passes, and its test rejects a category the root does not send, a threshold the detection does not use, and a host name pattern the hosts do not match.
- The VDI root's tests confirm every pool and the workspace report to the security workspace. The log routing check confirms every WVD table reaches Splunk.
