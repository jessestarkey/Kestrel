# Internal Audit IA-2030-01: Follow-Up Verification of Findings 01, 02, and 03

> **Notional system.** KESTREL is fictional. This record shows what an internal review office's follow-up verification of a program's audit findings holds.

| Field | Value |
|---|---|
| Activities | CO-3.1.3, with the engagement CO-3.1.2 ran |
| Engagement | IA-2030-01, Policy Lifecycle Compliance, report revision 1.1 of 2030-04-28 |
| Verification date | 2030-06-30, on the demo clock |
| Records read | The program's records in the repository as they stood on 2030-06-30 |
| Verified by | Margit Szalai, chief of the internal review office and lead auditor for this follow-up (notional) |
| Sent to | Dana Whitfield, program manager, and Harriet Ndiaye, head of internal review (notional) |
| Copies | Marcus Oyelaran, ISSM, Ruth Castellanos, chief engineer, and Jordan Ellery, PMO ISSE |
| Findings verified | IA-2030-01-01, High, IA-2030-01-02, Moderate, and IA-2030-01-03, Moderate |
| Overall result | None of the three findings is resolved. Two are partly resolved, and the High finding stays open pending the AO's decision |

## 1. Basis and Timing

The report set corrective action due dates of 2030-06-15 for IA-2030-01-02 and IA-2030-01-03, and 2030-06-30 for IA-2030-01-01. The office did not verify the two Moderate findings on 2030-06-15. It verified all three together on 2030-06-30, reading every record through that date.

The charter's Section 10 has the office verify within 30 days of the program reporting a finding closed. The program has not reported any of the three closed. POAM-2030-018, POAM-2030-019, and POAM-2030-020 are all Ongoing in `tools/poam/poam.yaml`. This verification therefore measures each finding at its due date. It does not close a finding, and the office will verify again once the program reports closure.

The office applied each closure test in Section 7 of the report. It counted only new records made after the management responses of 2030-05-14, as the charter requires, and an updated document alone closed nothing.

## 2. Results

| Finding | Rating | Due | Result | POA&M item | Program completion date |
|---|---|---|---|---|---|
| IA-2030-01-01 | High | 2030-06-30 | Open | POAM-2030-018 | 2030-07-31 |
| IA-2030-01-02 | Moderate | 2030-06-15 | Partly resolved | POAM-2030-019 | 2030-08-31 |
| IA-2030-01-03 | Moderate | 2030-06-15 | Partly resolved | POAM-2030-020 | 2030-07-31 |

Each finding passed its due date unverified, so each stays on its POA&M item under the charter's Section 10, and each rating stands.

## 3. IA-2030-01-01, High: The ConMon Plan Revised Without the AO's Approval

**Result: Open, on 2030-06-30.**

**Closure test.** An AO decision of the current ConMon version, and each later revision traced to an AO decision.

**What the program did.** The program met the two interim steps ahead of their 2030-06-14 date.

- On 2030-06-10 the ISSM added a statement to the plan page that version 1.0 is in force and versions 1.1 to 1.4 are proposed (`tools/github/wiki/Continuous-Monitoring-Plan.md`).
- On 2030-06-12 the ISSM sent the full plan to the AO under condition C12. The package held versions 1.1 to 1.4, the 2030 Section 3 paragraph, the eight proposed changes, and four new ones (`evidence/GV-5.7.3/c12-conmon-plan-package.md`).
- The 2030 annual review of 2030-06-10 has its own record in `evidence/CO-2.1.2/2030.md`.

**Why it stays open.** No AO decision on any version after 1.0 is on file as of 2030-06-30. The page's Approval field still names only the 2027 interim approval. The AO's decision is owed within 15 working days of receipt, so it is not yet late.

The management response committed the policy check change by 2030-06-30. On 2030-06-27 the program moved that milestone to 2030-07-31, as the rebaseline on POAM-2030-018 records. The stated reason is sound, since the check would fail before the AO decides. The office still records that a committed date moved.

**Record conflict.** The C12 record says the page's version history was left unchanged on 2030-06-10. The page shows a 1.4.1 row dated 2030-06-10, which says the text did not change. That same row cites the sending of 2030-06-12, two days after its own date. The office does not treat the plan-in-force statement as an unapproved revision, since the report asked for it. The program should state when the 1.4.1 row was written, and correct whichever record is wrong.

