# NE-2.10.5: Transfer Audit Logging and Review

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.10](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-4(26) (partial) |

## What Was Done

Both sides of every transfer now have a log source in Splunk. The transfer gateway writes a record of each file's checks and disposition, and the provider sends the guard's record of its filters, reviewer, and release under the interconnection agreement. Both carry the transfer and request IDs, so one search joins them. The records also reach the archive's compliance-mode copy, which makes them tamper-evident.

Five detections raise problems between reviews. They cover a release without an approved request, an automatic release outside its rule, blocked or quarantined content, a possible spill, and the provider's records going silent. A sixth search assembles each week's transfers for the Security Team's weekly review. An ISSO signs each week's record, and any transfer that should not have crossed becomes an incident.

The source waits on the transfer gateway, built in Phase 3, and on the provider's feed.

Items to confirm on a live system:
- The provider's guard record format and its delivery to the heavy forwarders, owned by the Security Team, by 2029-06-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The log sources](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml), with the cross domain transfers source | Real, in this repository |
| [The cross domain detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/cds-transfers.yaml) | Real, in this repository |
| [The cross domain register](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/cds.yaml) | Real, in this repository |
| [The cross domain check](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/check_cds.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/test_check_cds.py) | Real, in this repository |
| Each week's signed review record | Notional, would exist in a live system |

## How It Was Verified

- The cross domain check fails if the audit source or its sourcetypes are missing from the log sources, or if a named detection does not exist.
- It fails if the review is not weekly.
- The Splunk render and its check pass with the new source, its parsing, and the detections.
