# Internal Audit Report IA-2030-01: Policy Lifecycle Compliance

> **Notional system.** KESTREL is fictional. This record shows what an internal audit report on a program's own policy review, approval, and publication practice holds.

| Field | Value |
|---|---|
| Activities | CO-3.1.2: Audit Schedule/Cadence and Execution, with the finding dispositions CO-3.1.3 tracks |
| Engagement | IA-2030-01 |
| Report date | 2030-04-28, on the demo clock |
| Notice | 2030-02-26 |
| Fieldwork | 2030-03-02 to 2030-04-10 |
| Draft report to the program manager | 2030-04-17 |
| Lead auditor | Owen Takahashi (notional) |
| Office chief | Margit Szalai (notional) |
| Issued to | Dana Whitfield, program manager, and Harriet Ndiaye, head of internal review (notional) |
| Copies | Marcus Oyelaran, ISSM, Jordan Ellery, PMO ISSE, Ruth Castellanos, chief engineer, and each owning team lead |
| Management responses due | 2030-05-15 |
| Overall result | The lifecycle is defined well, but practice diverges from it in five places. One finding is High, three are Moderate, and one is Low |
| Revision | 1.1, after re-checking the program's records dated 2030-01-08 to 2030-04-28, as Section 8 records |

## 1. Objective and Scope

The engagement asked one question of the program's records. It asked whether KESTREL reviews, approves, publishes, and versions its governing documents as its own procedure says. The procedure is the Governance Program Charter's Section 1, carried in `tools/policy/framework.yaml` under GV-2.1.1 to GV-2.1.4.

The engagement did not assess any control's implementation or effectiveness, which belongs to the SCA. It did not test the content of any plan for technical correctness.

## 2. Criteria

| Ref | Criterion | Source |
|---|---|---|
| C1 | Every document is reviewed within 365 days of its current version's date | Governance Program Charter, Section 1, Review and approval |
| C2 | A review that changes nothing still adds a row to the version history, so the page's date shows the review | Charter Section 1, and the `lifecycle.review` block of `tools/policy/framework.yaml` |
| C3 | The authority the tier names approves each new version before it takes effect. The AO approves the ConMon plan and the rules of behavior | Charter Section 1, and `approved_by_ao` in `tools/policy/framework.yaml` |
| C4 | Every page carries its version, date, and approving authority, and a version history whose last row matches them | Charter Section 1, Publication |
| C5 | Procedures are the runbooks beneath each standard, approved by the ISSM, and every document has an owner named in the document register | Charter Section 1, tier table and Drafting |
| C6 | Nothing in the ConMon plan changes until the AO approves the change | `tools/conmon/reviews.yaml`, and the plan's own interim plan note |

## 3. Method and Samples

The office drew every sample from the program's own records in the repository. No owner prepared a list for the audit. Populations hold records in place by the fieldwork end of 2030-04-10. Evidence of corrective action dated by 2030-04-28 is noted where it bears on a finding.

| Sample | Population | Rule | Items tested |
|---|---|---|---|
| S1 | The 20 documents in the register in `tools/policy/framework.yaml` | All | 20 |
| S2 | The current version of each standard and charter with a wiki page, plus the one annual review revision found among them | All, excluding the System Security Policy, the Privacy charter, Media Protection Procedures, the DMP, and the Rules of Behavior, which had no new version in the period | 14 |
| S3 | Each no-change review named in the register or in a GV-2.1.2 cycle record | All | 6 |
| S4 | Wiki pages under `tools/github/wiki/` that carry their own version and approval but are absent from the register | All governing procedures and plans among them | 9 |

For S2 the office traced each version row to an entry in `tools/github/wiki/Configuration-Control-Board-Decision-Log.md` or another approval record. For S3 it read each page's version history and searched `evidence/` for a review record. The office also held walkthroughs with the ISSM and the PMO ISSE on 2030-03-18 and with the Data Team lead on 2030-03-25. Those accounts are notional, and no condition below rests on them.

## 4. Results by Sample

