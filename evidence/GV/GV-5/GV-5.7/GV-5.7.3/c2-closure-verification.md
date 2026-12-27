# GV-5.7.3 Condition C2: How the 2029 Closure of POAM-2028-002 Was Verified

> **Notional system.** KESTREL is fictional. This record shows how a program explains to its AO a closure it verified against a record that was wrong.

| Field | Value |
|---|---|
| Condition | C2, reopened by [the decision on ATO-2029](../GV-5.7.2/decision-ato-pkg-2030-01.md), ruling 7, due 2030-07-31 |
| Steps | File how the 2029 closure was verified, and send a reason and a date if 2030-07-31 cannot be met, both due 2030-06-14 |
| Filed | 2030-06-12, on the demo clock |
| Prepared by | Marcus Oyelaran, ISSM |
| Sent to | The government AO, through eMASS (Notional) |
| Sources | [The reconciliation](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/poam-2028-002-reconciliation.md), the [2029-02 POA&M review](../../../../RK/RK-1/RK-1.8/RK-1.8.2/2029-02.md), and the POA&M's corrections to POAM-2028-002 |

## How the Closure Was Verified

POAM-2028-002 closed on 2029-02-28, verified by Priya Raman, ISSO, from outside the Platform Team that owns it. The method was review, the method that found the weakness. The evidence the closure cited was the 2029-02 POA&M review, which lists each of the three milestones as met.

The ISSO read that review and the milestone records in the POA&M. Both said the GitLab and Artifactory backups were done on 2029-02-19. The ISSO did not open the backup coverage baseline, the backup job list, or a restore test record, since the procedure did not ask for them. The baseline listed both systems as planned, with no job, on the day of the closure.

Thus the verification checked the record against itself. The milestone had been marked done by a catch-up batch that copied the plan's dates, and the review repeated it. No artifact the closure cited showed a backup of either system, and no step of the verification looked for one.

## Why It Was Not Caught

Three gaps let the closure stand for fourteen months:

1. The closure procedure accepted the monthly review as evidence, although the review only restates the POA&M.
2. Nothing compared a milestone that claims a backup with the backup job list and a dated restore test.
3. The state copy and the spoke rebuild had no record at all, and the closure did not ask for one.

## What Has Changed

The backup check now fails a service job whose settings, store, or identity do not match the coverage baseline. The POA&M check requires closure evidence filed in the repository. Under condition C14, an ISSO outside the work re-verifies every closure since 2028-01-01 against its source records, not against the monthly review. The [assignments](c14-reverifier-assignments.md) name Kendra Voss for this item, since Priya Raman verified it first.

## The Date of 2030-07-31

The remaining work is milestone 4 of POAM-2028-002. Each root's OpenTofu state is copied to US Gov Arizona and shown there, and the record of a spoke rebuild there is filed. The Platform Team lead, Owen Pritchard, confirmed to the ISSM on 2030-06-12 that 2030-07-31 holds. The state copies are planned for the week of 2030-07-08, and the spoke rebuild for the week of 2030-07-22, in the hours the [C8 funding record](c8-funding-record.md) leaves outside its own two items.

No request for a new date was therefore sent. If either step slips, the Platform Team lead tells the ISSM at least five working days before 2030-07-31, and the ISSM reports it to the AO before that date under C15.
