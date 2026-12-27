# AP-5.1.1: Architecture Risk Entry Maintenance

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AP-5.1](https://github.com/jessestarkey/Kestrel/issues/645) |
| Issue | [#646](https://github.com/jessestarkey/Kestrel/issues/646) |
| Performed by | Program Office (PMO ISSE Jordan Ellery) |
| Approved by | Configuration Control Board, [CCB-2027-140](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-7 (partial) |

## What Was Done

The three design risks the Confluence threat model left accepted are entries in the program risk register, RISK-2028-005 to 007. Each points at its threat model finding and its acceptance rather than restating them. Its architecture block names the affected component and the disposition, and reads the compensating measures from the acceptance.

Review dates never fall after the acceptance's expiry. RISK-2028-007's acceptance expires 2028-09-30 after its one extension, so it is reviewed then. A check fails when an accepted finding in any model, or any acceptance of one, has no entry.

**Amended 2028-09-29.** The PMO ISSE first opened a separate architecture risk register, ARK-2028-001 to 003, which fed the program risk register. Those entries duplicated RISK-2028-005 to 007, which the risk register had already taken in from the acceptances. SABER v2.0 then made the risk register the register of record and renamed this activity, so under CCB-2027-142 the architecture detail moved onto the three risk register entries and the separate register was retired.

## Artifacts

| Artifact | Kind |
|---|---|
| [The risk register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/register.yaml), entries RISK-2028-005 to 007 | Real, in this repository |
| [The design risk check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_architecture.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_architecture.py) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 2, architecture risks | Real, in this repository |

## How It Was Verified

- The design risk check confirms each entry's finding is in its model's risk tracking, its component is the finding's asset, and its acceptance is the one for that finding.
- Its test rejects 10 broken copies, among them a review after the acceptance's expiry, an accepted finding left out, and a design risk entered through another route.
