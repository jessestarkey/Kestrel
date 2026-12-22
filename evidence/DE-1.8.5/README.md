# DE-1.8.5: SIEM Platform Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

Every identity source now reaches Splunk, and the register lists the identifiers each keeps. The cloud sources keep the user principal name, object ID, and address. The directory keeps the target account, its domain, and the workstation, and the vault keeps the user and the target it reached.

The identity lookups from Security Telemetry Centralization join those identifiers to one account, so identity findings correlate with endpoint and network findings on the same person.

## Artifacts

| Artifact | Kind |
|---|---|
| [The identity threat detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/identity-events.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_identity_detection.py), with its test | Real, in this repository |
| [The source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) and [the log routing map](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/log-tables.yaml) | Real, in this repository |
| [AMP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access) | Real, in this repository |

## How It Was Verified

- The check confirms every integrated source exists and keeps at least one identifier.
- The log routing check confirms every exported table reaches Splunk.
