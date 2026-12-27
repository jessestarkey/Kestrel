# RK-1.6.3: SAR Delivery to AO/Stakeholders

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [RK-1.6](https://github.com/jessestarkey/Kestrel/issues/1526) |
| Issue | [#1529](https://github.com/jessestarkey/Kestrel/issues/1529) |
| Performed by | SCA, with Marcus Oyelaran, ISSM, for the record of delivery |
| Approved by | Configuration Control Board, [CCB-2027-201](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-2 (partial) |

## What Was Done

The SCA delivered SAR-2029-01 on 2030-02-13 to the government AO, the program manager, the ISSM, the PMO ISSE, and the risk owners in the risk register. The distribution list was settled before the report arrived and now sits in the deliveries register. The intake check fails a delivery to anyone the list does not name.

The report keeps KESTREL's CUI marking and goes through the PSO's handling path. Its weaknesses went to the POA&M on 2030-02-20, POAM-2030-001 to POAM-2030-017, with the five AI Cyber T&E findings it names. The report itself entered the package through Authorization Package Compilation on 2030-04-10.

The approved SADD and the SIP name only the AO, the PM, the ISSM, and the PMO ISSE as recipients. This activity's guidance adds the risk owners, and the SAR went to them, so the register follows the guidance. That departs from the approved design, which the program does not amend between reviews. The ISSM raised the change for the SADD's annual review due 2030-10-14 under GV-5.1.3.

## Artifacts

| Artifact | Kind |
|---|---|
| [SAR-2029-01 as delivered](../RK-1.6.1/delivery-sar.md) | Real, in this repository |
| [The deliveries register](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/deliveries.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/intake.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_intake.py) | Real, in this repository |
| The eMASS delivery record and each recipient's receipt | Notional |

## How It Was Verified

`python tools/authorization/intake.py --check` passes, with every recipient on the distribution list and the delivery recorded between receipt and the clock. Its test rejects a recipient the list does not name.
