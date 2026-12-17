# DE-3.2.1: Tiered Storage Routing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-03, on the demo clock |
| Story | [DE-3.2](https://github.com/jessestarkey/Kestrel/issues/1184) |
| Issue | [#1185](https://github.com/jessestarkey/Kestrel/issues/1185) |
| Performed by | Security Team (Logging Administrators) |
| Approved by | Configuration Control Board, [CCB-2027-109](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-4 (full) |

## What Was Done

Each index now moves through its tiers on its own, and is sized so the move never costs a record. CMP Section 13 already set the tier lines: 90 days hot, cold to 12 months, and the archive to 30. Splunk moves a bucket from hot to cold storage when the index's hot path is full, not when it reaches an age, and it deletes the oldest data once an index passes its total limit. The default limits would therefore have deleted the busiest indexes within weeks.

The renderer now computes each index's limits on one indexer from its planned volume in the source register. A day of volume takes compressed raw data and index files on each searchable copy, and raw data alone on the copy that is not searchable, spread across the three indexers. The hot path holds 90 days, the cold path the rest of the year, and the total limit is the sum, with a quarter's headroom for growth. Hot and cold storage are separate volumes, and the check confirms each indexer's volumes hold every index's limits plus the free space floor.

Thus each indexer needs about 20 TB of fast storage and 62 TB of slower storage for today's plan, which the planning figures of 24 TB and 72 TB hold. The quarterly sizing review measures real volume and corrects the plan.

Items to confirm on a live system:
- The ratios of compressed raw data and index files on KESTREL's own records, which the first quarter's sizing review measures.
- Each indexer's usable volume sizes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Splunk platform settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml), `retention`, and the rendered `kestrel_indexes` app | Real, in this repository |
| [The renderer](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py) and [the Splunk check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check.py), with its test | Real, in this repository |
| [CMP, Section 13](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |

## How It Was Verified

- The Splunk check recomputes each index's need from the source register. It fails any rendered limit that cannot hold a year, any total limit that would freeze data early, and any volume too small for its limits.
- Its test rejects a hot tier longer than the year, headroom below the plan, cold volumes too small, and an index grown past its rendered limits.
- Splunk's indexes.conf reference for 9.4 was read for the setting names and the size-based roll and freeze behavior, and for the rule that a thawed path cannot use a volume.
