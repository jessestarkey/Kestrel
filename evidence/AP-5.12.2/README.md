# AP-5.12.2: Dependency Patch Timeframe Policy

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [AP-5.12](https://github.com/jessestarkey/Kestrel/issues/681) |
| Issue | [#683](https://github.com/jessestarkey/Kestrel/issues/683) |
| Performed by | Platform Team, with the owning teams |
| Approved by | Configuration Control Board, [CCB-2027-129](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-2 (partial) |

## What Was Done

The VPMP's Section 1 now gives each remediation tier a deadline for a vulnerable dependency in a fielded release. The deadlines run from 3 days for the most urgent tier to 180 days, the same days the tiering job applies. A deadline is met only when the rebuilt release is running everywhere the vulnerable one was fielded, not when the fix merges. A team that cannot meet one asks for an exception before it passes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The VPMP](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan), Section 1, Fielded application dependencies | Real, in this repository |
| [The VPMP check](https://github.com/jessestarkey/Kestrel/blob/main/tools/vpmp/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/vpmp/test_check.py) | Real, in this repository |
| [The tier table](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/tiers.yaml) | Real, in this repository |

## How It Was Verified

- The VPMP check confirms the fielded deadlines match the tier table.
- Its test rejects a fielded deadline the job does not set and a deadline met at merge, among ten broken plans.
