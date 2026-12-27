# DI-7.1.3: VPMP Periodic Review and Revision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-29, on the demo clock |
| Story | [DI-7.1](https://github.com/jessestarkey/Kestrel/issues/317) |
| Issue | [#320](https://github.com/jessestarkey/Kestrel/issues/320) |
| Performed by | Security Team lead |
| Approved by | Configuration Control Board |
| Controls supported | None of its own, since it keeps the plan behind RA-1 and SI-1 current |

## What Was Done

The VPMP is reviewed every year as a floor, and whenever one of its revision triggers fires, such as a change to CCSD tailoring action 3. The first annual review is scheduled on the board, due 2028-11-29. Its scope names the year's exceptions as a standing input, since a severity routinely met by exception signals an unrealistic deadline.

Between reviews, the plan check runs on every change, so a change to the SIP, the risk charter, or the container gate that leaves the plan behind fails the workflow.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Vulnerability and Patch Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan), version 1.0 | Real, in this repository |
| [The plan check](https://github.com/jessestarkey/Kestrel/blob/main/tools/vpmp/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/vpmp/test_check.py) | Real, in this repository |
| The first annual review's issue on the board | Real, on the GitHub board |

## How It Was Verified

- The plan check confirms the severity bands run from 0.1 to 10.0 with no gap, and the deadlines lengthen as severity falls. It also confirms each phase marker matches the SIP, Section 5 defers to the risk charter's table, and the container gate enforces Section 5's limits. Its test proves it rejects eight kinds of drift. Both run in the Validate infrastructure workflow on every change.
- The board lists the first annual review as its own issue, due 2028-11-29.
