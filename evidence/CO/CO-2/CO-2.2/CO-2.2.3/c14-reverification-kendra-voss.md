# CO-2.2.3 Condition C14: Kendra Voss's Re-verification of Nine POA&M Closures

> **Notional system.** KESTREL is fictional. This record shows one ISSO's own dated re-verification of POA&M closures against their milestones and source records.

| Field | Value |
|---|---|
| Condition | C14 of [the decision on ATO-2029](../../../../GV/GV-5/GV-5.7/GV-5.7.2/decision-ato-pkg-2030-01.md), re-verification due 2030-07-10 |
| Assignments | [The ISSM's assignments of 2030-06-12](../../../../GV/GV-5/GV-5.7/GV-5.7.3/c14-reverifier-assignments.md), with the June closures added on 2030-07-01 as [the account](c14-reverification-account.md) lists |
| Performed | 2030-07-08, on the demo clock |
| Performed by | Kendra Voss, ISSO |
| Method | Inspection of each closure against its item's milestones and the source records they name |
| Result | Eight consistent and one mismatch, on a closure already withdrawn |

## How the Work Ran

Kendra Voss read each closure on 2030-07-08, the date of this record. For each one she read the item's milestones in `tools/poam/poam.yaml`, then the source records those milestones name. She did not count a monthly POA&M review as a source, since it restates the POA&M, as the assignments direct.

She took no part in the work of any item below, and she did not verify any of these closures first. She did verify POAM-2030-011's closure of 2030-03-10, so that closure went to Priya Raman.

## Results

| Item | Closure | First verified by | Source records read | Result |
|---|---|---|---|---|
| POAM-2028-001 | 2028-06-16 | Priya Raman | `evidence/NE/NE-2/NE-2.7/NE-2.7.4/README.md`, the CSSP pool's subnet and rule | Consistent |
| POAM-2028-002 | 2029-02-28, withdrawn 2030-04-15 | Priya Raman | The backup coverage baseline as it stood on 2029-02-28, and SAR-2030-004 | Mismatch. Milestone 1 was not met, since the baseline listed both backups as planned with no job |
| POAM-2028-003 | 2029-02-28 | Tomás Herrera | `evidence/DA/DA-3/DA-3.1/DA-3.1.3/README.md` and `infra/crypto/check_inventory.py`, which shows no use on an unidentified module | Consistent. The closure cites the 2029-02 review rather than these records |
| POAM-2028-008 | 2029-03-30 | Priya Raman | `evidence/DA/DA-1/DA-1.1/DA-1.1.1/README.md`, the catalog host and its first report-only pass | Consistent. The closure cites the 2029-03 review rather than this record |
| POAM-2030-004 | 2030-04-30 | Tomás Herrera | `infra/backup/restore-tests/2030-Q1.yaml`, `2030-Q2.yaml`, and `infra/backup/objective-validation.yaml` | Consistent. The closure cites the 2030-04 review rather than these records |
| POAM-2030-012 | 2030-04-30 | Tomás Herrera | The CM-6(2) and SA-5 rows of `docs/05-sctm/index.md`, and `evidence/AI/AI-5/AI-5.8/AI-5.8.1/README.md` for the model card | Consistent. The closure cites the 2030-04 review rather than these records |
| POAM-2030-007 | 2030-06-12 | Tomás Herrera | `evidence/DI/DI-4/DI-4.8/DI-4.8.5/verification-2030-06.md`, the station logs it reads, and the corrected window records | Consistent |
| POAM-2030-008 | 2030-06-27 | Tomás Herrera | `evidence/GV/GV-5/GV-5.9/GV-5.9.2/sctm-corrections-2030-06.md` and the dated revision lines it names | Consistent |
| POAM-2030-025 | 2030-06-27 | Priya Raman | `evidence/GV/GV-5/GV-5.7/GV-5.7.3/poam-2030-025-closure.md` and the check it names | Consistent |

## POAM-2030-004 Under POAM-2030-028

POAM-2030-028 asks who re-verified POAM-2030-004 and when. Kendra Voss re-verified it on 2030-07-08 in this record, against the three restore test records above. She was also the ISSO named for the June re-verification of the same closure, whose date no record settles. This record supersedes that June work, as [the account](c14-reverification-account.md) states. Every restore entry other than the registry's first test fell inside its objective, and the registry's re-test did too.

## The One Mismatch

POAM-2028-002's closure of 2029-02-28 did not rest on its first milestone. The program found this itself and reopened the item on 2030-04-15, and the AO reopened C2 on 2030-05-31. The mismatch is not new, and it goes to the AO with the others under C14.

## Limits

Four of the consistent closures cite a monthly review as their evidence, not the source records. The source records exist and agree with each closure. The account asks each item's owner to cite the source record beside the closure, since the POA&M entries belong to those owners.
