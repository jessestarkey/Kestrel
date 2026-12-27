# Decision: The ATO on Package PKG-2030-01, and the Matters Before the AO on 2030-05-31

> **Notional system.** KESTREL is fictional. This record shows what the government AO's deferred authorization decision and its related rulings hold.

| Field | Value |
|---|---|
| Decision by | The government AO |
| Package | PKG-2030-01, sent 2030-04-15 by Marcus Oyelaran, ISSM |
| ATO decision | Deferred. No ATO is granted on PKG-2030-01 as submitted |
| Decision date | 2030-05-31 |
| Authority to test meanwhile | The interim authorization to test, extended to 2030-08-31 on 2030-05-06 under IATT-2028-EXT2 |
| Addendum due | 2030-07-31, under condition C11 |
| ATO decision due | 2030-08-30, if the addendum is complete |

## Summary of Rulings

| No. | Matter | Ruling |
|---|---|---|
| 1 | IATT-2028-EXT2 | Granted on 2030-05-06 to 2030-08-31, in its own record |
| 2 | The ATO on PKG-2030-01 | Deferred, with the interim authorization to test running meanwhile |
| 3 | C8 and the missed 2030-05-15 milestones | Breach recorded. Funded date of 2030-07-31 chosen for both items, with no risk acceptance |
| 4 | PT-ASR-2030-01 and CA-8 | Does not count as the 2030 CA-8 penetration test. A hands-on test is still owed |
| 5 | ACC-2028-006 | Second extension granted to 2030-12-18 for test and certification use only |
| 6 | ACC-2029-001 and ACC-2029-002 | ACC-2029-001 refused for now. ACC-2029-002 accepted for development and test use only |
| 7 | Condition C2 | Reopened from 2030-04-15, due 2030-07-31 |
| 8 | The 13 items completing after 2030-08-31 | None blocks the ATO decision except the parts named below. Each may move only on the AO's written decision |
| 9 | Completeness, the request of 2030-02-12, and CCSD 1.2 | Decided on 2030-05-06 in the IATT-2028-EXT2 record |

## 2. The ATO on PKG-2030-01

The AO does not grant an ATO on this record. The AO does not deny one either, because the record shows a system that can reach an authorizable state within the extended test period.

RAR-2029-01 rates the aggregate residual risk High through AGG-1, in the flight safety and keys tier. The risk appetite never carries a High risk in that tier. AGG-1 falls only once a penetration test of production reports and the live confirmations close.

Neither has happened on the record before the AO. The penetration test does not count, as ruling 4 explains. No live confirmation closed between 2030-01-31 and 2030-03-31, and the 26 in the flight safety and keys tier now complete on 2030-10-31 under POAM-2030-005.

The annual security review, ASR-2030-01 Revision 1 in `evidence/CO/CO-2/CO-2.3/CO-2.3.2/delivery-annual-review-report.md`, adds weight to that reading. It found 21 of 55 controls other than satisfied. It found one POA&M closure resting on a record its own milestone contradicts, and five closures citing records that were not on file.

The internal audit adds its High finding IA-2030-01-01, sent in `evidence/CO/CO-3/CO-3.1/CO-3.1.3/ia-2030-01-01-to-ao.md`. The package carried the Continuous Monitoring Plan at version 1.4, and the AO has approved only version 1.0. Condition C12 of the IATT-2028-EXT2 record answers that finding, and it is due 2030-06-14.

The inspection CRI-2030-014 rated KESTREL Marginal on 2030-05-24, in `evidence/CO/CO-3/CO-3.2/CO-3.2.3/delivery-results-cri-2030-014.md`. No built asset has a current STIG checklist or a credentialed ACAS result. The register of vulnerability directives and tasking orders also stops in April 2028.

The program's boundary design held up well against every path Tern Point judged. The AO credits that, and credits the program for disclosing its own gaps in the attestation. The problem is that the record shows design, not operation.