**S1, review currency.** Nineteen of the 20 registered documents were inside their review date at the cutoff and at fieldwork. The logging procedures have no page and no date, so their review cannot be measured, as finding IA-2030-01-04 records. The earliest next review is the System Security Policy's, due 2030-05-08. Five documents stay inside the date only through a `review_due` entry in the register. Finding IA-2030-01-03 covers those five documents and their reviews.

**S2, approval of the current version.**

| Version | Date | Approval record | Result |
|---|---|---|---|
| VPMP 1.9 | 2029-05-22 | CCB-2027-183, 2029-05-22 | Traced |
| AISP 1.13 | 2029-06-22 | CCB-2027-185 and CCB-2027-186, 2029-06-22 | Traced |
| Governance Program Charter 0.10 | 2029-06-22 | CCB-2027-188, which approves GV-2.1.6, 2029-06-22 | Traced |
| ASP 1.26 | 2029-09-24 | CCB-2027-189, 2029-09-24 | Traced |
| IRP 1.15 | 2029-10-22 | CCB-2027-190, 2029-10-22 | Traced |
| Risk Management Program Charter 0.18 | 2029-12-31 | CCB-2027-192, 2029-12-31 | Traced |
| CMP 1.17 | 2029-12-31 | CCB-2027-189 of 2029-09-24, CCB-2027-191 of 2029-12-28, and CCB-2027-192 of 2029-12-31 each approve "CMP 1.17" | Irregular |
| AI/ML Governance Charter 0.16 | 2029-10-22 | CCB-2027-189 approves 0.16 on 2029-09-24, 28 days before the version's date | Irregular |
| SCRM 1.3 | 2029-10-16 | CCB-2027-195, recorded after the fact on 2029-12-31, with no date for the board's decision | Irregular |
| ASP 1.25.1 | 2029-07-12 | None found | No record |
| KMP 1.12 | 2029-10-31 | None found | No record |
| AMP 2.24 | 2029-12-28 | None found | No record |
| CP 1.5 | 2029-12-31 | None found | No record |
| ConMon 1.4 | 2029-06-22 | CCB-2027-188, the board rather than the AO | Wrong authority |

Six of the 14 versions traced cleanly, and findings IA-2030-01-01 and IA-2030-01-02 cover the other eight.

**S3, no-change reviews.** None of the six reviews added a history row, and three have no review record of their own. Finding IA-2030-01-03 covers all six.

**S4, documents outside the register.** Nine governing pages carry their own version and approval but sit outside the register. Four of them show no review in more than a year, and finding IA-2030-01-04 covers them.

## 5. Findings

### IA-2030-01-01: The ConMon plan was revised four times without the AO's approval

| Field | Value |
|---|---|
| Type | Approval finding |
| Rating | High |
| Owner | Marcus Oyelaran, ISSM |
| Corrective action due | 2030-06-30 |

**Criteria.** C3 and C6. The plan's own note says the AO approves the full plan in Phase 2, which ended on 2028-12-31.

**Condition.** The AO approved version 1.0 as the interim plan on 2027-11-27, recorded in CCB-2027-049. The page then shows versions 1.1 of 2028-07-18, 1.2 of 2028-09-29, 1.3 of 2029-02-17, and 1.4 of 2029-06-22 (`tools/github/wiki/Continuous-Monitoring-Plan.md`). Versions 1.2 to 1.4 added three procedures to Section 4. The board approved those three versions in CCB-2027-141, CCB-2027-167, and CCB-2027-188. The office found no AO decision on any version after 1.0.

After 2030-01-08 the page also gained a Section 3 paragraph, Filing the monthly summary, with no new version row. The paragraph carries out condition C5 of the AO's decision on IATT-2028-EXT (`evidence/GV-5.7.4/decision-iatt-2028-ext.md`). The AO therefore directed the practice, but no AO decision approves the plan text. On 2030-04-15, after fieldwork ended, the plan went to the AO in package PKG-2030-01 (`tools/authorization/package.yaml`, `tools/conmon/reviews.yaml`). The office has not confirmed which version and which proposed changes the package carries. The record shows no AO decision on the plan by 2030-04-28.

