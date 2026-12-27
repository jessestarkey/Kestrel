# CO-2.2.3 Condition C14: Tomás Herrera's Re-verification of Five POA&M Closures

> **Notional system.** KESTREL is fictional. This record shows one ISSO's own dated re-verification of POA&M closures against their milestones and source records.

| Field | Value |
|---|---|
| Condition | C14 of [the decision on ATO-2029](../../../../GV/GV-5/GV-5.7/GV-5.7.2/decision-ato-pkg-2030-01.md), re-verification due 2030-07-10 |
| Assignments | [The ISSM's assignments of 2030-06-12](../../../../GV/GV-5/GV-5.7/GV-5.7.3/c14-reverifier-assignments.md), with the June closures added on 2030-07-01 as [the account](c14-reverification-account.md) lists |
| Performed | 2030-07-10, on the demo clock |
| Performed by | Tomás Herrera, ISSO |
| Method | Inspection of each closure against its item's milestones and the source records they name |
| Result | Two consistent and three mismatches, each on a closure already withdrawn |

## How the Work Ran

Tomás Herrera read each closure on 2030-07-10, the date of this record. For each one he read the item's milestones in `tools/poam/poam.yaml`, then the source records those milestones name. He did not count a monthly POA&M review as a source.

He took no part in the work of any item below, and he did not verify any of these closures first. He verified the June closures of POAM-2030-007 and POAM-2030-008 himself, so those went to Kendra Voss. The closures he reads here are the earlier ones the program withdrew.

## Results

| Item | Closure | First verified by | Source records read | Result |
|---|---|---|---|---|
| POAM-2028-006 | 2029-03-30 | Priya Raman | `evidence/AI/AI-5/AI-5.4/AI-5.4.1/README.md`, the injection regression corpus and its runs | Consistent. The closure cites the 2029-03 review rather than this record |
| POAM-2030-007 | 2030-02-27, withdrawn 2030-05-31 | Priya Raman | The baseline window records of 2029-06-05 and 2029-12-04, and ASR-2030-01-F14 | Mismatch. The window records gave 2030-01-21 as their recorded date, after the windows they record |
| POAM-2030-008 | 2030-04-30, withdrawn 2030-05-30 | Priya Raman | The records re-tagged for AC-17(4), IA-8, and IA-8(1), with CRI-2030-014-F04 and ASR-2030-01-F06 | Mismatch. The re-tagged records carried no dated revision line, and the cited review was not on file |
| POAM-2030-024 | 2030-06-28 | Priya Raman | `evidence/DI/DI-4/DI-4.8/DI-4.8.8/reconciliation-2030-06.md` and its check | Consistent |
| POAM-2030-028 | 2030-06-28, withdrawn 2030-06-30 | Kendra Voss | `evidence/GV/GV-5/GV-5.7/GV-5.7.3/c11-item-5-restore-reverification.md` and `evidence/CO/CO-2/CO-2.2/CO-2.2.3/poam-2030-028-verification.md` | Mismatch. The two records disagreed on who re-verified POAM-2030-004 and on the date, as ASR-2030-02-F01 found |

## The Three Mismatches

Each mismatch is on a closure the program has already withdrawn, and each later closure or reopening is recorded on its item. The program found POAM-2030-007's and POAM-2030-008's through the annual review and the inspection, and the SCA found POAM-2030-028's. None is new, and each goes to the AO under C14.

## Limits

Tomás Herrera first verified ten closures in the C14 set, including POAM-2030-004's closure of 2030-04-30. He therefore re-verified none of those ten. His confirmation of POAM-2030-028, in [the account](c14-reverification-account.md), rests on Kendra Voss's and Priya Raman's records, not on his own reading.
