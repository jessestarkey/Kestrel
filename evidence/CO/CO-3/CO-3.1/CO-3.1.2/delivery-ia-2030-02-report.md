# Internal Audit Report IA-2030-02: Exception, Waiver, and Risk Acceptance Handling

> **Notional system.** KESTREL is fictional. This record shows what an internal audit report on a program's exception, waiver, and risk acceptance practice holds.

| Field | Value |
|---|---|
| Activities | CO-3.1.2: Audit Schedule/Cadence and Execution, with the finding dispositions CO-3.1.3 tracks |
| Engagement | IA-2030-02 |
| Report date | 2030-08-28, on the demo clock |
| Notice | 2030-06-18, `evidence/CO-3.1.2/delivery-ia-2030-02-notice.md` |
| Fieldwork | 2030-07-08 to 2030-08-14 |
| Records read | The program's records in the repository dated on or before 2030-08-14 |
| Draft report to the program manager | 2030-08-21, `ia-2030-02-draft.md` |
| Management responses due | 2030-09-12, 15 business days after the draft |
| Lead auditor | Margit Szalai, chief of the internal review office (notional) |
| Issued to | Dana Whitfield, program manager, and Harriet Ndiaye, head of internal review (notional) |
| Copies | Marcus Oyelaran, ISSM, Jordan Ellery, PMO ISSE, Ruth Castellanos, chief engineer, Tomás Herrera, ISSO and point of contact, and the Platform Team lead |
| Overall result | The program meets its term limits and its quarterly cadence, but the renewal limit, the index, and the approval path diverge from Section 5. Four findings are Moderate and one is Low |

## 1. Objective and Scope

The engagement asked whether KESTREL grants, holds, renews, and ends its exceptions, hardening waivers, and risk acceptances as its own procedures say. It tested practice against those procedures, and it did not judge whether any single exception was a sound risk decision.

The scope is the one the notice set, and it covers Section 5 of the Governance Program Charter, the exception index in `tools/exceptions/register.yaml`, and each tool register the index reads. It also covers the Risk Acceptance Process and the ASP's waiver review rule in version 1.27.

The SCA assesses whether controls are implemented and effective, so the office did not repeat ASR-2030-01 or the SAR. The office read the SCA's final disposition of ASR-2030-01-F13 and does not report it again, as Section 7 explains.

## 2. Criteria

The criteria are C1 to C9 of the notice, unchanged.

| Ref | Criterion | Source |
|---|---|---|
| C1 | Every exception starts as a Policy Exception request that names its requirement and its end date | Charter Section 5, and `request` in `tools/exceptions/register.yaml` |
| C2 | The ISSM scores the risk, and the approver is the one the acceptance ladder names, never the blocked team | Charter Section 5, Approval |
| C3 | No exception runs longer than 365 days from approval, or a tool register's tighter limit | Charter Section 5, and `max_days` |
| C4 | The owner and the approver are notified 30 days before an exception ends | Charter Section 5, At expiry, and `notice_days` |
| C5 | An exception renewed once goes to the steering committee before it is renewed again | Charter Section 5, At expiry, and `renewals_before_committee` |
| C6 | Every register that holds exceptions is indexed, so the Policy Exception Register lists every exception in force | Charter Section 5, Where exceptions are held |
| C7 | The ISSM reports the exception population to the steering committee each quarter, grouped as the charter sets | Charter Section 5, Trends |
| C8 | Each risk acceptance follows the Risk Acceptance Process, with its approver, its expiry, and its closure | `tools/github/wiki/Risk-Acceptance-Process.md` |
| C9 | Each hardening waiver is decided again by its next review date, at least 30 days before it expires | ASP 1.27, and `review_lead_days` in `infra/policy/hardening/waivers.yaml` |

## 3. Method and Samples

The office drew every sample from the program's own records, and no owner prepared a list for the audit. Each population below is final, and the office tested every item in it.