### What the Addendum Must Hold

The addendum reaches the AO by 2030-07-31 under C11. It adds to PKG-2030-01 rather than replacing it, and it holds these items.

1. The report of a hands-on penetration test of production, as ruling 4 sets out, with each Critical or High finding closed or accepted by the AO.
2. RAR-2029-01 reissued by the SCA on that test and on the live confirmations, showing AGG-1 below High.
3. For the 26 flight safety and keys confirmations under POAM-2030-005, either each one closed or each component named for exclusion from production until it closes.
4. The SCTM corrected under POAM-2030-008 and POAM-2030-030, with every Implemented row resting on a filed record.
5. The restore tests of the source repository, the artifact registry, and the mission data lake, re-verified under POAM-2030-028.
6. Condition C2 met, as ruling 7 sets out.
7. The AO's decision on the full Continuous Monitoring Plan under C12, and the plan in force as the package carries it.
8. A current STIG checklist and a credentialed ACAS result for each built asset in the flight safety and keys tier, under POAM-2030-023, with the rest of the estate planned by date.
9. The re-verification of POA&M closures that condition C14 requires.
10. A Package Accuracy Attestation reissued after the last addendum artifact is packaged.

An ATO granted on the addendum will exclude every AI use case from operational use until it holds a Certification to Field record. It will also carry R-4 and R-6 of the RAR as terms.

## 3. Condition C8 and the Missed Milestones

C8 required a written report of any slip before the milestone's date. POAM-2028-004 and POAM-2028-005 each missed a milestone due 2030-05-15. The ISSM reported both on 2030-05-31, sixteen days after the date, in `evidence/GV/GV-5/GV-5.7/GV-5.7.3/c8-slip-reports.md`.

The AO treats that as a breach of C8. The same record also withdraws the report of 2030-03-26, which told the AO that four of the seven platform models had cleared their gates, when none of the seven had cleared.

A false report to the AO is the more serious part. The AO does not end the authorization for this breach. Both items are Medium in the mission data tier, no test traffic rests on them, and the program corrected the report itself.

A second breach of a reporting condition, or a second inaccurate report to the AO, ends the interim authorization to test on the AO's notice. The ISSM tells the program manager and each team lead of this term by 2030-06-07.

The AO chooses the funded date of 2030-07-31 for both items, not a risk acceptance. RAR-2029-01 says POAM-2028-004's treatment needs a resource decision, not another date. Ten products without a reviewed design gate are a weakness to fix, not a risk to carry.

Dana Whitfield, as program manager, sends the AO by 2030-06-14 the named people and hours that fund each item to 2030-07-31. If either item misses 2030-07-31, the products or findings still open are excluded from production scope in any ATO until each closes.

Any POAM-2028-005 finding still open on 2030-07-31 may go to the Risk Acceptance Process as its own entry. It may not carry the item past that date.

## 4. PT-ASR-2030-01 and CA-8

PT-ASR-2030-01 does not count as the program's 2030 penetration test under CA-8. Its summary, `evidence/CO/CO-2/CO-2.3/CO-2.3.2/delivery-tern-point-pentest-summary.md`, states that no tester touched a live system.

Tern Point judged each path from the repository's configuration and ran the repository's own checks. The summary itself says a live test could find weaknesses the configuration does not show, and it cannot rule them out. A penetration test tries attacks against the running system, and this one did not.

The provider's independence is not what keeps the test from counting. Tern Point worked under the SCA's subcontract, outside the program, and that meets CA-8(1). A test by the same provider under the same subcontract would count, provided it is run against the running system.

The test still counts as evidence for the annual review's own determinations. Its two findings, TPF-2030-001 and TPF-2030-002, stand, and their POA&M items stay open.

The hands-on test covers paths TP-01 to TP-08 against the running production environment, and the external perimeter that PT-2029-02 never tested. The ISSM sends the AO the rules of engagement and window by 2030-06-14. The test report reaches the AO by 2030-07-17, and each Critical or High finding is closed or accepted by 2030-07-31.

