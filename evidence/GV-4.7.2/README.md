# GV-4.7.2: Human Decision Authority and Output Traceability

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-06, on the demo clock |
| Story | [GV-4.7](https://github.com/jessestarkey/Kestrel/issues/1662) |
| Issue | [#1664](https://github.com/jessestarkey/Kestrel/issues/1664) |
| Performed by | Marcus Oyelaran, ISSM |
| Approved by | Configuration Control Board, [CCB-2027-148](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None |

## What Was Done

The decision rule is commitment RAI-2 of the responsible AI policy. AI assistance informs a security decision but never makes or approves one, and every claim it makes links to its source record.

The citation marker enforces the rule on each summary. It opens the summary with a banner naming the analyst as the decision maker. Each claim must cite an event in the finding, and a claim with no such event is marked unverified.

## Artifacts

| Artifact | Kind |
|---|---|
| [The citation marker](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/citations.py) | Real, in this repository |
| [The responsible AI policy, RAI-2](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/principles.yaml) | Real, in this repository |
| Marked summaries in the triage queue | Notional |

## How It Was Verified

- [The assistant check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_assistants.py) fails when the decision owner, the citation rule, or RAI-2 is missing. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_assistants.py) also proves the marker flags a claim with no citation or one citing an event outside the finding.
