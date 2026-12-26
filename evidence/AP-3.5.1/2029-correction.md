# AP-3.5.1 Cycle 2029 Correction: Who Scoped PT-2029-01, and When Its Rules Were Approved

> **Notional system.** KESTREL is fictional. This record shows how a correction to a cycle record is filed beside the record as it was written.

| Field | Value |
|---|---|
| Corrects | [The 2029 cycle record](2029.md), kept as written on 2029-02-20 |
| Filed | 2030-06-26, on the demo clock |
| Filed by | Marcus Oyelaran, ISSM |
| Sent to | Colette Marchetti, the SCA's lead assessor (Notional), as the response to ASR-2030-01-F02 |
| Finding | ASR-2030-01-F02, under POAM-2030-026 |

## Why This Correction Is Filed

ASR-2030-01-F02 found that the records disagree on who scoped PT-2029-01 and when the ISSM approved its rules. The pentest register and the activity record say the ISSM scoped the test and approved ROE-2029-01 on 2028-12-30. The 2029 cycle record names the PMO ISSE as the one who scoped it, and dates the approval 2029-02-20. That date falls fifteen days after the window opened on 2029-02-05.

The cycle record stays as it was written, and this record sets out each place it differs from the records. The pentest register names this record beside PT-2029-01, so a reader of either finds the other.

## What the Records Show

The ISSM read every record of PT-2029-01's scoping and approval. Four of them agree, and they were written at the time rather than afterwards.

| Record | Date | What it shows |
|---|---|---|
| [The rules of engagement delivery](delivery-rules-of-engagement.md) | 2028-12-30 | The provider signed ROE-2029-01 and the ISSM received it. The provider cannot have signed rules that had not been approved |
| [The activity record](README.md) | 2028-12-31 | The ISSM scoped the test under C28, so the PMO ISSE did not scope a check of the PMO ISSE's own design |
| CCB-2027-162 | 2028-12-31 | The board approved AP-3.5.1 with the ISSM as the one who scopes |
| [`pentest.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/pentest.yaml) | 2028-12-31 | `scoped_by` is the ISSM, and ROE-2029-01 was approved by the ISSM on 2028-12-30 |

No record of a second approval exists, on 2029-02-20 or any other date. Thus, the approval of record is the one of 2028-12-30, and the ISSM is the one who scoped the test.

## What the Cycle Record Got Wrong

| Field | As written | What the records show |
|---|---|---|
| Performed by | Jordan Ellery, PMO ISSE | The PMO ISSE wrote the cycle record. The ISSM scoped the test |
| Scope | The PMO ISSE scoped the test with the provider | The ISSM scoped it on 2028-12-30, and the provider accepted that scope the same day |
| Scope | The DMZ edge, the platform services, and the mission team spokes in Platform Prod | All six areas of the scope: outside paths, cloud, data center, identity, pipeline, and fleet |
| Rules of Engagement | Approved by the ISSM on 2029-02-20 | Approved by the ISSM on 2028-12-30, before the provider signed and before the window opened |

## How the Error Arose

The board assigns the yearly cycle to the Program Office (PMO ISSE), with the penetration testing provider. The PMO ISSE therefore wrote the 2029 cycle record, and named the record's writer as its performer. The record dated the approval on the day it was written, 2029-02-20, rather than the day of the approval. Its scope paragraph summarized the first paths the provider planned to try, not the scope the rules held.

The ISSM performed and wrote the 2030 cycle record, and it names the scope and the rules correctly. The 2031 cycle is still assigned to the PMO ISSE, so the ISSM has asked for the series to be assigned to the Security Team (ISSM). Until it is, the ISSM performs each cycle and the PMO ISSE does not write its record.

## Effect

The correction changes no date in the pentest register and no term of ROE-2029-01. The test was scoped by the ISSM, and its rules were approved before its window, as CA-8(1) and ASP Section 7 require. However, PT-2029-01 never ran, so no result rests on the corrected record.
