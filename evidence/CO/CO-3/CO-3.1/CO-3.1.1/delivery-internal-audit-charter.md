# KESTREL Internal Audit Charter

> **Notional system.** KESTREL is fictional. This record shows what an internal audit charter agreed between a parent organization's internal review office and a program office holds.

| Field | Value |
|---|---|
| Activity | CO-3.1.1: Internal Audit Charter and Scope Definition |
| Charter version | 1.0 |
| Date | 2030-02-12, on the demo clock |
| Issued by | The parent organization's internal review office, notional |
| Office chief | Margit Szalai, chief of the internal review office (notional) |
| Lead auditor for KESTREL | Owen Takahashi, lead auditor (notional) |
| Approved by | Harriet Ndiaye, the parent organization's head of internal review (notional), as the Compliance Program Plan's Section 4 requires |
| Agreed with | Dana Whitfield, KESTREL program manager, on 2030-02-12 |
| Next review | On or before 2031-02-12, under CO-3.1.4 |
| Classification / Handling | Notional, Unclassified |

## 1. Purpose

This charter sets up the internal audit function for the KESTREL program. It gives the office its mandate, its independence, its authority, its scope, and its rules for findings. It carries out the design intent of CO-3.1 in `docs/03-sadd/13-compliance.md`. It also gives effect to Section 4 of the Compliance Program Plan, `tools/github/wiki/Compliance-Program-Plan.md`, whose approval is still recorded as pending.

The office audits one question across every engagement. It asks whether KESTREL follows its own governance, policies, plans, and procedures as written. The office does not assess whether controls are implemented correctly or operate as intended. That work belongs to the SCA under CA-2 and to the annual security review.

## 2. Independence

The office reports to the parent organization's head of internal review. The head of internal review reports outside the program manager's chain. No one in KESTREL rates, pays, or directs any auditor.

Three safeguards keep the office independent of what it audits.

- No auditor assigned to KESTREL has held a KESTREL role, or worked for the performer, in the 24 months before the assignment.
- No auditor audits a process they designed, advised on, or performed. Advice the office gives is recorded and excludes that auditor from later audits of that process.
- The program reimburses engagement costs from its program management line, as the SIP's funding line for CO-3.1 states. The program may not reduce an engagement's scope, delay its report, or alter a finding because of that funding.

A threat to independence is reported to the head of internal review within 5 business days. The head of internal review decides how to resolve it and records the decision.

## 3. Authority

The office may examine any KESTREL process, record, system state, and person within the scope in Section 4. This covers the repository, the wiki pages, the GitHub board, Jira, Confluence, GitLab, eMASS records, and the evidence store.

- Auditors receive read-only access through KESTREL accounts, sponsored by the program manager and governed by the Account Management Plan.
- The program provides a requested record within 5 business days, or states in writing why it cannot.
- Any person who performs a KESTREL process may be interviewed. The office interviews the people who perform a step, not only the step's owner.
- An auditor never changes a KESTREL record, system, or setting.

A refusal or a delay past 5 business days goes to the program manager. If it is not resolved within 5 more business days, it goes to the head of internal review. A refusal that stands is reported as a scope limitation in the next report.

## 4. Scope

The scope is every governing document the program has adopted, each with its owning position. The document register in `tools/policy/framework.yaml` sets the first group of documents. The office adds the governing documents it found outside that register.

### 4.1 Documents in the register

| Document | Tier | Owning position |
|---|---|---|
| KESTREL System Security Policy | Policy | Program manager |
| Governance Program Charter | Standard | PMO ISSE |
| Account Management Plan (AMP) | Standard | IT Operations |
| Configuration Management Plan (CMP) | Standard | Platform Team lead |
| Vulnerability and Patch Management Plan (VPMP) | Standard | Security Team lead |
| Risk Management Program Charter | Standard | ISSM |
| Application Security Plan (ASP) | Standard | PMO ISSE |
| AI/ML Security Plan (AISP) | Standard | ML lead |
| Data Management Plan (DMP) | Standard | Data Team lead |
| Key Management Plan (KMP) | Standard | Platform Team, Tier 0 administrators |
| Incident Response Plan (IRP) | Standard | ISSM |
| Contingency Plan (CP) | Standard | Platform Team lead |
| Supply Chain Risk Management Plan (SCRM) | Standard | Supply chain lead |
| Continuous Monitoring Plan (ConMon) | Standard | ISSM |
| Privacy Program Charter and Policy | Standard | Privacy officer |
| AI/ML Governance Charter | Standard | Chief engineer |
| Media Protection Procedures | Standard | Fleet Operations and IT Operations |
| KESTREL Rules of Behavior | Standard | ISSM |
| Security Awareness and Training Procedures | Procedure | ISSM |
| The Security Team's logging procedures | Procedure | Security Team lead |

### 4.2 Governing documents outside the register

| Document | Owning position |
|---|---|
| Compliance Program Plan | PMO ISSE |
| Plan of Action and Milestones procedure | ISSM |
| Risk Register procedure | ISSM |
| Risk Acceptance Process | PMO ISSE |
| Ongoing Authorization procedure | ISSM |
| Configuration Control Board Decision Log and its conditions | Chief engineer, as board chair |
| Policy Exception Register | ISSM |
| Each runbook beneath a standard, such as Break-Glass Account Retrieval and HSM Security World Ceremony | The owner each runbook names |

