# RK-1.8.2 Summary 2030-04 Correction: Correction to the April 2030 Monthly Summary

> **Notional system.** KESTREL is fictional. This record shows how a correction to a monthly continuous monitoring summary is filed beside the summary as sent.

| Field | Value |
|---|---|
| Month | 2030-04, the summary filed 2030-04-30 |
| Corrects | [The April summary](summary-2030-04.md), kept as sent |
| Filed | 2030-05-31, on the demo clock |
| Filed by | Marcus Oyelaran, ISSM |
| Sent to | The government AO |
| eMASS record | KESTREL monthly continuous monitoring summary, 2030-04, correction (Notional) |
| Condition | C5 of the decision on IATT-2028-EXT2, and C17 of the decision on ATO-2029 |

## Why This Correction Is Filed

Condition C17 of the decision on ATO-2029 restores the April summary as sent and files its correction beside it with its own date. The decision records that the program redrafted the March and April summaries. The summary in this folder is the one sent on 2030-04-30, and this record sets out each place it differs from the records.

## What the Summary Got Wrong

| Section | As sent | What the records show | Record |
|---|---|---|---|
| Open POA&M Items by Severity | High 3, Medium 9, Low 8 | High 3, Medium 9, Low 4 | `evidence/RK/RK-1/RK-1.8/RK-1.8.2/2030-04.md` |
| Metrics Against Thresholds | Four milestones overdue: POAM-2030-004, POAM-2030-007, POAM-2030-008, and POAM-2030-011 | None of the four was overdue. POAM-2030-004, POAM-2030-008, and POAM-2030-012 closed on 2030-04-30, POAM-2030-011 on 2030-03-10, and POAM-2030-007 on 2030-02-27 | `evidence/RK/RK-1/RK-1.8/RK-1.8.2/2030-02.md` to `evidence/RK/RK-1/RK-1.8/RK-1.8.2/2030-04.md` |
| Metrics Against Thresholds | ACC-2028-006 ended 2030-03-31 without a renewal decision | ACC-2028-006 had already expired on 2030-03-31, so it was no longer an acceptance near expiry | `tools/risk/acceptances.yaml` |
| Accepted Risks | ACC-2028-006 was granted to 2030-03-31 | ACC-2028-006 was not granted in April. ACC-2029-004, granted on 2030-01-29 and ending 2031-01-28, was the only acceptance in force | `tools/risk/acceptances.yaml` |
| Conditions | C2 closed on 2029-02-28 | POAM-2028-002, on which C2 rested, reopened on 2030-04-15 under SAR-2030-004. The government AO reopened C2 from that day on 2030-05-31 | `tools/poam/poam.yaml`, `evidence/GV/GV-5/GV-5.7/GV-5.7.2/decision-ato-pkg-2030-01.md` |
| Determination | The package disclosed three known gaps | The Package Accuracy Attestation of 2030-04-14 discloses five: GAP-2030-01 to GAP-2030-05 | `evidence/GV/GV-5/GV-5.8/GV-5.8.4/attestation.md` |
| Determination | Four milestones were past their dates, with POAM-2030-004's restore milestone still with the Platform Team | POAM-2030-004 met both milestones, on 2030-04-09 and 2030-04-28, and closed on 2030-04-30. The two milestones the April review records as missed were POAM-2029-001's and POAM-2029-002's, both due 2030-04-30 | `evidence/RK/RK-1/RK-1.8/RK-1.8.2/2030-04.md` |

ASR-2030-01-F07 did not accept the closures of POAM-2030-004 and POAM-2030-008, since the April review was not on file when the SCA counted on 2030-05-15. POAM-2030-008 reopened on 2030-05-30, and an ISSO re-verifies POAM-2030-004 under POAM-2030-028.

## Effect on the Determination

The April summary overstated the overdue milestones and understated the known gaps. It did not report POAM-2028-002's reopening against C2, which the May summary reports. Its statements on C4, C7, C9, and the test traffic stand.