| Sample | Final population | Tested | Note |
|---|---|---|---|
| S1 | Every exception in the 13 tool registers and the policy register the index reads | 2 | HW-001 and TX-1. The other 11 tool registers and the policy register hold no entry, active or ended, in the period |
| S2 | Every term of hardening waiver HW-001 | 5 | The notice named four decisions. The office found a fifth, the first term under CCB-2027-015 of 2027-08-25 |
| S3 | The ten acceptances in `tools/risk/acceptances.yaml`, with their events in `tools/risk/acceptance-events.yaml` | 10 | All ten |
| S4 | Records in `infra/` and `tools/` that carry an end date on a departure from a rule and sit outside the index | 7 | The four ASD STIG deviations, two training platform access findings, and one IaC scanner suppression |
| S5 | The quarterly trend reports from 2029-Q2 to 2030-Q2 | 5 | All five, with the steering committee minutes that record their reading |

The office searched `infra/` and `tools/` for every YAML key named `expires`, `expiry`, `review_by`, `until`, `ends`, or `due` beside a justification or a reason. It then read each hit against the index and its `not_exceptions` list.

## 4. Results by Criterion

| Ref | Result | Basis |
|---|---|---|
| C1 | Not shown | No Policy Exception request for any term of HW-001, TX-1, or the ASD deviations is on file, and E1 was not furnished |
| C2 | Not met | No ISSM score exists for any tool register exception, and the deciding quorum includes the owning team's lead. IA-2030-02-03 |
| C3 | Met, with one observation | Every term ends within a year of its approval. HW-001's first term ran 366 days, which Section 6 notes |
| C4 | Not shown | No 30-day notice to any owner or approver is on file, and E3 was not furnished. IA-2030-02-04 |
| C5 | Not met | HW-001 was renewed four times and the ASD deviations twice, with no steering committee decision. IA-2030-02-01 |
| C6 | Not met | Seven dated departures sit outside the index, and the committed correction was not made. IA-2030-02-02 |
| C7 | Met for cadence, not met for content | All five reports reached the committee inside their quarter, but none counted a renewal or showed a design signal. IA-2030-02-01 |
| C8 | Met in nine of ten | ACC-2028-006's lapse was recorded two months late. IA-2030-02-05 |
| C9 | Met | HW-001's one decision since the rule carries a next review 30 days before expiry. No other waiver decision fell in the window |

## 5. Findings

### IA-2030-02-01: HW-001 was renewed four times without the steering committee, and the register counts no renewal

| Type | Rating | Owner | Due |
|---|---|---|---|
| Practice finding | Moderate | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE, for the index | 2030-11-30 |

**Criterion.** Under C5 and C7, an exception already renewed once goes to the steering committee before it is renewed again. A trend report groups every exception by its renewal count, and one exception renewed three times is a design signal.

**Condition.** HW-001 has held five terms, and CCB-2027-015 set the first on 2027-08-25. CCB-2027-130 renewed it on 2028-08-24, CCB-2027-178 on 2029-04-05, CCB-2027-194 on 2029-12-31, and CCB-2027-199 on 2030-03-05 (`tools/github/wiki/Configuration-Control-Board-Decision-Log.md`). That is four renewals, one more than the program's own count of three in `evidence/CO-3.1.2/ia-2030-02-notice-response.md`.

The steering committee minutes from 2028-10 to 2030-07 record no committee decision on any renewal of HW-001 (`evidence/GV-1.4.3/`). The second, third, and fourth renewals therefore each needed a committee decision they did not receive.

The Policy Exception Register shows HW-001 with 0 renewals, because the index maps no renewals field for the hardening waiver register, so the count reads as zero for every waiver (`tools/exceptions/register.yaml`). The exceptions check therefore never fails the renewals rule, and it passes on the current records.

The ASD STIG deviations show the same pattern, since CCB-2027-121 set their first term on 2028-07-18. CCB-2027-196 continued them in 2029 and CCB-2027-205 again on 2030-06-25, with no committee decision before the second renewal.

The five trend reports in `evidence/GV-2.2.3/` each record no design signal. The 2030-Q1 and 2030-Q2 reports followed HW-001's fourth renewal, which passes the charter's signal of three renewals. The 2030-Q2 report also gives HW-001's age as 90 to 179 days, measured from its latest term rather than its first approval in 2027.

**Cause.** The renewal count depends on each tool register keeping a renewals field, and the hardening waiver register keeps none. The board renews waivers in its own decisions, and no step sends a repeat renewal to the committee. The trend report reads the same zero count, so it cannot show the signal.

**Effect.** The committee has never decided whether a waiver that has stood since 2027 should continue. The charter's design signal, which would send the kube-bench requirement to its owner, has not reached anyone. The leadership posture dashboard shows a young exception with no renewals.