The 2029 annual review states that the AO has not approved the full plan and the interim plan stays in force (`evidence/CO-2.1.2/2029.md`). It also states that eight proposed changes, CMR-2028-01 to CMR-2028-06 and CMR-2029-01 and CMR-2029-02, still await the AO. Six of them have waited for a decision since 2028-07-17. The page's Approval section still records only the 2027 interim approval.

**Cause.** ConMon revisions went to the board inside batch decisions with board-approved standards. No step in the procedure sends a ConMon revision to the AO. The policy check tests only that the Approved By field names the AO, and the 2027 interim entry still passes that test (`tools/policy/check.py`, rule 7).

**Effect.** The published plan and the plan in force differ, and the page does not say so. Staff following Section 4 follow procedures the AO has not accepted. Any assessor or AO reader of the page sees version 1.4 with an approval that covers only 1.0. The ConMon plan is the basis of ongoing authorization, so this ambiguity reaches the authorization itself.

**Recommendation.** Send the full plan, with versions 1.1 to 1.4, the 2030 Section 3 paragraph, and the eight proposed changes, to the government AO for decision. The submission of 2030-04-15 meets this step if it carries all of them. Until the AO decides, mark on the page which version is in force. Send every later ConMon revision to the AO before it takes effect. Extend the policy check so an AO-reserved document's current version must cite an AO decision of that version.

**Management response required.** The program office must state which version and which proposed changes PKG-2030-01 carried, and what remains to send the AO. It must state how the page will show the version in force until the AO decides. It must state whether the check will change, and who changes it.

**Verification of closure.** The office will read the AO's decision record and the page's Approval section. It will confirm the page's current version is the one the AO approved, or is marked as proposed. It will trace any ConMon revision dated after the response to an AO decision dated on or before that revision. The office verifies within 30 days of the program reporting closure.

### IA-2030-01-02: Standard versions and content changes are in force with no recorded approval

| Field | Value |
|---|---|
| Type | Approval finding |
| Rating | Moderate |
| Owner | Ruth Castellanos, chief engineer, as board chair, with each document's owner |
| Corrective action due | 2030-06-15 |

**Criteria.** C3 and C4.

**Condition.** Four versions in S2 have no approval record. These are ASP 1.25.1 of 2029-07-12, KMP 1.12 of 2029-10-31, AMP 2.24 of 2029-12-28, and CP 1.5 of 2029-12-31. The KMP's review record states that its change "goes to the Configuration Control Board with the plan's version row" (`evidence/DA-3.2.2/2029.md`). No board entry for that change follows it in the decision log. CP 1.5 moved the open strategy and retention gaps' due dates, which is a substantive change.

Three other versions have approval records that do not match their pages. Three decisions over 98 days each approve "CMP 1.17", while the CMP's history holds one 1.17 row dated 2029-12-31. CCB-2027-189 approved AI/ML Governance Charter 0.16 on 2029-09-24, but the charter dates 0.16 at 2029-10-22. CCB-2027-195 records SCRM 1.3 after the fact without the date the board decided, unlike CCB-2027-196 and CCB-2027-197, which state theirs.

Four more governed pages changed in substance between 2030-01-08 and 2030-04-28 with no new version row and no board decision.

- The CP's Section 1 now records backup coverage baseline 2.2 and restore tests run between 2030-01-30 and 2030-04-28.
- The ASP gained a waiver review rule, answering SAR-2030-010.
- The VPMP gained baseline window records, answering SAR-2030-006.
- The POA&M procedure's Section 2 now sets how the monthly summary is drafted and filed from 2030-01.

The only board entry in the period is CCB-2027-198 of 2030-01-09, which records the SIP re-baseline. Each page's Document Control table still shows its 2029 version and date. The AISP also gained two sections, but the records they cite are undated, so the office left them out.

**Cause.** No step links a version row to a decision. The history rows rarely cite a decision ID, and the policy check does not compare page versions with the decision log. The check also compares the last history row only with the Document Control date, so it passes when text changes and neither moves.

