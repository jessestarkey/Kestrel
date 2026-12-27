# Internal Audit Engagement Notice IA-2030-02: Exception, Waiver, and Risk Acceptance Handling

> **Notional system.** KESTREL is fictional. This record shows what an internal audit engagement notice, its scope, and its evidence request hold.

| Field | Value |
|---|---|
| Activity | CO-3.1.2: Audit Schedule/Cadence and Execution |
| Engagement | IA-2030-02 |
| Notice date | 2030-06-18, on the demo clock |
| Notice date in the plan | 2030-06-15 |
| Fieldwork | 2030-07-08 to 2030-08-14, moved from a 2030-07-01 opening |
| Draft report to the program manager | By 2030-08-21 |
| Report due | 2030-08-31, unchanged from the plan |
| Period examined | 2029-01-01 to 2030-06-30 |
| Lead auditor | Margit Szalai, chief of the internal review office (notional), leading this engagement |
| Sent to | Dana Whitfield, program manager |
| Copies | Marcus Oyelaran, ISSM, Jordan Ellery, PMO ISSE, Ruth Castellanos, chief engineer, the Platform Team lead, and Harriet Ndiaye, head of internal review (notional) |
| Plan | KESTREL Internal Audit Plan 1.0 of 2030-02-26, `evidence/CO-3.1.2/delivery-audit-plan-2030-2031.md` |
| Charter | KESTREL Internal Audit Charter 1.0 of 2030-02-12, `evidence/CO-3.1.1/delivery-internal-audit-charter.md` |

## 1. Why This Notice Is Late

The plan set this notice for 2030-06-15, and the office did not send it on that date. The delay is the office's own, and no act or omission of the program caused it. Office staff time went to the IA-2030-01 follow-up sampling, and the notice was not sent before that work. The ISSM asked for the notice on 2030-06-17, as `evidence/CO-3.1.2/poam-2030-009-closure.md` records.

The charter's Section 8 requires the notice at least 10 business days before fieldwork. A notice of 2030-06-18 cannot support a 2030-07-01 opening under that rule. Fieldwork therefore opens on 2030-07-08, after 10 business days that exclude the 2030-06-19 and 2030-07-04 holidays. Fieldwork still closes on 2030-08-14, and the report date of 2030-08-31 holds. The office records the late notice in its annual report to the head of internal review.

## 2. Objective

The engagement asks whether KESTREL grants, holds, renews, and ends its exceptions, hardening waivers, and risk acceptances as its own procedures say. It tests practice against the procedures and does not judge whether any single exception was a sound risk decision. The SCA assesses control implementation, so the office does not repeat ASR-2030-01 or the SAR.

## 3. Scope

The scope is the plan's area of exception, waiver, and risk acceptance handling, which scored 9 in the plan's Section 2. It covers the documents the plan's coverage check assigns to IA-2030-02.

| Document | Where the office reads it |
|---|---|
| Governance Program Charter, Section 5, Policy Exception Authority | `tools/github/wiki/Governance-Program-Charter.md`, under GV-2.2.1 to GV-2.2.3 |
| Policy Exception Register | `tools/github/wiki/Policy-Exception-Register.md`, generated from `tools/exceptions/register.yaml` |
| Each tool register the exception index reads | `infra/gitlab/branch-protection.yaml`, `infra/policy/hardening/waivers.yaml`, `infra/kubernetes/contrast/protect-policy.yaml`, `infra/policy/vulnerability-exceptions.yaml`, `infra/policy/exemptions.yaml`, and `infra/policy/release-risk/overrides.yaml` |
| Risk Acceptance Process | `tools/github/wiki/Risk-Acceptance-Process.md`, under RK-1.4, with `tools/risk/acceptances.yaml` and `tools/risk/acceptance-events.yaml` |
| The ASP's waiver review rule | `tools/github/wiki/Application-Security-Plan.md`, version 1.27, answering SAR-2030-010 |

The waiver review rule is in scope because the IA-2030-01 report placed it in IA-2030-02's scope. The System Security Policy and the rest of the Governance Program Charter were audited as documents in IA-2030-01, so only Section 5 is in scope here.

The engagement does not cover the Policy Exception Register as a document review. The Risk Acceptance Process page's own review is tracked under IA-2030-01-04 and POAM-2030-021, so the office does not report it again.

## 4. Criteria

