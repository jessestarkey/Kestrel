# DE-2.1.5: Identity Log Retention Extension

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-27, on the demo clock |
| Story | [DE-2.1](https://github.com/jessestarkey/Kestrel/issues/1126) |
| Issue | [#1131](https://github.com/jessestarkey/Kestrel/issues/1131) |
| Performed by | Security Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-12 (partial) |

## What Was Done

Entra ID keeps its own sign-in and audit logs for 30 days, and the security workspace keeps them 90. Neither is the record. Splunk holds every identity record under the CMP's retention tiers, so sign-ins and identity changes stay searchable for 12 months and are kept for 30. That covers an investigation reaching back a full year, and the archive covers OMB M-21-31's 30 months.

The period and its basis are documented in CMP Section 13. The Security Team confirms the period each year with the archive restore test.

## Artifacts

| Artifact | Kind |
|---|---|
| [CMP, Section 13](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention), version 0.16 | Real, in this repository |
| [The Splunk index settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) | Real, in this repository |
| [Decision CCB-2027-068](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The Splunk check confirms every identity source lands in a defined index under the platform's retention tiers.
- The annual restore test record is filed with the Security Team's records when it runs.
