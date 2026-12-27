# RC-1.1.1: Backup Scope/Coverage Requirements Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-04, on the demo clock |
| Story | [RC-1.1](https://github.com/jessestarkey/Kestrel/issues/1286) |
| Issue | [#1287](https://github.com/jessestarkey/Kestrel/issues/1287) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CP-9 (partial) |

## What Was Done

The coverage baseline names 24 systems, each with its tier, mechanism, frequency, retention, and status. Each system's tier comes from its segment's tier where the segment is in the landing zone, and is set with a stated reason where it is in the data center or the alternate site. Each frequency is set from the tier's recovery point. Five entries the check first flagged as daily were Tier 1 entries that needed continuous or 15-minute protection, and were corrected before approval. Configuration-only resources are rebuilt from code, so the source repository is their backup, and logs are left to DE-3's retention.

Five systems are already protected by settings in the code, which the check confirms. These are the Key Vaults' purge protection and 90-day soft delete, 35 days of point-in-time restore on both PostgreSQL servers, and versioning on the geo-redundant evidence store. Eighteen are planned for RC-1.2 to RC-1.5.

One gap is open. The documentation platform's shared home is an NFS share on Premium Files, and Microsoft's Azure Files backup support matrix says NFS share backup is in private preview, with vaulted backup not yet available. The Platform Team owns the gap, with a disposition of protect, and picks a mechanism by 2028-03-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/coverage.yaml) | Real, in this repository |
| [Its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_check.py) | Real, in this repository |
| [The Contingency Plan, draft 0.4](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 1 | Real, in this repository |
| [Decision CCB-2027-074](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The coverage baseline's Confluence page, linked from each system's runbook | Notional, would exist in a live system |

## How It Was Verified

- The check fails if a resource type the OpenTofu creates, or a data center or alternate site segment, is not accounted for.
- It fails if a system sits below its segment's tier, states no reason for its tier, or is backed up less often than its tier's recovery point.
- It fails if HSM key material goes into Veeam, if a gap lacks an owner, disposition, or date, or passes its date, or if an in-place claim is not in the code. Its test rejects 17 broken cases, each for its own reason.
