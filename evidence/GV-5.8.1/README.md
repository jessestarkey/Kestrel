# GV-5.8.1: Authorization Package Artifact Inventory and Collection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [GV-5.8](https://github.com/jessestarkey/Kestrel/issues/1477) |
| Issue | [#1478](https://github.com/jessestarkey/Kestrel/issues/1478) |
| Performed by | Marcus Oyelaran, ISSM |
| Approved by | Configuration Control Board, [CCB-2027-201](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The package plan is the artifact list. It names the 18 artifacts the package holds, the requirement each answers, the outcome that produces it, and its source files. The AO's staff stated 14 requirements, and the decision on IATT-2028-EXT added two, the condition 2 and 3 records and the open board conditions list. The check fails a requirement no artifact answers, and an artifact whose source does not exist.

The ISSM collected the current approved revision of every artifact on 2030-04-10 and recorded each source file's digest. The SAR and the RAR arrived as deliveries and were filed unchanged. The proposed CCSD revision went to the AO on 2030-03-27 and travels beside CCSD 1.1, since the AO has not approved it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The package plan](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/package.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/package.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_package.py) | Real, in this repository |
| [The proposed CCSD Section 1 revision](ccsd-section-1-revision.md) | Real, in this repository |
| [The Authorization to Operate page](https://github.com/jessestarkey/Kestrel/wiki/Authorization-to-Operate), Section 1 | Real, in this repository |

## How It Was Verified

`python tools/authorization/package.py --check` passes, with every requirement answered and every source present. `python tools/authorization/test_package.py` rejects a requirement left unanswered and a source that does not exist.