**Recommendation.** Record each waiver's renewal count and first approval date in the waiver register, and map both in the index. Take HW-001 and the ASD deviations to the steering committee before any further renewal. Measure age in trend reports from first approval, and reissue the 2030-Q2 report with the corrected counts.

**Why this rating.** A required step was skipped more than once, and what is in force stays clear.

**Closure test.** The index reports four renewals for HW-001, a committee decision precedes its next renewal, and the 2030-Q3 trend report shows the signal and the true age.

### IA-2030-02-02: Dated departures from rules sit outside the exception index

| Type | Rating | Owner | Due |
|---|---|---|---|
| Practice finding | Moderate | Jordan Ellery, PMO ISSE, with Marcus Oyelaran, ISSM | 2030-10-31 |

**Criterion.** Under C6, an exception a gate or scan reads stays in its tool's register, and the Policy Exception Register lists every exception from every register. A new tool register fails the check until it joins the index.

**Condition.** The office found seven dated departures outside the index in sample S4.

- **The four ASD STIG deviations.** APSC-DV-000010, APSC-DV-000580, APSC-DV-003000, and APSC-DV-003030 each carry a justification, a compensating control, a board decision, and an expiry (`infra/policy/asd-stig/mapping.yaml`). The index neither reads the file nor lists it in `not_exceptions`.
- **The two training platform access findings.** The runner-ml grant and the ML Cloud Administrators eligibility carry a due date the Platform Team lead re-decided five times, from 2028-12-15 to 2030-03-26 (`infra/pipeline/training.yaml`). No exception, acceptance, or index entry held them before POAM-2030-032 opened in May 2030.
- **One IaC scanner suppression.** A suppression on `infra/kubernetes/baseline/kube-bench.yaml` waives five KICS rules, with an ISSO as approver and a review date of 2030-09-30 (`infra/policy/iac/baseline.yaml`). Its own reason calls the namespace a recorded exception, yet the index lists the key as scanner tuning with no end date.

The ASD deviations also run without the controls the waiver register has. They carry no next review date, and CCB-2027-205 decided them on 2030-06-25, three days before they expired. CCB-2027-196 records a 2029-06-28 decision only on 2029-12-31, while the mapping file gives APSC-DV-000010's second term as starting on 2029-12-31.

On 2030-06-30 the program told the office the ASD entries belonged in the index. It committed to take that correction and the renewal count to the board by 2030-07-31. No board decision, committee item, or change to `tools/exceptions/register.yaml` on either correction exists through 2030-08-14.

**Cause.** The check finds registers by the name of a YAML key, not by what an entry holds. The ASD entries are rules in a map, the training findings use `findings`, and the suppression sits under a key the index excuses. The committed correction had no owner date tracked in the POA&M or the board's open conditions.

**Effect.** The Policy Exception Register shows one active exception, while at least eight dated departures were in force during the period. The renewal, notice, and trend rules never reached the seven entries outside it. A team lead re-dated a least privilege departure five times with no approver above the team.

**Recommendation.** Index the ASD deviations with their renewal history and a next review date. Bring each remaining training platform finding under the POA&M alone, and state in the register that a re-dated finding is not an exception. Reclassify the kube-bench suppression as an exception, or fold its rules into HW-001. Change the check to find dated entries by their fields, not only their key names.

**Why this rating.** The records cannot show that the index rules were applied to seven entries.

**Closure test.** The register page lists the ASD deviations, the check fails a broken copy that hides a dated entry under a new key, and a new search of S4 finds nothing unindexed.

### IA-2030-02-03: Tool register exceptions skip the ISSM's score and the acceptance ladder

| Type | Rating | Owner | Due |
|---|---|---|---|
| Practice finding | Moderate | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE, and Ruth Castellanos, chief engineer, as board chair | 2030-11-30 |

The office also routes the conflict between documents to Policy Lifecycle Management, GV-2.1.

**Criterion.** Under C2, the ISSM scores the risk each exception creates, and approval follows the Risk Acceptance Process through an acceptance of kind Policy exception. The approver is never the team whose delivery the requirement blocks.

