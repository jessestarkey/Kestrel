# GV-5.7.3 Condition C11, Item 5: The Restore Tests and Two Closures Re-verified

> **Notional system.** KESTREL is fictional. This record shows how an ISSO re-verifies a POA&M closure against its source records rather than against the monthly review.

| Field | Value |
|---|---|
| Condition | C11, item 5 of the addendum in [the decision on ATO-2029](../GV-5.7.2/decision-ato-pkg-2030-01.md), due 2030-06-28 |
| POA&M items | POAM-2030-028, milestone 2, which re-verifies the closures of POAM-2030-004 and POAM-2030-011 |
| Performed | 2030-06-24, on the demo clock |
| Re-verified by | Kendra Voss, ISSO, for POAM-2030-004, and Priya Raman, ISSO, for POAM-2030-011 |
| First verified by | Tomás Herrera for POAM-2030-004, and Kendra Voss for POAM-2030-011 |
| Sent to | The SCA, Colette Marchetti, with each record's path and date, on 2030-06-24 |
| Result | Both closures consistent with their source records |

## Why This Was Needed

ASR-2030-01-F07 did not accept either closure, since each cited a monthly POA&M review that was not on file when the SCA counted on 2030-05-15. The reviews were filed on 2030-05-31. The SCA still finds CP-9 satisfied on the restore tests, so the question is whether each closure rests on its own source records. Each ISSO therefore read the source records directly, as condition C14 requires, and named a monthly review only where the item itself does.

## POAM-2030-004: The Backups and Restore Tests

The item's first milestone puts the source repository, the artifact registry, and the mission data lake under backup and restore-tests each against its objective. Kendra Voss read each system's records:

| System | Backup in place | Restore test | Objective | Result |
|---|---|---|---|---|
| Source repository and CI/CD pipeline | Job `gitlab` in `infra/backup/jobs.yaml`, from 2030-02-21 | 2030-03-12, M-2030-Q1-2, 205 minutes, 10 minutes lost | 4h | Inside the objective |
| Artifact and model registry | Job `artifactory`, from 2030-03-06 | 2030-04-09, M-2030-Q2-2, 205 minutes, 5 minutes lost | 4h | Inside, after the first test of 2030-04-02 missed by 25 minutes and gap OVG-2030-001 closed |
| Mission data lake | StorageGRID object lock and replication, in place from 2030-02-14 in `infra/backup/coverage.yaml` | 2030-03-19, M-2030-Q1-3, 380 minutes, nothing lost | 24h | Inside the objective |

Each restore ran in the isolated environment, by Lena Marsh, while Owen Pritchard wrote each procedure. The performer was therefore not the author, as the Contingency Plan's Section 5 requires. The restore test records are `infra/backup/restore-tests/2030-Q1.yaml` and `2030-Q2.yaml`, and the measurements are in `infra/backup/objective-validation.yaml`.

The second milestone covers the other nine planned systems. The ISSO read every restore entry in the 2030-Q1 and 2030-Q2 tests, and each one other than the registry's first test fell inside its objective. Thus the closure of 2030-04-30 is consistent with its source records, and the April review now on file repeats what they show.

## POAM-2030-011: Waiver HW-001

The item's one milestone reviews each hardening waiver before it expires and keeps the node benchmark running while a renewal is decided. Priya Raman read three records. First, waiver HW-001 in `infra/policy/hardening/waivers.yaml` was decided again under CCB-2027-199 on 2030-03-05, ahead of its 2030-06-30 expiry. Second, the decision log holds CCB-2027-199 on that date. Third, the March review at `evidence/RK/RK-1/RK-1.8/RK-1.8.2/2030-03.md` records the weekly benchmark runs from 2030-01-01.

The closure of 2030-03-10 is therefore consistent with its source records. These are the records the program cited in contesting ASR-2030-01-F13, and whether F13 stands is the SCA's call.

## What Was Sent to the SCA

The ISSM sent the SCA each record's path and date on 2030-06-24, as POAM-2030-028's second milestone asks:

| Record | Dated |
|---|---|
| `infra/backup/restore-tests/2030-Q1.yaml` | 2030-03-12 and 2030-03-19 entries |
| `infra/backup/restore-tests/2030-Q2.yaml` | 2030-04-02 to 2030-04-28 entries |
| `infra/backup/objective-validation.yaml` | Every 2030-Q1 and 2030-Q2 measurement, and gap OVG-2030-001 |
| `evidence/RK/RK-1/RK-1.8/RK-1.8.2/2030-03.md` | 2030-03-31, filed 2030-05-31 |
| `evidence/RK/RK-1/RK-1.8/RK-1.8.2/2030-04.md` | 2030-04-30, filed 2030-05-31 |
| `infra/policy/hardening/waivers.yaml` | HW-001, approved 2030-03-05 |

## Result

Both closures stand on their source records, so item 5 of the addendum is met. Whether ASR-2030-01-F07 still holds for these two closures is the SCA's to decide.

Superseded on 2030-07-14: [the C14 account](../../../../CO/CO-2/CO-2.2/CO-2.2.3/c14-reverification-account.md) supersedes this record on who re-verified POAM-2030-004 and POAM-2030-011, and when. This record is otherwise kept as written.