**Effect.** For four versions the record cannot show that the tier's authority approved them before they took effect. For CMP 1.17 the record cannot show which approved content the page held between 2029-09-24 and 2029-12-31. For the four pages changed in 2030, the published version number no longer identifies the text the board approved.

**Recommendation.** Take each of the four versions, and each of the four 2030 changes, to the board, or record the decision already made with its date. Give each approved change its own version number, and cite the decision ID in each history row. Have the ISSM reconcile page versions with the decision log each month until a check does it.

**Management response required.** The program office must state, for each of the four versions, whether an approval exists and where. It must state the same for each 2030 change, and how future version rows will name their decision. It must name the person who reconciles them each month and the date the reconciliation starts.

**Verification of closure.** The office will trace each of the four versions and each of the four 2030 changes to a version row and a dated decision. It will then trace every standard version dated from 2030-05-01 to the verification date to its decision. The finding closes only if every sampled version traces to a decision.

### IA-2030-01-03: No-change annual reviews leave no history row, and three have no review record

| Field | Value |
|---|---|
| Type | Practice finding |
| Rating | Moderate |
| Owner | Marcus Oyelaran, ISSM, with each document's owner |
| Corrective action due | 2030-06-15 |

**Criteria.** C1 and C2.

**Condition.** Six reviews found no change needed, and none of them added a history row.

| Document | Review date | Page date at fieldwork | Review record |
|---|---|---|---|
| Privacy Program Charter and Policy | 2028-09-27 | 2028-12-31, a later revision | `evidence/GV-2.1.2/2028.md`, which states that no row was added |
| System Security Policy | 2029-05-08 | 2028-05-12 | `evidence/GV-2.1.2/2029.md` |
| Rules of Behavior | 2029-06-27 | 2028-06-30 | None. Only a register comment and a list in `evidence/GV-2.1.6/2029.md` |
| Media Protection Procedures | 2029-07-16 | 2028-07-18 | None. `evidence/DA-1.8.1/2029.md` reviewed Section 1 on 2029-05-08 |
| Privacy Program Charter and Policy | 2029-09-25 | 2028-12-31 | Cited only in `evidence/CO-4.1.4/2029.md` |
| Data Management Plan | 2029-11-20 | 2028-11-24 | None. `evidence/DA-2.1.1/2029.md` reviewed only Section 5's label-to-key mapping that day |

The System Security Policy page has no version history at all. The register records each review in a comment and moves its `review_due` date forward. By contrast, ASP 1.25.1, SCRM 1.3, and Training Procedures 1.3 each added a row at their annual reviews, so the rule can be met.

**Cause.** The policy check accepts a `review_due` entry in the register in place of a history row (`tools/policy/check.py`, the `review` function). The 2029 cycle record covered only the document due on its own date. No record was opened for the documents that fell due later in 2029.

**Effect.** Five pages showed version dates 14 to 22 months old at fieldwork, with nothing on the page to show a review. The ground segment's printed copies carry the same dates as the pages. For the Rules of Behavior, the Media Protection Procedures, and the DMP, the office cannot confirm that a whole-document review took place. A register comment written by the program is not a review record.

**Recommendation.** Add a history row for each of the six reviews, dated to the review, or a correction row where the review cannot be shown. Redo the Rules of Behavior, Media, and DMP reviews if no contemporaneous record exists. Open a review record for every document review in a cycle. Change the check so a `review_due` entry requires a matching history row.

**Management response required.** The program office must state which of the three unrecorded reviews it can support with records made at the time. It must state how it will redo any it cannot support. It must also state the date on which the policy check changes.

**Verification of closure.** The office will read the six pages' histories and the three review records. It will then sample each review held from 2030-05-01 to 2030-07-31. These are expected to include the System Security Policy, the VPMP, the Governance Program Charter, the AISP, the ConMon plan, the Rules of Behavior, and the Media Protection Procedures. Each sampled review must show a history row and a review record.

### IA-2030-01-04: Governing documents outside the register escape the review cadence

