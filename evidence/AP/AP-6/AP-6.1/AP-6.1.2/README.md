# AP-6.1.2: ASP Review and Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-06, on the demo clock |
| Story | [AP-6.1](https://github.com/jessestarkey/Kestrel/issues/685) |
| Issue | [#687](https://github.com/jessestarkey/Kestrel/issues/687) |
| Performed by | PMO ISSE |
| Approved by | Configuration Control Board, chaired by the chief engineer |
| Controls supported | None, since the outcome's SA-15 claim rests on ASP Periodic Review and Revision |

## What Was Done

The Security Team reviewed the draft against the pipeline, the package sources, and the KMP as they stand. Its cryptography requirement and transport baseline still allowed any TLS 1.2 suite, which KMP Section 1 no longer permits. It also did not forbid fixing an algorithm in code. The PMO ISSE aligned both with the KMP before approval.

The Configuration Control Board approved the plan as version 1.0 on 2027-11-06, and it took effect on approval. Its approval section fixes who reads and who edits it, since it gathers the coding standard, the reserved package names, and the release thresholds in one place. Its first annual review is board issue #1640, due 2028-11-06 in Phase 2.

## Artifacts

| Artifact | Kind |
|---|---|
| [Decision CCB-2027-035](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| [The ASP's approval section](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#approval), with its distribution and change rules | Real, in this repository |
| The Security Team's review comments and their resolution, in Confluence | Notional, would exist in a live system |

## How It Was Verified

- The approver matches the responsibility matrix, where the Configuration Control Board approves governing plans the AO does not.
- The decision log check confirms CCB-2027-035 is in sequence and cites activities that exist.
