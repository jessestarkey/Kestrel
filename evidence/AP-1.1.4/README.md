# AP-1.1.4: Resourcing and Budget Planning for Gap Closure

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE), with the program managers |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-2 (partial) |

## What Was Done

Each gap now has its staffing, tooling, and licensing costed, and the total is a discrete application security line item rather than funding absorbed into general engineering. Most gaps need staff time on tools KESTREL already runs. The penetration testing contract is the one large cost, at 185 thousand dollars to award and 150 thousand a year after.

The line totals 278 thousand dollars one-time and 196 thousand a year, in the FY30 budget request, held by the program managers. The check fails when the line stops matching the gaps' costs, so the budget and the roadmap cannot drift apart. The assessment and the line are renewed each year, ahead of the next budget submission.

## Artifacts

| Artifact | Kind |
|---|---|
| [The capability gap register](https://github.com/jessestarkey/Kestrel/blob/main/tools/sip/capability-gaps.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/sip/check_gaps.py) and its test | Real, in this repository |
| [The Security Implementation Plan's AP-1.1 record](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/05-application.md) | Real, in this repository |
| [The ASP's Purpose and Scope](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#purpose-and-scope) | Real, in this repository |
| The FY30 budget request with the application security line | Notional, would exist in a live system |

## How It Was Verified

- The gap check confirms every gap gives its staffing, tooling, licensing, and costs, and that the discrete line names its submission and owner and totals the gaps' costs.
- Its test rejects a gap with no tooling named, a budget that does not total the gaps, and a line folded into engineering.
