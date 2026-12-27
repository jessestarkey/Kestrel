# RK-1.6.1: SAR Development and Authoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [RK-1.6](https://github.com/jessestarkey/Kestrel/issues/1526) |
| Issue | [#1527](https://github.com/jessestarkey/Kestrel/issues/1527) |
| Performed by | SCA, with the Security Team (ISSM) for intake |
| Approved by | Configuration Control Board, [CCB-2027-201](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-2 (partial) |

## What Was Done

The SCA wrote Security Assessment Report SAR-2029-01 under SAP-2029-01 and its revision R1, and delivered it on 2030-02-13. It holds a determination for each of the 417 controls the plan scoped, 368 implemented and 49 inherited. 396 are satisfied and 21 are other than satisfied. Each determination names its method, the evidence examined, and the date of the latest record.

Each of the 21 rests on one of eleven findings, SAR-2030-001 to SAR-2030-011, or on a POA&M item already open. Each finding names its controls, its severity, the weakness with its component, the evidence, the corrective action, an owner, and a date. The SCA's AI testing results of 2030-01-28 cover the AI testing window of 2030-01-07 to 2030-01-25 and feed SAR-2030-002, SAR-2030-003, and SAR-2030-011.

Both are filed unchanged beside this record. The ISSM recorded each in the deliveries register with the digest of each file, so the intake check fails if either is ever edited. The check also confirms the SAR's coverage against the scope the reviewers recorded in `tools/compliance/sap-scope.yaml`, and that each determined control is in the SCTM.

## Artifacts

| Artifact | Kind |
|---|---|
| [SAR-2029-01](delivery-sar.md), with [its data](delivery-sar.yaml) | Real, in this repository, as delivered |
| [The AI testing results](delivery-ai-testing-results.md), with [their data](delivery-ai-testing-results.yaml) | Real, in this repository, as delivered |
| [The deliveries register](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/deliveries.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/intake.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_intake.py) | Real, in this repository |
| The SAR and its evidence workpapers in eMASS | Notional |

## How It Was Verified

`python tools/authorization/intake.py --check` passes. It finds both files unchanged, one determination for each of the 417 scoped controls, and every determination other than satisfied tied to a finding or an open item. `python tools/authorization/test_intake.py` rejects broken copies, among them an edited delivery, a dropped determination, and an unsupported one.