POAM-2030-001 stays open with those three dates as milestones. If the report cannot reach the AO by 2030-07-17, the ISSM sends the request under C13 that day.

## 5. ACC-2028-006

ACC-2028-006, the acceptance of the undisclosed training corpora, expired on 2030-03-31. The ML Team lead's request for a second extension reached the AO on 2030-03-25, six days before expiry. The AO did not decide it, so the exposure held no acceptance from 2030-04-01.

The AO grants the second extension from 2030-05-31 to 2030-12-18, rated Low at 2 by 3. It covers only test use and Certification to Field work, while no AI use case is in operational use.

The AO notes that the first compensating measure is weaker than it reads. It relies on injection and jailbreak testing, and five such findings are past due under POAM-2030-013 to POAM-2030-017. The other two measures, human review and the API data limits, still hold.

The acceptance is decided again before any use case enters operational use. The ML Team asks the provider for a corpus attestation each quarter and records the answer at each re-review. POAM-2030-031, which holds the unaccepted exposure, closes on this decision.

## 6. ACC-2029-001 and ACC-2029-002

Both requests have waited on the AO since 2029-05-21. That delay of more than a year was this office's, and the program kept both production workloads at zero replicas meanwhile.

**ACC-2029-001, the mission-planning agent, is refused for now.** Its own entry makes the deterministic route check a condition, and that check is not built. JBF-2029-002 drew a route that left the approved area, and INJF-2029-002 is open. CCSD row 6 sits in the flight safety and keys tier.

The ML Team may resubmit the request once the route check is built and POAM-2030-014 and POAM-2030-016 are closed. The agent stays at zero replicas in production until the AO accepts it.

**ACC-2029-002, the coding agent, is accepted for development and test use only.** It is rated Moderate at 2 by 4 in the mission data tier, which needs the AO's acceptance. Its compensating measures hold, and no agent push merges without a person's approval.

The acceptance expires on 2030-12-18 or at the ATO decision, whichever comes first. The production workload stays at zero replicas until POAM-2030-017 closes and the agent check fails a requested acceptance, under POAM-2030-029.

## 7. Condition C2

Condition C2 closed on 2029-02-28, resting on the closure of POAM-2028-002 that day. That closure recorded the GitLab and Artifactory backups as in place, and the backup baseline shows they were not. The program found the conflict and reopened the item on 2030-04-15.

The AO reopens C2 with effect from 2030-04-15, the day the item reopened. C2 was due before the package was submitted, and the package went without it. The AO does not treat that as a breach by the program, because the program found and reported the false closure itself.

C2 is now due 2030-07-31, in the addendum. It is met by each root's state copy in US Gov Arizona and a recorded rebuild of a spoke there. POAM-2028-002's fourth milestone moves from 2030-10-31 to 2030-07-31 to match.

If the program cannot meet 2030-07-31, the ISSM sends the AO the reason and a date by 2030-06-14. The ISSM also files by 2030-06-14 how the 2029 closure was verified against a baseline that contradicted it.

## 8. The 13 Items Completing After 2030-08-31

These 13 items complete after the interim authorization ends: POAM-2028-002, POAM-2029-001, POAM-2029-002, POAM-2030-002, POAM-2030-005, POAM-2030-006, POAM-2030-013 to POAM-2030-017, POAM-2030-027, and POAM-2030-032.

| Items | Ruling |
|---|---|
| POAM-2028-002 | Its fourth milestone moves to 2030-07-31 under C2. Nothing else in the item may pass 2030-10-31 |
| POAM-2030-005 | Each of the 26 confirmations closes before its component carries production traffic. The addendum names any component to exclude |
| POAM-2030-006 | Carried as an ATO condition. Each of the 167 confirmations closes before its component carries production traffic |
| POAM-2030-002, POAM-2030-013 to POAM-2030-017 | Carried. No AI use case or agent enters operational use until its items close and its Certification to Field record exists |
| POAM-2029-001, POAM-2029-002, POAM-2030-027 | Carried. The compensating measures in each item hold while the dates run |
| POAM-2030-032 | Carried to 2030-09-30. It has passed five due dates, and no further move will be granted |

