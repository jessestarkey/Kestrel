# CO-2.2.3 Condition C14: Priya Raman's Re-verification of Six POA&M Closures

> **Notional system.** KESTREL is fictional. This record shows one ISSO's own dated re-verification of POA&M closures against their milestones and source records.

| Field | Value |
|---|---|
| Condition | C14 of [the decision on ATO-2029](../../../../GV/GV-5/GV-5.7/GV-5.7.2/decision-ato-pkg-2030-01.md), re-verification due 2030-07-10 |
| Assignments | [The ISSM's assignments of 2030-06-12](../../../../GV/GV-5/GV-5.7/GV-5.7.3/c14-reverifier-assignments.md), with the June closures added on 2030-07-01 as [the account](c14-reverification-account.md) lists |
| Performed | 2030-07-09, on the demo clock |
| Performed by | Priya Raman, ISSO |
| Method | Inspection of each closure against its item's milestones and the source records they name |
| Result | Five consistent, and one closure that does not stand |

## How the Work Ran

Priya Raman read each closure on 2030-07-09, the date of this record. For each one she read the item's milestones in `tools/poam/poam.yaml`, then the source records those milestones name. She did not count a monthly POA&M review as a source.

She took no part in the work of any item below, and she did not verify any of these closures first. She did verify POAM-2030-024's closure of 2030-06-28 and POAM-2030-025's of 2030-06-27, so those went to other ISSOs.

## Results

| Item | Closure | First verified by | Source records read | Result |
|---|---|---|---|---|
| POAM-2028-007 | 2029-03-16 | Tomás Herrera | `evidence/DI/DI-2/DI-2.3/DI-2.3.3/README.md`, the controller upgrade and the PostgreSQL 15 retirement | Consistent. The closure cites the 2029-03 review rather than this record |
| POAM-2030-003 | 2030-02-27 | Tomás Herrera | `evidence/RK/RK-1/RK-1.6/RK-1.6.2/README.md`, and rules (7) and (8) of `tools/poam/check.py` | Consistent |
| POAM-2030-011 | 2030-03-10, reopened 2030-06-30 | Kendra Voss | Waiver HW-001 in `infra/policy/hardening/waivers.yaml`, the decision of 2030-03-05 that renewed it, and the weekly benchmark's results | The closure does not stand. It reopened on 2030-06-30 under ASR-2030-01-F13 Revision 1 |
| POAM-2030-031 | 2030-05-31 | Tomás Herrera | `evidence/GV/GV-5/GV-5.7/GV-5.7.2/decision-ato-pkg-2030-01.md`, ruling 5 | Consistent |
| POAM-2030-009 | 2030-06-27 | Tomás Herrera | `evidence/CO/CO-3/CO-3.1/CO-3.1.2/poam-2030-009-closure.md` and the records it names | Consistent |
| POAM-2030-030 | 2030-06-27 | Tomás Herrera | `evidence/GV/GV-5/GV-5.9/GV-5.9.2/sctm-corrections-2030-06.md` and the SCTM rows it names | Consistent |

## POAM-2030-011 Under POAM-2030-028

POAM-2030-028 asks who re-verified POAM-2030-011 and when. Priya Raman re-verified it on 2030-07-09 in this record. She also did the June re-verification, which found the closure consistent on the waiver and its renewal.

That June reading stands only for the waiver. ASR-2030-01-F13 Revision 1 kept the part that found no dated result showing the node benchmark ran each week under the compensating controls. No dated extract was on file on 2030-03-10, so the closure rested on a weekly job with no result behind it.

The record therefore shows the closure of 2030-03-10 as one that does not stand. The item reopened on 2030-06-30, and its new milestones carry the dated extract and Tomás Herrera's verification. It goes to the AO as a mismatch under C14.

## Limits

POAM-2028-007's closure cites a monthly review, not its source record. The record exists and agrees with the closure, and the account asks the item's owner to cite it beside the closure.
