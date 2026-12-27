# Decision: IATT-2028-EXT2, the Further Extension of the Interim Authorization to Test

> **Notional system.** KESTREL is fictional. This record shows what the government AO's decision on a further extension of an interim authorization to test holds.

| Field | Value |
|---|---|
| Decision by | The government AO |
| On the request of | Marcus Oyelaran, ISSM, sent 2030-04-15 with package PKG-2030-01 |
| Decision | Granted to the requested end date, with amended and new conditions |
| Decision date | 2030-05-06, the fifteenth working day after the request arrived |
| Current end date | 2030-05-31 |
| New end date | 2030-08-31, or the ATO decision if it comes first |
| Also decided here | The AO staff's answer on package completeness, the ISSM's request of 2030-02-12 on POAM-2028-004, and CCSD revision 1.2 |

## What Was Decided

The government AO extends the interim authorization to test to 2030-08-31. It ends on that date, at the ATO decision, or on the AO's notice that a condition has lapsed, whichever comes first.

The scope, data, exclusions, and risk acceptance delegation stay as granted on 2028-02-04 and carried by the decision of 2030-01-08. One correction is made to the connections, set out below.

This is the last extension of the interim authorization to test that the AO expects to grant. A further extension will be weighed only if the shortfall comes from a party outside the program, and only on a request that reaches the AO by 2030-07-17.

## Why

The ISSM sent the request 46 days before the current end, as condition C9 required. The SCA delivered the SAR on 2030-02-13 and the RAR on 2030-03-06, both ahead of their expected dates. The program sent the package on time under condition C7.

The RAR rates the aggregate residual risk High, through AGG-1 in the flight safety and keys tier, where a High risk is never carried. Its condition R-1 makes a full penetration test of production a condition of any ATO. No penetration test had reported when the package was sent.

The contract C28 provider never delivered PT-2029-01, and the ISSM reported that under C9 on 2030-03-13, in `evidence/GV/GV-5/GV-5.7/GV-5.7.3/c9-penetration-test-slip.md`. The test moved into the SCA's annual security review, which plans its report for 2030-05-29. The AO therefore cannot weigh the test before the current end of 2030-05-31.

The requested end of 2030-08-31 follows the sequence the request sets out. The test report, the RAR's reissue, the closure of Critical and High findings by 2030-07-31, and the AO's 30 days all fit inside it. The AO grants it in full for that reason.

The program has not caused the main delay again. The provider's silence and the SCA's earlier slips caused it. The program's own items still weigh against it, and the conditions below answer them.

## The Package Is Not Complete

The AO's staff owed the ISSM an answer by 2030-04-22 on whether the package was complete. No answer was sent to the ISSM by that date. That failure was this office's, and the AO gives the answer here, ten working days late.

PKG-2030-01 is not complete against What the ATO Package Must Hold in the decision of 2030-01-08. The 14-day lead time and the AO's 30 days have not started. The shortfalls the AO's staff found are these four.

| Item | What is missing | Record |
|---|---|---|
| R-1 and R3 | No penetration test of production has reported | GAP-2030-01 in `evidence/GV/GV-5/GV-5.8/GV-5.8.4/attestation.md`, SAR-2030-001 |
| Item 6, R2 | The SCTM still carries the rows SAR-2030-007 named, although that finding was due 2030-03-31 | GAP-2030-03, POAM-2030-008 |
| R-2 | The backups of the source repository, the artifact registry, and the mission data lake were not restore-tested by 2030-04-15 | GAP-2030-04, SAR-2030-004 |
| R-3 | No live confirmation closed between 2030-01-31 and 2030-03-31, so every component that will carry production traffic still has open confirmations | `evidence/GV/GV-5/GV-5.7/GV-5.7.3/c4-open-conditions-report.md` |

GAP-2030-02, the CCSD revision, is not counted against the program. The revision reached the AO on 2030-03-27, and its delay is this office's. The AO approves the revision in the next section of this record.

GAP-2030-05, the AI use cases, does not make the package incomplete. The package shows each use case out of operational use, and an ATO can exclude them.

