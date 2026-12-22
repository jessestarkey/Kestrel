# GV-1.6.1: Zero Trust Maturity Self-Assessment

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

The PMO ISSE rated KESTREL against the 45 capabilities of the seven pillars of the DoW zero trust reference architecture. The rating covers the cloud, the data center, the alternate site, and the ground segment. Each capability names the SADD outcomes that deliver its target level and those that take it to advanced, and every one is a Protect or Operate outcome. A rating counts an outcome only once its story is Done on the board.

At the end of Phase 2, 11 capabilities are at advanced, 24 at target, 4 partial, and 6 not met. The gaps sit mostly in automation and analytics, which wait on correlated detection and behavior analytics in Phases 3 and 4. The ground segment cannot host endpoint management or software defined networking, so its rating for those two rests on the OT baselines and the zone and conduit design instead.

## Artifacts

| Artifact | Kind |
|---|---|
| [The zero trust register](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/zero-trust.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/check_zero_trust.py) and its test | Real, in this repository |
| [The Governance Program Charter, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter#6-zero-trust-maturity-and-roadmap), whose tables the check writes | Real, in this repository |

## How It Was Verified

- The check fails if a rating claims more than the board shows, such as target for a capability whose target outcome is not Done.
- It fails if a capability rests on an outcome outside the SADD or outside Protect and Operate, or if the assessment is older than a year.
- Its test rejects 25 broken copies, among them a rating above the board and a capability resting on a Manage outcome.