**Confirmation of AO receipt.** The report's Section 7 asked the office to confirm in writing that the AO received this finding. The AO's decision on PKG-2030-01 cites the finding and its transmittal (`evidence/GV-5.7.2/decision-ato-pkg-2030-01.md`). The AO's decision on IATT-2028-EXT2 sets C12 against it (`evidence/GV-5.7.4/decision-iatt-2028-ext2.md`). The office confirms by this record that the AO received IA-2030-01-01, sent 2030-05-02.

**What closes it.** The AO's dated decision on the full plan, the page moved to the version that decision approves, and the extended policy check in place. The office will verify within 30 days of the program reporting closure.

## 4. IA-2030-01-02, Moderate: Versions and Changes With No Recorded Approval

**Result: Partly resolved, on 2030-06-30.**

**Closure test.** The four versions and the four 2030 changes traced to version rows and dated decisions, and every standard version dated from 2030-05-01 traced to its decision.

**What is resolved.**

- **The four versions.** CCB-2027-204 of 2030-06-11 approves ASP 1.25.1, KMP 1.12, AMP 2.24, and CP 1.5 after the fact, with decision Approved. Each page carries a correction row citing it (ASP 1.27.1, KMP 1.12.1, AMP 2.24.1, CP 1.6.1).
- **The three mismatched decisions.** CMP row 1.18.1, AI/ML Governance Charter row 0.16.1, and SCRM row 1.3.1 now name the decisions each version holds, under CCB-2027-204.
- **The monthly reconciliation.** The ISSM ran the first reconciliation on 2030-06-15, as the response committed (`evidence/GV-1.5.3/reconciliation-2030-06.md`). The chief engineer read it with the June log review on 2030-06-29 (`evidence/GV-1.5.3/2030-06.md`).
- **Other versions from 2030-05-01.** CMP 1.18 traces to CCB-2027-203, which is Approved. The 2030-06 history rows now cite their decision or their review.

**What is not resolved.**

- **The four 2030 changes are recorded, not approved.** ASP 1.27, CP 1.6, VPMP 1.10, and POA&M procedure 1.3 each cite CCB-2027-202 of 2030-05-12. That entry's decision reads Recorded, and its rationale says it records the changes rather than approves them. The decision log says it holds what the board approved, rejected, or escalated. CCB-2027-204 shows the board can approve a change after the fact, as it did for the older versions. Each of these four documents names the board as its approver in `tools/policy/framework.yaml`. Criterion C3 is therefore not met for them.
- **CP 1.5's moved gap dates.** CCB-2027-204 says CP 1.5's moved dates stand only as CP 1.6 set them. CP 1.6 rests on the Recorded entry, so no approval yet covers those dates.
- **The reconciliation overstates.** The reconciliation of 2030-06-15 read only the seven pages from 2029. It did not read the four 2030 changes, yet it states that every plan page shows a version a decision approved.
- **The check.** The policy check does not yet compare version rows with the decision log. The program set that for 2030-08-31.

**What closes it.** A board decision that approves, amends, or rejects each of the four 2030 changes, with each page's row citing it. The office asks for that decision by 2030-07-31, with the July reconciliation, and for the extended check by 2030-08-31. The office will sample every standard version dated from 2030-05-01 again when the program reports closure.

## 5. IA-2030-01-03, Moderate: No-Change Reviews

**Result: Partly resolved, on 2030-06-30.**

**Closure test.** Six history rows, three review records, and each review from 2030-05-01 to 2030-07-31 showing both.

**What is resolved.**

- **The six history rows.** Each of the six pages carries a row added on 2030-06-11 under CCB-2027-204. The two Privacy reviews and the 2029 System Security Policy review take rows dated to their reviews, from their cycle records. The Rules of Behavior, Media Protection Procedures, and DMP rows state that no record shows the review.
- **The Rules of Behavior.** The ISSM redid the review on 2030-06-24, with a record in `evidence/GV-2.1.2/reviews-2030-06.md` and `evidence/GV-2.3.1/2030.md`.
- **Reviews in the sample window so far.** The office read every review held from 2030-05-01 to 2030-06-30. The table shows each.

