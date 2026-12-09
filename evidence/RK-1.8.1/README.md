# RK-1.8.1: POA&M Item Creation and Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-02, on the demo clock |
| Story | [RK-1.8](https://github.com/jessestarkey/Kestrel/issues/1534) |
| Issue | [#1535](https://github.com/jessestarkey/Kestrel/issues/1535) |
| Performed by | KESTREL ISSM |
| Approved by | Configuration Control Board |
| Controls supported | CA-5 (partial) and PM-4 (partial) |

## What Was Done

The procedure sets when the ISSM opens an item, from the SAR, tests, inspections, audits, continuous monitoring, STIG findings, CSSP directives, and unowned requirement gaps. A finding that will miss its VPMP deadline becomes an item on or before the deadline. Each item carries the fields CA-5 names, including the resources the fix needs.

The VPMP said a missed deadline becomes an item, after the fact, while the AO-approved Continuous Monitoring Plan opens it before the deadline passes. VPMP version 1.1 follows the plan. No items are open, since no finding has yet reached the POA&M. The four open checks in the DI-3.1.2 STIG record come from the test container rather than KESTREL.

## Artifacts

| Artifact | Kind |
|---|---|
| [The POA&M procedure](https://github.com/jessestarkey/Kestrel/wiki/Plan-of-Action-and-Milestones), version 1.0 | Real, in this repository |
| [The register](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/poam.yaml), standing in for the eMASS export, and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/wiki.py) | Real, in this repository |
| [The POA&M check](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/test_check.py) | Real, in this repository |
| [Decision CCB-2027-052](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The POA&M in eMASS | Notional |

## How It Was Verified

- The POA&M check passes on the register. Its test builds a sound sample, an open item and a closed one, which passes, and fourteen broken versions, which each fail for their own reason. Both run in the Validate infrastructure workflow on every change.
- The check rejects an item missing any CA-5 field, a control outside the SCTM, an owner that is not a performer team, and a VPMP finding opened after its deadline.
