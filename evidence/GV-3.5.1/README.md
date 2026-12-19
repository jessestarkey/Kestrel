# GV-3.5.1: SCRM Development and Authoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-3.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (supply chain lead) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-2 (full), SR-2(1) (full), PM-30 (partial) |

## What Was Done

The supply chain lead brought the SCRM plan from its 0.5 draft to a version ready for approval. Six changes were made. First, Purpose and Scope now claims PM-30 (partial), and the phasing note says the plan replaces the interim procedure Phase 1 ran on. Second, Section 1 adds the plan's own review to what the team leads, and a marking and storage paragraph: the plan is CUI, held in a restricted Confluence space, since its supplier names and concentrations together would aid an adversary. Third, Section 5 now traces the periodic counterfeit rescan it already described. Fourth, a new Section 7 states the supply chain risk strategy, with the appetite, the mitigations KESTREL accepts, and the owning roles. Fifth, Approval and Periodic Review trace their activities. Sixth, the plan's record holds the team by position, the handling, the distribution, and every revision trigger.

The plan now consolidates every supply chain activity through Phase 2, and the team is named by position, drawn from contracting, legal, the ISSE, the ISSM, data center and fleet receiving, and the ML Team.

## Artifacts

| Artifact | Kind |
|---|---|
| [The SCRM plan](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan), Purpose, Sections 1, 5, and 7 | Real, in this repository |
| [The plan's record](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/scrm.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/check_scrm.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/test_check_scrm.py) | Real, in this repository |

## How It Was Verified

- The check fails when the team table and the record disagree, a section traces an activity the SIP lacks, a GV-3 activity of Phase 2 or earlier is traced by nothing, or the marking paragraph is missing. Its test rejects each.
