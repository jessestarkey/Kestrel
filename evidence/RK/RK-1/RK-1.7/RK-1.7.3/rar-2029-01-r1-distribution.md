# RK-1.7.3 RAR-2029-01 Revision 1: Receipt, Entry, and Distribution

> **Notional system.** KESTREL is fictional. This record shows how a program receives a reissued risk assessment report, enters each re-scored risk, and sends the report to the distribution list.

| Field | Value |
|---|---|
| Delivery | [RAR-2029-01 Revision 1](../RK-1.7.1/delivery-rar-2029-01-r1.md), filed unchanged with [its data](../RK-1.7.1/delivery-rar-2029-01-r1.yaml) |
| Reissues | [RAR-2029-01](../RK-1.7.1/delivery-rar.md) of 2030-03-06 |
| Due | 2030-07-24, under C11 addendum item 2 |
| Delivered and received | 2030-08-28, with SCA-2030-08, 35 days late |
| Recorded and distributed | 2030-08-30 |
| By | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE, and each risk owner |
| Register | `tools/authorization/deliveries.yaml`, entry RAR-2029-01-R1 |

## Why It Was Reissued

RAR-2029-01 set its own reissue on R-1 to R-3 being met. PT-2030-01 met R-1, the state copy and Arizona rebuild met R-2, and the flight safety and keys confirmations met R-3 in that tier. The SCA did not report its slip past 2030-07-24 to the AO before the date, as it states in SCA-2030-08.

## What the Program Entered

| Risk in the RAR | Score in Revision 1 | Register entry | Entered |
|---|---|---|---|
| AGG-1 | 2 x 5 Moderate, from 3 x 5 High | RISK-2030-011 | Re-scored 2030-08-30 |
| AGG-2 | 2 x 5 Moderate, unchanged | RISK-2030-012 | Unchanged |
| AGG-3 | 1 x 4 Low, from 3 x 4 | RISK-2030-004 | Already 1 x 4 |
| TPF-2030-001 | 3 x 4 Moderate, impact raised for the release path | RISK-2030-013 | Re-scored 2030-08-30 |
| TPF-2030-002 | 2 x 3 Low | RISK-2028-005 | Already 2 x 3 |
| PT-2030-01-F01 and F02 | 3 x 3 Moderate each | RISK-2030-014 and RISK-2030-015 | Unchanged |
| ASR-2030-04-F02 | 3 x 4 Moderate | RISK-2030-016 | Opened 2030-08-30 |

The RAR's note for RISK-2030-001 reads PT-2030-01 as meeting R-1 and scores it 1 x 5 Low for the paths tested. Its owner re-scored it on 2030-08-30 under condition A20. The remaining Low findings stay on the POA&M items their routes name, and this record opens no register entry for them.

## Distribution

On 2030-08-30 the ISSM sent Revision 1 to each recipient on the distribution list in `tools/authorization/deliveries.yaml`. The government AO already held it from the SCA, so the ISSM's copy to the AO went with this record only. Each risk owner received the rows for the entries they own.