**Condition.** No ISSM score exists for any term of HW-001 or of the ASD deviations. HW-001's residual risk is the PMO ISSE's rating under the waiver register's own definition (`infra/policy/hardening/waivers.yaml`), and the ISSO restated it at each quarterly review (`evidence/AP-2.16.2/`). The program's answer to E2 points to each register's decision instead of a score.

None of these terms rests on an acceptance, since HW-001 records its risk acceptance as Not required, and the ASP requires one only above Very Low (`tools/github/wiki/Application-Security-Plan.md`, Section 3). The Configuration Control Board approved every term of both the waiver and the four deviations.

The board's quorum requires the Platform Team lead (`tools/github/wiki/Governance-Program-Charter.md`, Section 4). The Platform Team owns HW-001 and runs the job its rules block. The record shows no recusal at any of the five decisions.

**Cause.** The charter's Section 5 sets one approval path for every exception. The ASP and the waiver register set a second path for tool register exceptions, through the board, and the program follows the second. Neither document refers to the other's rule, so each reader sees only one path.

**Effect.** The ladder the AO approved does not decide which authority carries a hardening or STIG departure. A score made by the role the charter names is missing for every term. The team that wants a waiver sits in the quorum that grants it.

**Recommendation.** Decide, through GV-2.1, whether tool register exceptions follow the charter's path or the ASP's, and amend the losing document. Until then, have the ISSM score each exception in force and record it. Record the owning team lead's recusal, or a reason, in each board decision on that team's exception.

**Why this rating.** The ISSM's score was skipped more than once, and what is in force stays clear.

**Closure test.** One approval path stated the same way in both documents, and an ISSM score and a ladder-named approver on every exception decided after the change.

### IA-2030-02-04: No Policy Exception request or 30-day expiry notice is on file

| Type | Rating | Owner | Due |
|---|---|---|---|
| Practice finding | Moderate | Marcus Oyelaran, ISSM | 2030-10-31 |

**Criterion.** Under C1 and C4, every exception starts as a Policy Exception request that names its requirement and its end date. The owner and the approver are notified 30 days before an exception ends.

**Condition.** The notice asked for every Policy Exception request in the period (E1) and every 30-day notice (E3) by 2030-07-03, and neither reached the office by the close of fieldwork on 2030-08-14. The register entry for the engagement still shows the evidence request as planned (`tools/compliance/audits.yaml`).

The repository holds no request for any term of HW-001, TX-1, or the ASD deviations. It also holds no notice for any term end in the period, such as HW-001's on 2029-02-28 and 2029-09-30, or the ASD deviations' on 2029-06-30 and 2030-06-28. The nearest record is the 2029-Q3 trend report, which flagged HW-001 five days before it lapsed on 2029-09-30.

HW-001 lapsed twice, from 2029-02-28 to 2029-04-05 and from 2029-09-30 to 2029-12-31. A notice 30 days ahead would have brought each decision forward, as the ASP's later review rule now does for waivers.

**Cause.** The check prints an ending exception when it runs inside the notice period, but nothing sends that line to the owner and the approver. The request type exists in the Service Desk, while the tool registers take decisions straight from board papers. The IA-2030-01 report also found no record of the 30-day review notices its own criteria required.

**Effect.** The office cannot show that any exception began as the charter requires or that any notice was sent. Under the charter's Section 5, a required record that is absent counts as a step not performed.

**Recommendation.** Furnish E1 and E3, or state in writing that they do not exist. Send each notice from the check's output to the owner and the approver, and keep a dated copy. Open a Policy Exception request for each exception in force, citing its board decision.

**Why this rating.** The records cannot show that either required step happened for any exception in the period.

**Closure test.** A request on file for each exception in force, and a dated notice for each term ending from 2030-11-01 to 2031-01-31.

### IA-2030-02-05: ACC-2028-006's lapse was recorded two months after it happened

| Type | Rating | Owner | Due |
|---|---|---|---|
| Practice finding | Low | Jordan Ellery, PMO ISSE, with Marcus Oyelaran, ISSM | 2030-10-31 |

**Criterion.** Under C8, an expired acceptance becomes an open finding the day after its expiration. The ISSM marks it expired, reopens the source finding, and names what replaced it. The event trail records each change when the register changes.

