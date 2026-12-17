# RC-3.2.1: Recovery Testing Strategy

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-4 (partial) |

## What Was Done

The restore testing strategy names a year of quarterly samples, from 2028-Q4. Each quarter samples every recovery objective, and the rotation reaches every system at the 4-hour objective and every service export within the year. Each year also holds three full restores: the directory, one mission team's production spoke, and the registry with every signature verified. Fleet captures join from 2029-01-01, restored by Fleet Operations.

The strategy states the pass criterion in advance, in elapsed time, data lost, and the Section 3 return-to-service checks. Every restore goes into an isolated network, at the alternate site or in a scratch subscription, and first restores or reaches the directory, the backup key manager, and the hubs' rule base. The Contingency Plan's Section 5 links the strategy, and the Platform Team reviews it each year.

## Artifacts

| Artifact | Kind |
|---|---|
| [`restore-testing.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/restore-testing.yaml) | Real, in this repository |
| [The restore test check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_restore_tests.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_check_restore_tests.py) | Real, in this repository |
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 5, Restore testing | Real, in this repository |
| The named restore procedures | Notional |

## How It Was Verified

- The check confirms four quarters, each sampling every objective, and all 16 systems at the 4-hour objective and every export restored in a year.
- Its test rejects nine broken strategies, including a quarter missing an objective, a 4-hour system never restored, an export never restored, and a fleet capture before Phase 3.