| Field | Value |
|---|---|
| Type | Practice finding |
| Rating | Moderate |
| Owner | Marcus Oyelaran, ISSM, as approver of procedures, with Jordan Ellery, PMO ISSE, for the register |
| Corrective action due | 2030-07-31 |

**Criteria.** C1 and C5. The charter's tier table names "the break-glass retrieval runbook" as an example of a procedure.

**Condition.** Nine governing pages carry their own version and approval but are absent from the register. Four of them showed no review more than a year after their version at the cutoff of 2029-12-31.

| Document | Version | Age at 2029-12-31 | Review shown |
|---|---|---|---|
| HSM Security World Ceremony | 1.0, approved 2027-05-05 | 31 months | None |
| Break-Glass Account Retrieval | 1.0, approved 2028-01-21 | 23 months | None. Quarterly retrieval tests use it, as in `evidence/ID-4.6.5/2028-Q4.md`, but a test is not a document review |
| Risk Acceptance Process | 1.0 of 2028-03-27 | 21 months | None, though the page sets an annual review |
| Key Escrow and Recovery | 1.0, approved in CCB-2027-122 on 2028-07-18 | 17 months | None |
| Certificate Revocation | 1.0, "approved with the KMP", no date | Unknown | None |
| Risk Register procedure, POA&M procedure, Ongoing Authorization procedure, Compliance Program Plan | Each dated in 2029 or 2028-12-31 | Under 13 months | Not yet due |

The register also lists "The Security Team's logging procedures" as a separate procedure, approved by the ISSM, with no page. The DE-2.1.6 record shows these procedures are CMP Section 15, approved by the board in CCB-2027-068 (`evidence/DE-2.1.6/README.md`). The SCTM's AU-1 row still says the logging procedures "will carry it out" (`docs/05-sctm/index.md`).

**Cause.** The register was built from the policy map, which lists one set of documents per control family. Runbooks and procedures below each standard were never entered in it. The policy check reads only registered documents, so it sends no notice and reports no lapse for them.

**Effect.** Owners of these documents receive no 30-day notice, and no record shows a lapsed review. Two of the lapsed runbooks govern Tier 0 recovery and HSM key ceremonies, which protect the High-integrity rows. The logging entry points readers to a document that does not exist under that name.

**Recommendation.** Enter every governing document in the register, or in a procedure list under each standard that the check reads. Give each entry its owner, its approver, and its review date. Point the logging entry to CMP Section 15 and its approval. Review the five documents that show no review at all.

**Management response required.** The program office must state whether it will extend the register or add a procedure list. It must give a date for each of the five reviews. It must name who corrects the logging entry and the SCTM wording.

**Verification of closure.** The office will compare every governing page under `tools/github/wiki/` with the register. It will confirm that the policy check reads the added entries. It will read the five review records and their history rows.

### IA-2030-01-05: Some pages' approval records do not match the decisions behind them

| Field | Value |
|---|---|
| Type | Approval finding |
| Rating | Low |
| Owner | Jordan Ellery, PMO ISSE, with Marcus Oyelaran, ISSM |
| Corrective action due | 2030-08-31 |

**Criteria.** C1 and C4. The charter says a review trigger covers the System Security Policy and every standard the change touches.

**Condition.** Three pages show approval or review terms that differ from the records.

- The System Security Policy page lists four review triggers (`tools/github/wiki/System-Security-Policy.md`). The charter lists six and applies them to the policy. The register's `policy.review` value carries the same four triggers.
- The IRP's Approval section records only the board's interim approval of Sections 1, 2, 3, 6, and 8 on 2028-02-03. It says the full plan comes to the board in Phase 2 as version 2.0. No version 2.0 or full-plan decision exists, although the board has since approved later versions through 1.15, with content in Sections 4, 5, and 7.
- The Compliance Program Plan's Approval status reads Pending for all five sections, as of version 0.2 of 2028-12-31. Its registers are already in use, and its Section 4 is now given effect by the internal audit charter of 2030-02-12.

**Cause.** Approval sections and the policy page's review line are written by hand. No check compares them with the charter or the decision log.

