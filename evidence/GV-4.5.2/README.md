# GV-4.5.2: Control-to-Requirement Traceability Maintenance

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | STORY-PENDING |
| Issue | ISSUE-PENDING |
| Performed by | Jordan Ellery, PMO ISSE |
| Approved by | Configuration Control Board, CCB-PENDING |
| Controls supported | None |

## What Was Done

The traceability record now runs both ways. The AI Regulatory Mapping page shows each requirement with the outcomes that satisfy it, and each outcome with the requirements it answers. Both views are generated from the same rows.

The check also answers either question on demand, so a change to an outcome names the requirements it reaches. The charter's appendix now points here, and the SCTM still governs how each control is implemented.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AI Regulatory Mapping page](https://github.com/jessestarkey/Kestrel/wiki/AI-Regulatory-Mapping) | Real, in this repository |
| [The regulatory mapping check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_regulatory.py) | Real, in this repository |

## How It Was Verified

- The regulatory mapping check fails if the committed page is not what the rows generate. Its test confirms that the reverse index holds exactly the forward trace.