The attestation of 2030-04-14 disclosed each gap with a date. The AO credits that disclosure, which let the AO weigh each gap rather than find it. The April monthly summary names three known gaps where the attestation names five, and the May summary should correct it.

## CCSD Revision 1.2

The AO approves CCSD revision 1.2, sent by the PMO ISSE on 2030-03-27 in `evidence/GV/GV-5/GV-5.8/GV-5.8.1/ccsd-section-1-revision.md`. It adds the DNS threat feed vendor and the paging service to Section 1, and it changes no level and no control selection.

The categorization reassessments of 2028-07-17 and 2029-06-27 each weighed both interconnections and found no level moved. The SCA's review of the revision is not recorded. The approval stands unless the SCA sends the AO an objection by 2030-05-20.

## The Connections Correction

The connections list of 2028-02-04 never named flows F29 and F30. The SADD's network design sends KESTREL's outbound allow-list over them, including the Microsoft 365 DoD tenant, PKI revocation, the time reference, the package mirror, the threat feed, and the paging service.

The test has used those flows since 2028 under interconnection agreements signed on 2027-12-30. The AO adds F29 and F30 to the connections, limited to the allow-listed classes the SADD names. The AO ratifies their earlier use on the same basis.

## The Request of 2030-02-12 on POAM-2028-004

The ISSM asked under C8 whether POAM-2028-004 may keep its completion of 2030-06-15. The request went unanswered for nearly three months, and that delay was this office's.

The AO confirms 2030-06-15 as the item's completion. The date was in the record when C8 was set, and the extension makes room for it. The milestones of 2030-05-15 and 2030-05-31 stay as they are, and C8's reporting term applies to each.

## Conditions

| ID | Condition | Owner | Due |
|---|---|---|---|
| C4 | Close each of the board's open conditions to confirm a design on a live system before that component carries test traffic. Each monthly summary reports the standing from the open board conditions register | Security Team, with Ruth Castellanos, chief engineer | 2030-08-31 |
| C5 | Send and file the monthly continuous monitoring summary as C5 now reads. A correction to a sent summary is filed as its own dated record, and the summary as sent is kept unchanged | Marcus Oyelaran, ISSM | 2030-08-31 |
| C8 | Report any slip of POAM-2028-004 or POAM-2028-005 to the AO in writing before the milestone's date. Neither item moves past 2030-08-31 without the AO's written decision | Security Team for POAM-2028-004, Platform Team for POAM-2028-005 | 2030-08-31 |
| C11 | Send the AO a package addendum that closes each shortfall in the table above, with a reissued RAR and a reissued Package Accuracy Attestation | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE | 2030-07-31 |
| C12 | Send the AO the full Continuous Monitoring Plan, versions 1.1 to 1.4 and the eight proposed changes, for decision. Until the AO decides, version 1.0 is the plan in force, and the plan page says so | Marcus Oyelaran, ISSM | 2030-06-14 |
| C13 | If the addendum cannot reach the AO by 2030-07-31, send a request that names the cause and the party responsible | Marcus Oyelaran, ISSM | 2030-07-17 |

Conditions C1 to C3, C6, C7, C9, and C10 stay closed as the authorization record shows them. C12 answers internal audit finding IA-2030-01-01, which reached the AO on 2030-05-02.

The stop rule of the decision of 2030-01-08 still applies. If the AO has not decided by 2030-08-31, the ISSM stops new test traffic that day and tells the AO in writing.

## What the AO Commits To

The AO decides the ATO within 30 days of a complete addendum, and by 2030-08-30 if the addendum arrives by 2030-07-31. The AO decides the full Continuous Monitoring Plan within 15 working days of receiving it.

The AO's staff answer on completeness within five working days of the addendum. This office missed that term once, and the AO will report any second miss to the ISSM in writing.

## What This Does Not Decide

This decision does not decide the ATO on PKG-2030-01. The AO takes that decision on its own record by 2030-05-31, once the annual security review reports.

This decision does not decide whether the annual security review's penetration test counts toward CA-8. The AO decides that once the test summary arrives.

This decision does not decide ACC-2028-006, ACC-2029-001, or ACC-2029-002. Those remain before the AO and are decided by 2030-05-31.
