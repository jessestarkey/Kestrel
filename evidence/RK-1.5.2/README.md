# RK-1.5.2: Security Assessment Plan Review and Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [RK-1.5](https://github.com/jessestarkey/Kestrel/issues/1522) |
| Issue | [#1524](https://github.com/jessestarkey/Kestrel/issues/1524) |
| Performed by | SCA, with the Security Team (ISSM) for access and evidence |
| Approved by | Configuration Control Board, [CCB-2027-173](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-2 (partial) |

## What Was Done

The ISSM and the PMO ISSE reviewed the plan's scope against the SCTM on 2028-12-17, and the government AO approved it on the SCA's recommendation on 2028-12-18. Both came before the ATO window opened on 2029-01-02, so no fieldwork ran under an unapproved plan. The review's scope is recorded control by control in `sap-scope.yaml`, written by the check's `--record-scope` option rather than by hand.

The check holds three conditions. First, the plan was delivered, reviewed, and approved in that order, none after the clock. Second, the review names both the ISSM and the PMO ISSE, and the approval names the AO and the plan's author as recommender. Third, the approval falls before the first phase opens and before every calendar cycle the plan governs.

## Artifacts

| Artifact | Kind |
|---|---|
| [The review and approval in the plan record](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/assessments.yaml) | Real, in this repository |
| [The recorded scope](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/sap-scope.yaml) | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_assessments.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/test_check_assessments.py) | Real, in this repository |
| [The Security Assessment Plan page](https://github.com/jessestarkey/Kestrel/wiki/Security-Assessment-Plan), Section 2 | Real, in this repository |
| The AO's approval of SAP-2029-01 in eMASS | Notional, would exist in a live system |
| [The full text of SAP-2029-01-R1](../RK-1.5.3/delivery-sap-2029-01-r1.md), re-furnished by the SCA on 2030-08-28 with [its cover note](../RK-1.5.3/delivery-sap-2029-01-r1-cover.md). It is a copy of the approved plan and changes no approval date | Notional delivery |

## How It Was Verified

The check passes on the committed record, with the recorded scope matching the SCTM. Its test rejects a review without the PMO ISSE, an approval by the ISSM, a review dated before the delivery, and an approval dated after fieldwork opened. It also rejects a scope recorded for another plan.
