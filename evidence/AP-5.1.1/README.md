# AP-5.1.1: Architecture Risk Register Maintenance

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE Jordan Ellery) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-7 (partial) |

## What Was Done

The PMO ISSE opened the architecture risk register with the three design risks the Confluence threat model left accepted. Each entry points at its threat model finding and its acceptance rather than restating them, and names the affected component, the owner, the rationale, and the review date. Compensating measures are read from the acceptance.

Review dates never fall after the acceptance's expiry. ARK-2028-003's acceptance expires 2028-09-30 after its one extension, so it is reviewed then. A check fails when an accepted finding in any model, or any acceptance of one, has no entry. Each open entry feeds the program risk register through a feed the trend report writes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The architecture risk register](https://github.com/jessestarkey/Kestrel/blob/main/tools/architecture-risks/register.yaml) | Real, in this repository |
| [The register check](https://github.com/jessestarkey/Kestrel/blob/main/tools/architecture-risks/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/architecture-risks/test_check.py) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 2, architecture risks | Real, in this repository |

## How It Was Verified

- The register check confirms each entry's finding is in its model's risk tracking, its component is the finding's asset, and its acceptance is the one for that finding, with the same owner.
- Its test rejects 12 broken copies, among them a review after the acceptance's expiry, an accepted finding left out, and a closed entry with no reason.
