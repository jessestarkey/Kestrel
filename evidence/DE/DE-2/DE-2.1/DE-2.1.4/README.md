# DE-2.1.4: Identity Change Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-27, on the demo clock |
| Story | [DE-2.1](https://github.com/jessestarkey/Kestrel/issues/1126) |
| Issue | [#1130](https://github.com/jessestarkey/Kestrel/issues/1130) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | AC-2(4) (partial), AU-12 (partial) |

## What Was Done

Identity changes are recorded at each identity store with the acting principal. Entra ID's audit log records account changes, group membership, role assignments, and consent grants. The domain controller audit policy records user, computer, and group account management, other account management events, and directory service changes, with failed attempts included. Authorization and audit policy changes are recorded too.

Each record reaches Splunk by the paths in DE-2.1.1. No change class a platform cannot record has been found, and CMP Section 13 lists any that later appears, with its reason.

## Artifacts

| Artifact | Kind |
|---|---|
| [The domain controller audit policy role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/dc_audit_policy/defaults/main.yml) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/dc-audit-policy-settings.yml) | Real, in this repository |
| [The Entra ID diagnostic setting](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/logging/main.tf) | Real, in this repository |
| [CMP, Section 13](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention), version 0.16 | Real, in this repository |
| [Decision CCB-2027-068](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The audit policy test confirms user account management and directory service changes record success and failure, and group, computer, and other account changes are recorded.
- The log routing check confirms the Entra ID audit table is exported to Splunk.