The records these documents should produce are in scope with them. Examples are change records, access reviews, backup restore tests, exception approvals, and AI/ML Governance Review Board decisions.

### 4.3 Outside scope

- Whether a control is implemented or effective, which the SCA assesses.
- The IL6 enclave, which is a separate system under its own authorization.
- Parent organization facilities and personnel security, held by the PSO under the enterprise policy.
- The enterprise policy itself, and the internal records of the CSSP and of cloud providers.

## 5. What Counts as a Finding

A finding is a place where practice diverges from a documented, approved, and current procedure. Each engagement compares the documented procedure with three kinds of evidence. These are the records it should have produced, the system state it should have left, and the accounts of the people who perform it.

The office decides in advance which evidence makes a divergence a practice finding or a document finding.

- **Practice finding.** The document is approved and inside its review date, and a record the step requires is missing, late, or contrary. A required record that is absent counts as a step not performed, unless another record made at the time shows it was done.
- **Document finding.** People perform a different step consistently, and the document is past its review date, or its owner already proposed the change. The finding routes to Policy Lifecycle Management, GV-2.1, to amend the document.
- **Approval finding.** A document or version is in use without the approval its tier names, or the approval record cannot be traced.
- **Observation.** A weakness that does not yet diverge from any procedure, which needs no management response from the program office.

An account from an interview never decides a finding alone. Each condition rests on a record, a system state, or two consistent accounts from separate performers.

## 6. Ratings

| Rating | Meaning |
|---|---|
| High | The divergence leaves a process the government AO reserves, or one tied to the authorization, running on an unapproved or unknown procedure |
| Moderate | A required step is skipped more than once, or the records cannot show that it happened |
| Low | A record is inconsistent or incomplete, but what is in force remains clear |

## 7. How Audits Are Chosen

The office scores each auditable area on two values from 1 to 3. Likelihood is the chance a divergence exists and goes unnoticed. Impact is the effect on the High-integrity CCSD rows, on the authorization, or on the mission.

The office draws its likelihood scores from these four inputs:

- The Risk Management Program Charter's remediation ranking and the Risk Register
- The Continuous Monitoring Plan's cadence and its open findings
- Configuration Control Board conditions past due or re-dated
- Prior audit findings and any signal the office finds in the records

The area with the highest score is audited first. A process whose failure would stay hidden until an incident outranks one that a check or a dashboard already watches. Every governing document in Section 4 is audited at least once every two years, whatever its score. The audit plan under CO-3.1.2 records each score and its reason.

## 8. Conducting an Engagement

1. The office sends the program manager an engagement notice at least 10 business days before fieldwork. It names the area, the criteria, the period, and the records requested.
2. Fieldwork draws its samples from the program's records themselves. The office states each population, how it drew the sample, and every item tested.
3. The office gives the program manager a draft report before it issues the final one. The program office gives a management response to each finding within 15 business days.
4. The office issues the final report with the responses attached. A response that does not address the cause is recorded as not accepted.

## 9. Reporting Lines

- The final report goes to the program manager and the head of internal review.
- Copies go to the ISSM, the PMO ISSE, the chief engineer as steering committee secretary, and each owning team lead.
- A High finding goes to the government AO through the program manager within 5 business days of the final report. The office then confirms in writing that the AO received it.
- The office reports each year to the head of internal review on its coverage, its open findings, and any limit on its access.

## 10. Tracking and Verifying Findings

The program office tracks each finding in Jira under CO-3.1.3. Each record names the finding ID, the owner, the corrective action, and the due date the report sets. Each open finding also shows on the Compliance Posture Dashboard. The program keeps no second plan of action for them.

- When the owner reports a finding closed, the office re-examines the process itself. It draws a new sample of records made after the corrective action.
- An updated document alone never closes a finding. The office closes it only when the new records show changed practice.
- A finding still open at its due date goes to the POA&M. The ISSM opens the item within 10 business days and the office records the POA&M ID.
- A divergence the program decides to keep is resolved through Policy Lifecycle Management or through a bounded deviation under Policy Exception Management. The audit report itself never rewrites the standard it measured.

The office verifies closure within 30 days of the program reporting it. The office reports each verification result to the program manager and the head of internal review.

## 11. Records

The office keeps each engagement's work papers, samples, and reports for 6 years. This matches the program's archive retention in the Governance Program Charter's Section 1. Work papers stay with the office, and the program receives the reports and the lists of items sampled.

## 12. Review of This Charter

The office chief and the program manager review this charter each year, on or before 2031-02-12, under CO-3.1.4. They also review it within 30 days of a change to the office's mandate, to KESTREL's organization, or to its authorization framework.

Each review checks the independence and the reporting line first. It then checks the scope list against the document register, and the finding criteria against the prior year's findings. Each revision feeds the next audit plan under CO-3.1.2.

## Approval

| Role | Name | Date |
|---|---|---|
| Head of internal review, approving | Harriet Ndiaye (notional) | 2030-02-12 |
| Chief of the internal review office, issuing | Margit Szalai (notional) | 2030-02-12 |
| KESTREL program manager, agreeing | Dana Whitfield | 2030-02-12 |

**Circulated to:** Marcus Oyelaran, ISSM, Jordan Ellery, PMO ISSE, Ruth Castellanos, chief engineer, the ISSOs, and every owning team lead in Section 4.