| Ref | Criterion | Source |
|---|---|---|
| C1 | Every exception starts as a Policy Exception request that names its requirement and its end date | Charter Section 5, Requesting an exception, and `request` in `tools/exceptions/register.yaml` |
| C2 | The ISSM scores the risk, and the approver is the one the acceptance ladder names, never the blocked team | Charter Section 5, Approval |
| C3 | No exception runs longer than 365 days from approval, or a tool register's tighter limit | Charter Section 5, and `max_days` in `tools/exceptions/register.yaml` |
| C4 | The owner and the approver are notified 30 days before an exception ends | Charter Section 5, At expiry, and `notice_days` |
| C5 | An exception renewed once goes to the steering committee before it is renewed again | Charter Section 5, At expiry, and `renewals_before_committee` |
| C6 | Every register that holds exceptions is indexed, so the Policy Exception Register lists every exception in force | Charter Section 5, Where exceptions are held |
| C7 | The ISSM reports the exception population to the steering committee each quarter, grouped as the charter sets | Charter Section 5, Trends |
| C8 | Each risk acceptance follows the Risk Acceptance Process, with its approver set by the tolerance bands, its expiry, and its closure | `tools/github/wiki/Risk-Acceptance-Process.md` |
| C9 | Each hardening waiver is decided again by its next review date, at least 30 days before it expires | ASP 1.27, and `review_lead_days` in `infra/policy/hardening/waivers.yaml` |

## 5. Planned Samples

The office draws every sample from the program's own records. No owner prepares a list for the audit. The office states each final population and rule in the report.

| Sample | Population | Rule |
|---|---|---|
| S1 | Every exception recorded in any register the index reads, active or ended, in the period | All |
| S2 | Every term of hardening waiver HW-001, under CCB-2027-130, CCB-2027-178, CCB-2027-194, and CCB-2027-199, with both lapses | All |
| S3 | The ten acceptances in `tools/risk/acceptances.yaml`, with their events | All |
| S4 | Records outside the index that carry an end date on a departure from a rule, such as the ASD STIG deviations in `infra/policy/asd-stig/mapping.yaml` decided again under CCB-2027-205 | All found by search of `infra/` and `tools/` |
| S5 | The quarterly trend reports from 2029-Q2 to 2030-Q2 | All |

## 6. Matters the Office Will Test

These are questions the records raise. None is a finding, and the office draws no conclusion before fieldwork.

- The Policy Exception Register shows HW-001 with 0 renewals, while four board decisions have set its terms. The office will test how the renewal count is kept and whether C5 applied.
- HW-001 lapsed from 2029-02-28 to 2029-04-05 and from 2029-09-30 to 2029-12-31. The office will test whether the 30-day review rule has worked for each decision since it took effect.
- The four ASD STIG deviations carry their own expiries and board decisions but do not appear on the Policy Exception Register. The office will test whether C6 requires the index to hold them.
- ASR-2030-01-F13 concerns HW-001, and the program contested it. The office will read the SCA's final disposition and will not repeat its finding.

## 7. Records and Access Requested

The office asks the program to furnish these by 2030-07-03. Records already in the repository need no copy, only confirmation that the repository holds the full set.

| No. | Record | Holder |
|---|---|---|
| E1 | Every Policy Exception request in the KESTREL Service Desk for the period, including refused requests | ISSM |
| E2 | The ISSM's risk score for each exception in S1 | ISSM |
| E3 | Each 30-day expiry notice sent to an owner and an approver in the period | ISSM |
| E4 | Steering committee minutes for each exception renewal, and for each quarterly trend report in S5 | Chief engineer, as steering committee secretary |
| E5 | The Security Team's quarterly reviews of the hardening waiver register for the period | Security Team lead |
| E6 | The board's papers for CCB-2027-130, CCB-2027-178, CCB-2027-194, CCB-2027-199, and CCB-2027-205 | Chief engineer, as board chair |
| E7 | The acceptance record, approval, and closure or expiry evidence for each acceptance in S3 | PMO ISSE |
| E8 | The list of every register in `infra/` and `tools/` that holds a dated departure from a rule, with the reason any is outside the index | PMO ISSE |

The office asks for read access to the KESTREL Service Desk's Policy Exception queue for the fieldwork period. It also asks for walkthroughs with the ISSM, the PMO ISSE, and the Platform Team lead in the week of 2030-07-08. The program manager names a single point of contact for the engagement by 2030-07-01.

## 8. What Follows

The office gives the program manager a draft report by 2030-08-21. The program office then has 15 business days to give a management response to each finding, under the charter's Section 8. A High finding goes to the government AO through the program manager within 5 business days of the final report.

## Approval

Issued by Margit Szalai, chief of the internal review office and lead auditor for IA-2030-02 (notional), on 2030-06-18.
