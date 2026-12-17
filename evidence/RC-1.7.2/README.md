# RC-1.7.2: Backup Coverage Gap Identification and Remediation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-1.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-9 (partial) |

## What Was Done

The same weekly job reconciles the asset inventory with the protected set. Each resource bound to a mechanism but not protected opens a ticket to its owning team, and a resource with no owner goes to asset inventory and discovery. Each gap is kept in a register with its owner, its ticket, and one of three dispositions. A policy is bound by a date, an exception is approved under the risk acceptance process, or the resource is retired by a change request. The check recomputes every coverage gap from the repository on each run, so a gap cannot go unrecorded or stay recorded after it closes.

Four gaps are open today. The security monitoring platform's 11 hosts and the 2 data center application hosts have no Veeam job yet, due 2028-11-30. The two retention gaps are due 2028-12-31. The Platform Team reviews every gap each month.

## Artifacts

| Artifact | Kind |
|---|---|
| [`coverage-gaps.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/coverage-gaps.yaml) | Real, in this repository |
| [The coverage monitor](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/monitor.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_monitor.py) | Real, in this repository |
| [The sample asset export](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/fixtures/assets-export.json) | Notional, a test fixture |
| The tickets opened to each owning team | Notional |

## How It Was Verified

- The register check passes, covering both systems whose bound hosts lack a job.
- Its test rejects seven broken registers, including an unrecorded gap, an entry for a covered system, a gap with no owner, and an exception with no acceptance.
- The coverage run on the sample export flags the unprotected resources and escalates the one with no owner.
