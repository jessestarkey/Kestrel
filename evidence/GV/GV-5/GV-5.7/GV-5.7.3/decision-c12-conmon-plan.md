# Decision: The Full Continuous Monitoring Plan Under Condition C12

> **Notional system.** KESTREL is fictional. This record shows what the government AO's decision on a program's full Continuous Monitoring Plan holds.

| Field | Value |
|---|---|
| Decision by | The government AO |
| Prepared by | Renata Okafor, the AO's action officer (notional) |
| Matter | Condition C12 of IATT-2028-EXT2, and item 7 of the addendum under C11 |
| Package | The full plan, sent by Marcus Oyelaran, ISSM, on 2030-06-12, in `evidence/GV/GV-5/GV-5.7/GV-5.7.3/c12-conmon-plan-package.md` |
| Received | 2030-06-12, through eMASS (Notional) |
| Decision date | 2030-06-26, the ninth working day after receipt |
| Decision | Approved with changes and conditions |
| Version approved | 2.0, built from version 1.4 as this decision amends it |
| Effective date | 2030-07-01 |
| Plan in force until then | Version 1.0, as the plan page states |

## 1. The Decision

The government AO approves the full Continuous Monitoring Plan as version 2.0. Version 2.0 is version 1.4, with the changes this decision accepts and the amendments it sets.

Version 1.0 stays the plan in force through 2030-06-30. Version 2.0 takes effect on 2030-07-01, so the July 2030 monthly summary is the first one it governs.

Until the ISSM publishes version 2.0 on the plan page, this record states the plan in force. Where the page and this record differ, this record governs.

## 2. The Due Date of C12

C12 asked the program to send the full plan and to mark the plan page by 2030-06-14. The plan page was marked on 2030-06-10 and the package was sent on 2030-06-12, so the program met both steps on time.

The decision itself was the AO's to give, within 15 working days of receipt, as the decisions of 2030-05-06 and 2030-05-31 state. The AO gives it on the ninth working day, counting 2030-06-19 as a holiday.

The 2030-Q2 status report shows C12 as open past its date. The AO reads that as its own pending decision, not as a shortfall by the program, and records no breach of C12. C12 closes on 2030-06-26 with this decision, subject to the conditions in Section 6.

## 3. The Versions and the 2030 Paragraph

| Part | Decision | Note |
|---|---|---|
| Version 1.1, the yearly review in Section 5 | Accepted | CMR-2030-02 restates its paragraph |
| Version 1.2, the compliance status store | Accepted | Approval covers the procedure. It does not find that the store holds live results, as Section 5 explains |
| Version 1.3, the evidence completeness and quality review | Accepted | CRI-2030-014-F04 stays the program's to close on its own terms |
| Version 1.4, the review of proposed evidence-to-control mappings | Accepted with amendment A1 | See below |
| The 2030 Section 3 paragraph on filing each summary | Accepted as restated by CMR-2030-03 | It still cites C5 of IATT-2028-EXT, which EXT2 re-termed |

**Amendment A1.** Section 4 describes the compliance review assistant as reading each new evidence record now. The record shows it is not in use. `tools/ai/use-cases.yaml` marks AIUC-006 `in_use: false`, and `tools/evidence/mapping.yaml` holds no runs.

Version 2.0 states that the ISSOs tag evidence and read the completeness report by hand until the assistant enters use. The assistant's procedure applies only from the day AIUC-006 enters use with a Certification to Field record. That keeps the plan consistent with the AI term in the decision on ATO-2029.

## 4. The Proposed Changes

| Change | Section | Decision | Amendment or reason |
|---|---|---|---|
| CMR-2028-01 | 1 | Accepted | The Contingency Plan's Section 5 has the Platform Team run every restore test |
| CMR-2028-02 | 1 | Accepted | Matches the backup routing the program runs |
| CMR-2028-03 | 1 | Accepted | Gap OVG-2030-001 in `infra/backup/objective-validation.yaml` shows why the metric is needed |
| CMR-2028-04 | 1 | Accepted | Starts from Phase 2 at the DMZ and Phase 3 at the sites, as proposed |
| CMR-2028-05 | 1 | Accepted | As proposed |
| CMR-2028-06 | 2 | Accepted with amendment A2 | See below |
| CMR-2029-01 | 1 | Accepted | As proposed |
| CMR-2029-02 | 2 | Accepted with amendment A3 | See below. The part tying the date to IATT-2028-EXT is declined |
| CMR-2030-01 | 5 | Accepted with amendment A4 | See below |
| CMR-2030-02 | 5 | Accepted | As proposed |
| CMR-2030-03 | 3 | Accepted | Matches C5 as IATT-2028-EXT2 reads it |
| CMR-2030-04 | 3 | Accepted | Matches C4 as IATT-2028-EXT2 reads it |
| CMR-2030-05 | 1 | Added by the AO | See below |

