# AP-6.1.3: ASP Periodic Review and Revision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [AP-6.1](https://github.com/jessestarkey/Kestrel/issues/685) |
| Issue | [#688](https://github.com/jessestarkey/Kestrel/issues/688) |
| Performed by | PMO ISSE |
| Approved by | Configuration Control Board, [CCB-2027-121](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-15 (partial) |

## What Was Done

The PMO ISSE held the ASP's first annual review early, against the pipeline, the coding standard, the release thresholds, and the threat models as they stand. The review and its findings are recorded in [the 2028 cycle record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/AP/AP-6/AP-6.1/AP-6.1.3/2028.md).

The review corrected stale statements in Sections 2, 3, and 5 and the appendix, and added the board decisions for versions 1.1 to 1.13 to the approval section. The version and history rows are left for the board's decision.

The ASP's review cadence now points to the cycle record. A change to a threshold, the coding standard, or the component catalog still brings the next review forward.

## Artifacts

| Artifact | Kind |
|---|---|
| [The 2028 cycle record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/AP/AP-6/AP-6.1/AP-6.1.3/2028.md) | Real, in this repository |
| [The ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), as revised by the review | Real, in this repository |
| The board decision on the revision, [CCB-2027-121](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) | Notional, would exist in a live system |

## How It Was Verified

- Every check that reads the ASP passes after the revision, including the release risk, ASD STIG, VEX, branch protection, runtime baseline, hardening, and champion checks.
