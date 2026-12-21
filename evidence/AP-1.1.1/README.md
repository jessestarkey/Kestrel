# AP-1.1.1: Current-State Security Capability Assessment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-3 (partial) |

## What Was Done

The PMO ISSE has assessed KESTREL's application security practice against all 54 other Application outcomes in the SADD. The assessment counts what operates, not what is bought or written down. An outcome is operating only when every activity due by Phase 2 is Done on the board.

Ten outcomes that the mission teams or the owning teams practise on their own are assessed for each team, and the rest are assessed once as shared services. Of the shared services, one is absent: no penetration test has run. Four team assessments are partial, among them the ML Team's DAST coverage and Mission Team 2's release practice. Two outcomes are scheduled, since none of their work is due before a later phase.

## Artifacts

| Artifact | Kind |
|---|---|
| [The capability gap register](https://github.com/jessestarkey/Kestrel/blob/main/tools/sip/capability-gaps.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/sip/check_gaps.py) and its test | Real, in this repository |
| [The Security Implementation Plan's AP-1.1 record](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/05-application.md) | Real, in this repository |
| [The ASP's Purpose and Scope](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#purpose-and-scope) | Real, in this repository |
| The PMO ISSE's assessment notes for each team | Notional, would exist in a live system |

## How It Was Verified

- The gap check confirms every Application outcome is assessed, at the right grain, and that nothing assessed operating has due work missing from the board. Nothing assessed scheduled has work due yet.
- Its test rejects an unassessed outcome, a team outcome assessed once, a shared one assessed per team, a missing team, an unbuilt outcome assessed operating, and a due one assessed scheduled.
