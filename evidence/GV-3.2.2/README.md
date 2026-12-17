# GV-3.2.2: Contract Security Requirement Flow-Down Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (supply chain lead), with the contracting officer |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-3(3) (full), SA-4 (partial) |

## What Was Done

The supply chain lead verified all 27 executed contracts against the library, the prime contract among them. Each carries every set its kinds require. Twenty-two were verified at award under the interim procedure, while five needed a modification for clauses written after award.

The performer and the subcontractors accepted those five modifications, as the delivery recorded beside this file shows, and each contract was verified again after acceptance. Four subcontracts hold KESTREL's CUI, and the flow-down into each was verified on or after its prime contract's verification. The CSSP amendment waits on its own signature, and six contracts not yet awarded are verified before award.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Contract Security Register](https://github.com/jessestarkey/Kestrel/wiki/Contract-Security-Register), generated from [`clauses.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/clauses.yaml) and [`contracts.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/contracts.yaml) | Real, in this repository |
| [The contract check](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/check.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/test_check.py), and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/wiki.py) | Real, in this repository |
| [The Supply Chain Risk Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan), Section 3 | Real, in this repository |
| [The security modification delivery record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV-3.2.2/delivery-security-modifications.md) | Notional |
| The signed modifications and flow-down certifications, held by the contracting officer | Notional |

## How It Was Verified

- The check fails when a contract lacks a set its kinds require, or the base set outside a DoD service agreement.
- It fails when a clause the contracting table marks as new has no accepted modification, or a contract was verified before its award or its modification.
- It fails when a subcontract holding CUI was verified before its prime or is not a recorded CUI holder. Its test rejects 26 broken records.
