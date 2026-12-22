# GV-1.6.3: Roadmap Progress Tracking and Reassessment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE), Jordan Ellery |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

Progress goes to the steering committee each quarter, and the assessment is re-run each year against the department's current target. An entry closes when its outcomes are Done on the board. The check fails until the closure is recorded and the capability re-rated, so delivered capability cannot sit unrecorded.

## Artifacts

| Artifact | Kind |
|---|---|
| [The zero trust register](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/zero-trust.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/check_zero_trust.py) and its test | Real, in this repository |
| [The Governance Program Charter, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter#6-zero-trust-maturity-and-roadmap), whose tables the check writes | Real, in this repository |

## How It Was Verified

- The check fails when every outcome an entry names is Done on the board and the entry is not recorded as closed.
- It fails if the tracking names no committee, or does not report quarterly and reassess each year.
