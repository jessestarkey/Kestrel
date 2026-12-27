# Internal Review Office Follow-Up, August 2030: IA-2030-01-01 and Compliance Program Plan Section 4

> **Notional system.** KESTREL is fictional. This record shows what an internal review office's follow-up of an open audit finding, and its decision on a plan section it approves, hold.

| Field | Value |
|---|---|
| Activities | CO-3.1.3, for IA-2030-01-01, and CO-3.1.1, for the Compliance Program Plan's Section 4 |
| Date | 2030-08-27, on the demo clock |
| Records read | The program's records in the repository dated on or before 2030-08-26 |
| Verified by | Margit Szalai, chief of the internal review office (notional) |
| Section 4 decided by | Harriet Ndiaye, head of internal review (notional), on the office's recommendation |
| Sent to | Dana Whitfield, program manager |
| Copies | Marcus Oyelaran, ISSM, Jordan Ellery, PMO ISSE, Ruth Castellanos, chief engineer, and Tomás Herrera, ISSO |
| Results | IA-2030-01-01 is partly resolved, stays open, and moves from High to Low. Section 4 is approved with five changes |

## Part 1. IA-2030-01-01: The ConMon Plan Revised Without the AO's Approval

**Result: Partly resolved, and open, on 2030-08-27.**

### Basis

The June follow-up of 2030-06-30 left this finding open and set three conditions for closure (`evidence/CO-3.1.3/delivery-ia-2030-01-followup.md`). These were the AO's dated decision on the full plan, the page moved to the approved version, and the extended policy check in place. It also asked, as R2, when the ConMon 1.4.1 row was written.

The program has not reported the finding closed, and POAM-2030-018 reads Delayed in `tools/poam/poam.yaml`. The office therefore measures the finding against its closure test on the records as they stand, and closes nothing.

### What the Records Show

| Closure condition | Result | Record |
|---|---|---|
| The AO's dated decision on the full plan | Met. The government AO approved version 2.0 on 2030-06-26, in force from 2030-07-01 | `evidence/GV-5.7.3/decision-c12-conmon-plan.md` |
| The page moved to the approved version | Met. The page shows version 2.0 from 2030-07-08, and CCB-2027-206 records it | `tools/github/wiki/Continuous-Monitoring-Plan.md` |
| Each later revision traced to an AO decision on or before it | Met. Version 2.0 is the only revision after 1.0, and it follows the AO's decision | The same page, Version History |
| The extended policy check in place | Not met. The milestone moved from 2030-07-31 to 2030-09-15 on 2030-07-29 | `tools/poam/poam.yaml`, POAM-2030-018 |
| R2, the date of the 1.4.1 row | Not met. No answer was on file by its 2030-07-31 date | `evidence/CO-3.1.3/followup-response-ia-2030-01.md` |

The weakness the report named is now resolved in substance. Version 2.0 is approved, in force, and shown as such, so no one following the page follows a procedure the AO has not accepted.

The check change has now moved twice, from 2030-06-30 to 2030-07-31 and then to 2030-09-15. The second reason given is that the Security Team spent July on the addendum and the C14 re-verification. The office records that a committed date moved again, while noting the ISSM reported the slip to the AO on 2030-07-29.

The 1.4.1 row still dates itself 2030-06-10 while citing a sending of 2030-06-12. The program said it would read the platform's page history and answer by 2030-07-31, and no answer is on file.

### Rating

The office moves the finding from High to Low on 2030-08-27. A High finding under the charter's Section 6 leaves an authorization process running on an unapproved procedure, and that is no longer so. What remains is a check that prevents a repeat and one inconsistent record, which is the charter's Low.

The High finding reached the government AO on 2030-05-02, so the office asks the program manager to tell the AO of this change in rating with the next monthly summary.

### What Closes It

| No. | What remains | Owner | Due |
|---|---|---|---|
| 1 | The policy check fails a current version of an AO-reserved document that cites no AO decision of that version, with a test that shows it | Jordan Ellery, PMO ISSE, with the Security Team | 2030-09-15 |
| 2 | R2 answered from the page history, with the wrong record corrected | Marcus Oyelaran, ISSM | 2030-09-15 |

The office verifies again within 30 days of the program reporting closure. It will then read the check against a broken copy and sample every AO-reserved page for a version that cites its decision.

## Part 2. Compliance Program Plan Section 4: Internal Audit Program

**Decision: Approved with changes, on 2030-08-27.**

### The Request

The PMO ISSE sent Section 4 of the Compliance Program Plan, version 0.2.1, to the head of internal review on 2030-08-03 (`evidence/GV-2.1.4/compliance-program-plan-approvals-2030-08.md`). The plan names the head of internal review as Section 4's approving authority. Version 0.2.2 of 2030-08-14 changed no text in Section 4 (`tools/github/wiki/Compliance-Program-Plan.md`).

### The Review

The office read Section 4 against the internal audit charter, version 1.0 of 2030-02-12 (`evidence/CO-3.1.1/delivery-internal-audit-charter.md`). It also read it against how the office has run IA-2030-01 and IA-2030-02. Section 4 is sound on the points that matter most.

- It places the office outside the program manager's reporting line, as the charter's Section 2 does.
- It lets the office examine any KESTREL process and record.
- It tracks each finding until the office verifies it on new records, and sends a finding past due to the POA&M.
- It sends a High finding to the government AO within 5 business days.

Five passages differ from the charter the head of internal review approved, and each needs a change before the two can stand together.

### The Changes Required

| No. | Passage | Change |
|---|---|---|
| S4-1 | What it audits | Replace the list of plans and charters with the charter's Section 4 scope. That scope adds the System Security Policy, the procedures, the runbooks, and the documents outside the register, including this plan itself, with the records each should produce |
| S4-2 | The schedule, first sentence | Apply the two-year rule to every governing document in the charter's Section 4, not only to every governing plan |
| S4-3 | The schedule, second sentence | Order engagements by the charter's Section 7 score of likelihood and impact. Name the remediation ranking and the ConMon cadence as two of its four inputs, not as the order itself |
| S4-4 | Findings | State the charter's sequence of a draft, a management response within 15 business days of the draft, and a final report. Name the four finding types, and state that an interview never decides a finding alone |
| S4-5 | Review of the charter | Name the charter by version, its approver, and its annual review date. Add the 30-day review after a change to the office's mandate, KESTREL's organization, or its authorization framework |

S4-4 also answers a conflict the office found in its own practice. The charter attaches responses to the final report, while both engagements so far issued the final report before responses were due. The office will propose the matching change to the charter at its review on or before 2031-02-12.

### Terms of the Approval

| Term | Value |
|---|---|
| Approved | Section 4 of version 0.2.2, with changes S4-1 to S4-5 |
| Effective | 2030-08-27. Where the present text and the charter differ before the changes land, the charter governs |
| Changes due | 2030-09-30, in a new plan version with a history row citing this decision |
| Confirmation | The head of internal review confirms within 10 business days of receipt that the new text carries the five changes |
| If the changes are not made | The approval lapses on 2030-10-01, and Section 4 returns to Pending |
| Approval table entry | Approved 2030-08-27, with changes, by the head of internal review |

## Approval

| Role | Name | Date |
|---|---|---|
| Head of internal review, deciding Section 4 | Harriet Ndiaye (notional) | 2030-08-27 |
| Chief of the internal review office, verifying IA-2030-01-01 and recommending on Section 4 | Margit Szalai (notional) | 2030-08-27 |
