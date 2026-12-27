# POAM-2030-028: Verification of Two POA&M Closures

> **Notional system.** KESTREL is fictional. This record shows what an ISSO's verification of two POA&M closures holds.

| Field | Value |
|---|---|
| Item | POAM-2030-028, from ASR-2030-01-F07 of the annual security review |
| Milestone | Have an ISSO verify the closures of POAM-2030-004 and POAM-2030-011, due 2030-06-28 |
| Verified | 2030-06-26, on the demo clock |
| Verified by | Priya Raman, ISSO, who neither owns nor verified either item |
| Sent to | The SCA, Colette Marchetti, by Marcus Oyelaran, ISSM, on 2030-06-26 |
| Closure of the item | Kendra Voss, ISSO, confirmed on 2030-06-28 that this record exists and was sent |

## Why

ASR-2030-01-F07 found that five closures cited monthly review records that were not on file. The program filed the February to April records on 2030-05-31 from the reviews' own notes. POAM-2028-002 and POAM-2030-008 were reopened. This record verifies the other two closures the finding named against the records they cite.

## POAM-2030-011

| Check | Result |
|---|---|
| The record it cites | [`evidence/RK/RK-1/RK-1.8/RK-1.8.2/2030-03.md`](../../../../RK/RK-1/RK-1.8/RK-1.8.2/2030-03.md), filed 2030-05-31 for the review of 2030-03-31 |
| The milestone | Met 2030-03-05. CCB-2027-199 renewed waiver HW-001 to 2031-02-28, ahead of its 2030-06-30 expiry |
| Against the source | The decision log holds CCB-2027-199 with that date and term, and the hardening waiver register holds HW-001 to 2031-02-28 |
| Finding | The closure of 2030-03-10 rests on a decision that exists. The record it cites was filed 82 days after the closure |

## POAM-2030-004

| Check | Result |
|---|---|
| The record it cites | [`evidence/RK/RK-1/RK-1.8/RK-1.8.2/2030-04.md`](../../../../RK/RK-1/RK-1.8/RK-1.8.2/2030-04.md), filed 2030-05-31 for the review of 2030-04-30 |
| Milestone 1 | Met 2030-04-09. The source repository restored on 2030-03-12 and the mission data lake on 2030-03-19, each inside its objectives, in `infra/backup/restore-tests/2030-Q1.yaml` |
| The registry | Its restore of 2030-04-02 missed the four-hour objective by 25 minutes, and its re-test of 2030-04-09 met it, in `infra/backup/restore-tests/2030-Q2.yaml` |
| Milestone 2 | Met 2030-04-28. Coverage baseline 2.2 records each of the twelve systems as built and restore-tested between 2030-02-21 and 2030-04-28, with the restores in the two records above. The reconciliation is `infra/backup/poam-2028-002-reconciliation.md` |
| Against the source | `check_restore_tests.py` passes on the committed records |
| Finding | The closure of 2030-04-30 rests on restore records dated before it. The record it cites was filed 31 days after the closure |

## Result

Both closures rest on source records dated before them. Neither monthly record existed on its closure date, which is the weakness ASR-2030-01-F07 named. The ISSM sent the SCA each record's path and filing date, with this record, on 2030-06-26.

This record does not decide whether the SCA accepts either closure, and the program does not count either as accepted until the SCA says so. The re-verification of every closure since 2028-01-01 under condition C14 is separate work, due 2030-07-15.

Superseded on 2030-07-14: [the C14 account](c14-reverification-account.md) supersedes this record on who re-verified POAM-2030-004 and POAM-2030-011, and when. This record is otherwise kept as written.