None of these blocks the ATO decision, except the parts the table names. An ATO would carry each one as an open weakness with its dates.

Each of the 13 is now watched as C8 watches its two items. Any slip goes to the AO in writing before the milestone's date, and no date moves without the AO's written decision. Condition C15 in the table below sets that term and its owners.

## 9. Matters Decided on 2030-05-06

The IATT-2028-EXT2 record gives the AO's late answer on package completeness, due 2030-04-22. It confirms POAM-2028-004's completion on the ISSM's request of 2030-02-12, and it approves CCSD revision 1.2.

This decision supersedes the confirmation of 2030-06-15 for POAM-2028-004. The item now completes on 2030-07-31 under ruling 3.

The AO also owes the program a correction about its own commitments. The decision of 2030-01-08 committed the AO to decide ACC-2028-001 and ACC-2028-002 by 2030-01-31, and the AO did not. Both stay expired, and POAM-2029-001 and POAM-2029-002 hold their weaknesses as the program already records.

## The Accuracy of the Record

Four records sent to the AO in 2030 were wrong when sent. They are the C8 report of 2030-03-26, the 2029 closure of POAM-2028-002, five closures citing reviews not on file, and the March and April summaries that the program has since redrafted.

The AO needs records that hold as sent. A summary sent to the AO is kept as sent, and a correction is filed beside it with its own date, as C5 now reads. The redrafted March and April summaries are restored as sent, with the corrections filed beside them.

The May summary was not on file when this decision was written. It falls due today, and it should name each ruling in this record.

## Conditions

| ID | Condition | Owner | Due |
|---|---|---|---|
| C2 | Put each root's state copy in US Gov Arizona and record a spoke rebuild there. File how the 2029 closure was verified, by 2030-06-14 | Platform Team | 2030-07-31 |
| C8 | Fund and close POAM-2028-004 and POAM-2028-005 by 2030-07-31. Dana Whitfield sends the named people and hours by 2030-06-14 | Security Team for POAM-2028-004, Platform Team for POAM-2028-005 | 2030-07-31 |
| C11 | Send the addendum holding the ten items in this record | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE | 2030-07-31 |
| C14 | Have an ISSO outside the work re-verify every POA&M closure since 2028-01-01 against its milestones and source records, and report each mismatch to the AO | Marcus Oyelaran, ISSM | 2030-07-15 |
| C15 | Report any slip of the 13 items in ruling 8 in writing before the milestone's date. No date moves without the AO's written decision | Each item's owner, through Marcus Oyelaran, ISSM | 2030-08-31 |
| C16 | Send the AO the rules of engagement and window for the hands-on penetration test, then its report | Marcus Oyelaran, ISSM, with the SCA, Colette Marchetti | 2030-06-14 for the rules, 2030-07-17 for the report |
| C17 | Restore the March and April 2030 summaries as sent, and file each correction beside them with its own date | Marcus Oyelaran, ISSM | 2030-06-14 |
| C18 | Tell the program manager and each team lead in writing that a second reporting breach ends the interim authorization to test | Marcus Oyelaran, ISSM | 2030-06-07 |

Conditions C4, C5, C12, and C13 stay as the IATT-2028-EXT2 record sets them.

## What the AO Commits To

The AO decides the ATO by 2030-08-30 on a complete addendum. The AO answers on the addendum's completeness within five working days, and decides the full Continuous Monitoring Plan within 15 working days of receiving it.

The AO decides each resubmitted agent acceptance within 15 working days. This office let three acceptances and one request wait for months, and it will not hold any decision past those terms again without telling the ISSM in writing why.
