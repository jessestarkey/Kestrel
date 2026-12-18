# RC-1.1.2: Coverage Gap Analysis across Supported, Unsupported, and OT/Legacy Backup Workstreams

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with ISSM Marcus Oyelaran for the accepted gap |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-9 (partial) |

## What Was Done

Each system in the coverage baseline now names the workstream that protects it. The four workstreams are Azure Backup, Veeam with the native exports, the fleet captures, and a rebuild from code. A check confirms that each system's mechanism fits its workstream, so a system cannot be counted by a workstream that does not protect it.

The Platform Team then looked for assets that sit between the workstreams, since no workstream's status view shows an asset nobody enrolled. The analysis found three. The Veeam server's own configuration database and the StorageGRID grid's recovery package are both needed to rebuild the backups, and neither was in any job. Both will be protected by 2029-03-31. The Entra ID tenant's directory objects are rebuilt from code, and the ISSM accepted that disposition.

Each gap is recorded as a strategy gap with its recovery objective, the workstreams it falls between, an owner, a disposition, and a due date. Contingency Plan Section 1 lists the three gaps, and the posture dashboard shows them beside the coverage gaps.

Items to confirm on a live system:
- That the Veeam configuration backup is enabled and encrypted, read from the backup server's settings, owned by the Platform Team, by 2029-03-31.
- That the StorageGRID recovery package is downloaded after each grid change and stored in the key escrow, owned by the Platform Team, by 2029-03-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/coverage.yaml), with its workstreams and strategy gaps | Real, in this repository |
| [The strategy check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_strategy.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_check_strategy.py) | Real, in this repository |
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 1 | Real, in this repository |
| The ISSM's acceptance of the directory gap | Notional, would exist in a live system |

## How It Was Verified

- The strategy check fails if a system names no workstream, or a mechanism its workstream does not use.
- It fails if a strategy gap lacks an owner, a disposition, a recovery objective, or a due date, or if the Contingency Plan omits a gap.
- Its test rejects 18 broken copies, each for its own reason.
