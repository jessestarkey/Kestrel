# AP-1.1.3: Capability Roadmap and Prioritization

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

The gaps are now a ranked, dated roadmap, carried in the Security Implementation Plan's AP-1.1 record by its build. The one High impact gap ranks first: Mission Team 2's fielded dependency alerts have no owner in the team. The Moderate gaps follow in target date order, ending with Mission Team 2's progressive delivery stage in 2029-05.

Dependency order constrains the ranking as much as impact does. A gap whose outcome depends on another gap's outcome in the plan must rank after it and fall due no earlier, and the check enforces it. No two of today's gaps depend on each other, so impact alone sets the order. The roadmap feeds the plan's sequencing rather than competing with it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The capability gap register](https://github.com/jessestarkey/Kestrel/blob/main/tools/sip/capability-gaps.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/sip/check_gaps.py) and its test | Real, in this repository |
| [The Security Implementation Plan's AP-1.1 record](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/05-application.md) | Real, in this repository |
| [The ASP's Purpose and Scope](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#purpose-and-scope) | Real, in this repository |

## How It Was Verified

- The SIP build writes the ranked table into the AP-1.1 record, and the gap check confirms the record carries every gap.
- The gap check confirms ranks run without a break, a higher impact ranks first, and a dependent gap waits for its dependency. Its test rejects a broken run of ranks, a lower impact ranked first, and a SIP record missing a gap.
