# RK-1.7.3: RAR Delivery to AO/Stakeholders

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [RK-1.7](https://github.com/jessestarkey/Kestrel/issues/1530) |
| Issue | [#1533](https://github.com/jessestarkey/Kestrel/issues/1533) |
| Performed by | SCA, with Marcus Oyelaran, ISSM, for the record of delivery |
| Approved by | Configuration Control Board, [CCB-2027-201](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-3 (partial) |

## What Was Done

The SCA delivered RAR-2029-01 on 2030-03-06 to the same distribution list as the SAR, the risk owners included. It entered the package through Authorization Package Compilation on 2030-04-10, beside the program's review response.

The report names the events on which the SCA reissues it: a reauthorization trigger, a material change in the threat brief, or R-1 to R-3 being met. The deliveries register records them, and the intake check fails a RAR that names none. The penetration test report of R-1, planned for 2030-05-29, is the first such event the program expects.

## Artifacts

| Artifact | Kind |
|---|---|
| [RAR-2029-01 as delivered](../RK-1.7.1/delivery-rar.md) | Real, in this repository |
| [The deliveries register](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/deliveries.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/intake.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_intake.py) | Real, in this repository |
| The eMASS delivery record and each recipient's receipt | Notional |

## How It Was Verified

`python tools/authorization/intake.py --check` passes, with every recipient on the list and the reissue events recorded. Its test rejects a RAR that names no reissue event.
