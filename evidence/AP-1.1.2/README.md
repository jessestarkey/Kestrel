# AP-1.1.2: Gap Analysis Against Control/Requirement Baseline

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

Every shortfall the assessment found is now one discrete, owned entry in the gap register. The five gaps each name one missing capability, such as the ML Team's model serving endpoints having no DAST scan profile, rather than a general judgment. Each carries its owning team, its target date, and its outcome's Security Impact from the SADD.

The check holds the register to the assessment in both directions. Every partial or absent assessment has one gap, and every gap answers one. A gap phrased as a sweeping judgment, such as calling a practice immature, fails the check.

## Artifacts

| Artifact | Kind |
|---|---|
| [The capability gap register](https://github.com/jessestarkey/Kestrel/blob/main/tools/sip/capability-gaps.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/sip/check_gaps.py) and its test | Real, in this repository |
| [The Security Implementation Plan's AP-1.1 record](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/05-application.md) | Real, in this repository |
| [The ASP's Purpose and Scope](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#purpose-and-scope) | Real, in this repository |

## How It Was Verified

- The gap check confirms each gap answers one shortfall, names a known owner, carries the SADD's impact, and is due after Phase 2 ends.
- Its test rejects a shortfall with no gap, a gap with no shortfall, a sweeping gap, a wrong impact, and a target inside the current phase.