**Condition.** ACC-2028-006 expired on 2030-03-31 while the AO had its second extension still undecided. The register marked it expired, and POAM-2030-031 opened, only on 2030-05-31 (`tools/risk/acceptance-events.yaml`, `tools/poam/poam.yaml`). The exposure held no acceptance and no POA&M item from 2030-04-01 to 2030-05-30.

The trail lists the 2030-05-31 expiry before the 2030-03-25 re-review of the same acceptance. The re-review was therefore entered after the expiry, at least two months after its own date. The trail's header says events are appended when the register changes.

The other nine acceptances meet C8, and each was scored by the ISSM and decided by the ladder's authority, with second and later extensions decided by the AO. ACC-2028-001 and ACC-2028-002 were marked expired on 2029-07-02, the first business day after their expiry, with POAM-2029-001 and POAM-2029-002.

**Cause.** The 2030-Q1 re-review escalated the request to the AO instead of choosing one of the three outcomes. The procedure has no escalate outcome, and nothing marked the acceptance expired when the AO did not answer in time.

**Effect.** For two months the register showed a granted acceptance that had lapsed. The trail therefore cannot show on what date the register itself changed.

**Recommendation.** Mark an acceptance expired on the day after expiry, whatever request is pending. Enter each event in the trail on the day the register changes. Add the escalate outcome when the procedure is next revised, as CCB-2027-208 left open.

**Why this rating.** A record is late and incomplete, and what is in force now is clear. The SCA's ASR-2030-01-F15 holds the control side, and POAM-2030-031 closed on 2030-05-31.

**Closure test.** Each acceptance event from 2030-09-01 entered on its own date, and any acceptance expiring in the window marked expired the next day.

## 6. Observations

These observations need no management response from the program office.

- **HW-001's first term ran 366 days.** CCB-2027-015 set it from 2027-08-25 to 2028-08-25, a span that crossed 2028-02-29. The register states `max_days: 365`, while the check allows a calendar year, so the two say different things.
- **Two acceptance requests waited 375 days.** ACC-2029-001 and ACC-2029-002 were requested on 2029-05-21 and decided on 2030-05-31. The procedure lets a request wait with its compensating measures in place, and sets no limit.
- **The register's comment on renewals differs from the charter.** The comment says an exception renewed more than once goes to the committee. The check applies the charter's rule correctly, so only the comment is wrong.
- **The charter's response timing differs from practice.** Section 8 of the audit charter attaches responses to the final report, but both engagements issued the final report before responses were due. This report follows the notice's dates, as Section 8 of this report records.

## 7. Matters the Notice Raised

| Matter | What the office found |
|---|---|
| HW-001's renewal count | Four renewals, not zero and not three. IA-2030-02-01 |
| The 30-day review rule since it took effect | Met for HW-001's one decision since 2030-05-12. The ASD deviations have no such rule. IA-2030-02-02 |
| The ASD deviations and C6 | C6 requires the index to hold them. IA-2030-02-02 |
| ASR-2030-01-F13 | The SCA revised it to Low, due 2030-07-31, on the weekly kube-bench results under POAM-2030-011 (`evidence/CO-2.3.2/delivery-sca-2030-06.md`). The office does not repeat it |

## 8. Scope Limitations and Reporting

The office did not receive E1, the Service Desk export, or E3, the expiry notices. E6, the board papers, is Notional, and the office relied on the decision log entries. E2 came only as each register's decision, not as an ISSM score.

The charter's Section 3 sends a delay past 5 business days to the program manager. The office raised it with Tomás Herrera as point of contact and records it here as a scope limitation. No condition in this report rests on an interview account alone.

The office gave the program manager the draft on 2030-08-21. No management response had reached the office by 2030-08-28, which is inside the 15 business days the notice allows. The office issues this report on 2030-08-28 to hold the plan's report date, and attaches each response in an addendum when it arrives.

No correction of fact reached the office by 2030-08-27, so the findings did not change between the draft and this report. No finding is High, so none goes to the government AO under the charter's Section 9.

## 9. Tracking Under CO-3.1.3

The program tracks each finding in Jira under CO-3.1.3, with the owner and due date above. A finding not verified closed by its due date goes to the POA&M, and the ISSM opens the item within 10 business days. The office verifies closure on new records within 30 days of the program reporting it.

## Approval

Issued by Margit Szalai, chief of the internal review office and lead auditor for IA-2030-02 (notional), on 2030-08-28.