| Document | Review | History row | Review record | Result |
|---|---|---|---|---|
| System Security Policy | 2030-05-06 | 1.0.2, added 2030-06-11 | `evidence/GV-2.1.2/2030.md` | Row added 36 days after the review |
| VPMP | 2030-05-08 | 1.10 of 2030-05-12 | `evidence/GV-2.1.2/2030.md` | Both shown |
| Continuous Monitoring Plan | 2030-06-10 | 1.4.1 | `evidence/CO-2.1.2/2030.md` | Both shown, with the conflict in Section 3 |
| Governance Program Charter | 2030-06-17 | 0.10.1 | `evidence/GV-2.1.2/reviews-2030-06.md` | Both shown |
| System Security Policy | 2030-06-23 | 1.0.3 | `evidence/GV-2.1.2/reviews-2030-06.md` | Both shown |
| Rules of Behavior | 2030-06-24 | 1.0 of 2030-06-24 | `evidence/GV-2.1.2/reviews-2030-06.md` | Both shown |
| Training Procedures | 2030-06-24 | 1.3.1 | `evidence/GV-2.3.1/2030.md` | Both shown |
| HSM Security World Ceremony | 2030-06-26 | 1.0.1 | `evidence/GV-2.1.2/reviews-2030-06.md` | Both shown |
| Break-Glass Account Retrieval | 2030-06-26 | 1.0.1 | `evidence/GV-2.1.2/reviews-2030-06.md` | Both shown |

From 2030-06-10, each review added its row on the day of the review, and the office counts that as changed practice. The May System Security Policy review did not show it, since its row came only with the after-the-fact work.

**What is not resolved.**

- **Two reviews still owed.** The Media Protection Procedures and DMP reviews have not been redone. The program set both for 2030-07-31.
- **The check.** The policy check still accepts a `review_due` entry in place of a history row, in the `review` function of `tools/policy/check.py`. The program set the change for 2030-07-31.
- **The window.** The closure test runs to 2030-07-31, so the finding cannot close before that date in any case.
- **Review notices.** The report's Section 6 said the office would ask for the ISSM's 30-day review notices. No notice record is on file for any review above, so the office now asks the ISSM to furnish them.

**Observation.** The Rules of Behavior history holds three rows all numbered 1.0, dated 2028-06-30, 2030-06-11, and 2030-06-24. The program keeps the number so that signatures stand. A row number that repeats cannot name one row on its own, so the office suggests a suffix such as 1.0.1 for review rows.

**What closes it.** The Media and DMP reviews redone with records and rows, the check changed, the 30-day notices furnished, and every review to 2030-07-31 showing both a row and a record. The office will verify within 30 days of the program reporting closure.

## 6. Requests to the Program

| No. | Request | Owner | Due |
|---|---|---|---|
| R1 | Report the AO's decision on the full ConMon plan, and move the page to the approved version | Marcus Oyelaran, ISSM | 2030-07-31 |
| R2 | State when the ConMon 1.4.1 row was written, and correct the record that is wrong | Marcus Oyelaran, ISSM | 2030-07-31 |
| R3 | Take the four 2030 changes under CCB-2027-202 to the board for a decision, with rows citing it | Ruth Castellanos, chief engineer | 2030-07-31 |
| R4 | Include the four 2030 changes in the July reconciliation | Marcus Oyelaran, ISSM | 2030-07-31 |
| R5 | Furnish the 30-day review notices for each review from 2030-05-01 | Marcus Oyelaran, ISSM | 2030-07-15 |

## 7. Findings Not Verified Here

IA-2030-01-04 is due 2030-07-31 and IA-2030-01-05 is due 2030-08-31. The office will verify each after the program reports it closed. One record bears on IA-2030-01-05 and is noted here only so it is not lost. The System Security Policy row 1.0.3 names the added triggers as an assessment finding and a significant change. The review record of the same work names a serious incident and an assessment finding.

## Approval

Issued by Margit Szalai, chief of the internal review office and lead auditor for this follow-up (notional), on 2030-06-30.
