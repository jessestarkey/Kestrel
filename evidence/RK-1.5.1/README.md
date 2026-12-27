# RK-1.5.1: Security Assessment Plan Development and Authoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [RK-1.5](https://github.com/jessestarkey/Kestrel/issues/1522) |
| Issue | [#1523](https://github.com/jessestarkey/Kestrel/issues/1523) |
| Performed by | SCA, with the Security Team (ISSM) for access and evidence |
| Approved by | Configuration Control Board, [CCB-2027-173](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-2 (partial) |

## What Was Done

The SCA delivered its Security Assessment Plan, SAP-2029-01, on 2028-12-15, and KESTREL now holds a checked record of it. The record lives in the assessment calendar beside the cycles the plan governs. It names the plan's scope, its five environments, its procedures, its team, and its phases.

The scope is the SCTM's, never a second copy. It holds 368 controls KESTREL implements in whole or in part and 49 inherited controls, which the SCA assesses through each provider's package. The fleet is reached only through a spare aircraft's equipment, a spare ground control station, and the simulator. The AI models are assessed through their evidence annexes and testing in ML Dev/Test.

Every catalog control uses its NIST SP 800-53A procedure with examine, interview, and test methods. Local procedures cover only SR-11(3) and SA-9(5), the two controls the CCSD's tailoring adds. The team has a lead assessor and three environment assessors, all reporting through the SCA to the government AO. Examination and interviews run from 2029-01-02, and testing runs from 2029-04-30 to 2029-05-31.

A new Security Assessment Plan wiki page sets out the authoring, review, and revision rules, and carries a plan table the check writes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The plan record in the assessment calendar](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/assessments.yaml) | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_assessments.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/test_check_assessments.py) | Real, in this repository |
| [The Security Assessment Plan page](https://github.com/jessestarkey/Kestrel/wiki/Security-Assessment-Plan), Section 1 | Real, in this repository |
| [The SCA's plan](delivery-sca-assessment-plan.md) | Notional delivery |
| [The full text of SAP-2029-01-R1](../RK-1.5.3/delivery-sap-2029-01-r1.md), re-furnished by the SCA on 2030-08-28 with [its cover note](../RK-1.5.3/delivery-sap-2029-01-r1-cover.md). It is a copy of the approved plan and changes no approval date | Notional delivery |
| SAP-2029-01 in eMASS | Notional, would exist in a live system |

## How It Was Verified

The check passes on the committed record and writes the plan table on the wiki page. Its test rejects a plan written by an assessor who is not independent, one missing the fleet, and one reaching the fleet on a live aircraft. It also rejects a plan that never tests, a local procedure for a control KESTREL does not implement, a team with no lead assessor, and phases that leave a gap in the ATO window.