**Effect.** A reader cannot tell from these pages which sections are approved or which triggers apply to the policy. The decision log still holds the approvals, so what is in force can be found.

**Recommendation.** Add the two missing triggers to the policy and the register. Rewrite the IRP's Approval section to state the board's decisions as they stand, or bring the full plan forward as version 2.0. Record each Compliance Program Plan section's approval as it is given, starting with Section 4.

**Management response required.** The program office must state the date of each correction. It must state whether the IRP will be re-approved as a full plan or its Approval section corrected.

**Verification of closure.** The office will read the three pages against the charter and the decision log.

## 6. Observations

These observations need no management response from the program office.

- **Untested steps.** The three coordination steps of drafting, the Confluence page restrictions, and the ground segment's printed copies are held outside the repository and marked notional. The office could not test them from the repository. IA-2032-01 will include a visit to one ground control station to compare printed copies with the pages.
- **Review notices.** The charter has the ISSM send each 30-day review notice to the owner. The office found no record of a notice, and it will ask for them when it verifies IA-2030-01-03.
- **Retirement.** No document has been retired, so the retirement procedure could not be tested.
- **Policy as code and gap analysis.** These belong to GV-2.1.5 and GV-2.1.6 and were not in this engagement's criteria. The 2029 gap analysis ran on its fallback, since AIUC-006 has no certified record (`evidence/GV-2.1.6/2029.md`).

## 7. Tracking Under CO-3.1.3

The program office opens one Jira record per finding under CO-3.1.3, with the owner and due date above. A finding not verified closed by its due date goes to the POA&M. The ISSM opens that POA&M item within 10 business days. The office closes a finding only after re-examining new records, never on an updated document alone.

| Finding | Rating | Owner | Due | Closure test |
|---|---|---|---|---|
| IA-2030-01-01 | High | ISSM | 2030-06-30 | AO decision of the current ConMon version, and each later revision traced to an AO decision |
| IA-2030-01-02 | Moderate | Chief engineer, with owners | 2030-06-15 | Four versions and four 2030 changes traced to version rows and dated decisions, and every version from 2030-05-01 traced |
| IA-2030-01-03 | Moderate | ISSM, with owners | 2030-06-15 | Six history rows, three review records, and each review from 2030-05-01 to 2030-07-31 showing both |
| IA-2030-01-04 | Moderate | ISSM, with PMO ISSE | 2030-07-31 | Register matches the wiki's governing pages, and five reviews recorded |
| IA-2030-01-05 | Low | PMO ISSE, with ISSM | 2030-08-31 | Three pages match the charter and the decision log |

IA-2030-01-01 is High, so the program manager sends it to the government AO within 5 business days of this report, by 2030-05-05. The office will then confirm in writing that the AO received it.

## 8. Revision Note, 1.1

The office re-checked each finding against the program's records dated 2030-01-08 to 2030-04-28. It counted only what was in place by 2030-04-10, or by 2030-04-28 for corrective action.

| Finding | Disposition | Note |
|---|---|---|
| IA-2030-01-01 | Kept, revised | Added the 2030 Section 3 paragraph and the submission in PKG-2030-01 on 2030-04-15. No AO decision on the plan is recorded, so the rating stays High |
| IA-2030-01-02 | Kept, revised | Added four pages changed in 2030 with no version row or board decision, and retitled the finding |
| IA-2030-01-03 | Kept | No page history or register entry changed. The next review, the System Security Policy's, falls due on 2030-05-08 |
| IA-2030-01-04 | Kept | The register and the five runbook and procedure pages are unchanged. The new Open Board Conditions page is a list generated from a register, not a governing document |
| IA-2030-01-05 | Kept | The System Security Policy, IRP, and Compliance Program Plan pages are unchanged |

The SCA's SAR of 2030-02-13 holds no finding on policy review, approval, or version control, so nothing here repeats it. The new waiver review rule and SAR-2030-010 fall in IA-2030-02's scope.

## Approval

Issued by Owen Takahashi, lead auditor (notional), and approved by Margit Szalai, chief of the internal review office (notional), on 2030-04-28.