No proposed change is declined in full, though one part of CMR-2029-02 is declined.

**Amendment A2 to CMR-2028-06.** Document Control still names SIP 0.18 and SCTM 0.49. The current records are SADD 1.0, SIP 1.4, and SCTM 0.103 on CCSD 1.2, which was rebased on 2030-06-29.

Version 2.0 records those versions and rechecks the assessment tiers against SCTM 0.103. It also confirms against CCSD 1.2 that rows 6, 8, 10, and 13 remain the rows Sections 2 and 3 name.

**Amendment A3 to CMR-2029-02.** Section 2 still says the first cycle starts after an ATO decision on 2029-06-30. The assessment calendar in `tools/compliance/assessments.yaml` opened the first three-year cycle on 2029-07-01, and the quarterly cycles have run since then.

Version 2.0 records 2029-07-01 as the first cycle's start, as the calendar already holds it. The cycle does not restart on a later ATO decision, so no control waits longer for its assessment. The proposal to record a date once the AO decides IATT-2028-EXT is declined, since that decision is superseded.

**Amendment A4 to CMR-2030-01.** The AO accepts that the full plan takes effect on this decision. The first six-monthly trend analysis is due 2030-12-31, six months from the effective date, and not from the decision date.

**Change CMR-2030-05, added by the AO.** The record in `evidence/GV/GV-5/GV-5.7/GV-5.7.3/c2-closure-verification.md` shows the source repository and artifact registry had no backup job for a year. The Phase 1 metric for missed or failed backup jobs could not see that, since a job that does not exist never fails.

Section 5 of the plan says a finding from an audit that shows a missing metric is a reason to revise it. Neither the 2029 nor the 2030 review proposed one.

Version 2.0 adds this Recovery metric, owned by the Platform Team, from 2030-07-01. It counts each Tier 1 system in the backup coverage baseline with no matching job, or with no restore test inside its window. The threshold is any.

## 5. What This Approval Does Not Find

The 2030 review states that every metric marked Phase 1 to Phase 3 reports. CRI-2030-014-F02 found that the ACAS results, the patch compliance exports, and the compliance status store's results are all marked Notional.

At least two metrics rest on those results. They are the critical and high vulnerabilities past their deadline, and the hosts not scanned in their window. The AO therefore approves the plan's design, and does not accept the review's statement that each metric reports. Condition K3 asks the program to show which ones do.

## 6. Conditions

| ID | Condition | Owner | Due |
|---|---|---|---|
| K1 | Publish version 2.0 on the plan page, holding the accepted changes and amendments A1 to A4 and CMR-2030-05. Update Document Control, the Approval section, and the opening note to this decision | Marcus Oyelaran, ISSM | 2030-07-10 |
| K2 | Record each decision in `tools/conmon/reviews.yaml` with its date. Correct the 2030 review's result, which says two changes follow when four are listed | Marcus Oyelaran, ISSM | 2030-07-10 |
| K3 | Send, with the addendum as item 7, each version 2.0 metric's standing. Name each metric whose producing tool has filed no live result, with the date it will report, tied to POAM-2030-023 where it applies | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE | 2030-07-31 |

The miscount under K2 is a clerical error in a review record. The package itself counts the twelve changes correctly, and no decision here rests on the miscount, so the AO does not treat it as an inaccurate report.

## 7. What Follows

The addendum under C11 carries this decision as item 7, and carries version 2.0 as the plan in force. The next yearly review of the plan falls due on or before 2031-06-10.

A later change to version 2.0 goes to the AO under the plan's Periodic Review and Revision, and nothing changes until the AO approves it. The AO decides each such change within 15 working days of receipt.
