# KESTREL Internal Audit Plan, March 2030 to February 2032

> **Notional system.** KESTREL is fictional. This record shows what a risk-based internal audit plan and cadence for one program holds.

| Field | Value |
|---|---|
| Activity | CO-3.1.2: Audit Schedule/Cadence and Execution |
| Plan version | 1.0 |
| Date | 2030-02-26, on the demo clock |
| Prepared by | Owen Takahashi, lead auditor (notional) |
| Approved by | Margit Szalai, chief of the internal review office (notional) |
| Sent to | Dana Whitfield, program manager, and Harriet Ndiaye, head of internal review (notional) |
| Charter | KESTREL Internal Audit Charter 1.0, of 2030-02-12 |
| Next refresh | Each February, after the charter review under CO-3.1.4 |

## 1. Cadence

The plan runs over a two-year cycle from March 2030 to February 2032. Every governing document in the charter's Section 4 is audited at least once inside the cycle, as the SIP's tailoring for CO-3.1 requires. The office runs four engagements a year, one each quarter.

The order of engagements follows risk rather than an even rotation. The office refreshes the scores each February and whenever a High finding, an incident, or a significant change appears. A refresh may move an engagement earlier, but it never moves a document past the two-year limit.

The plan sits inside the cadence that the Continuous Monitoring Plan sets. Each engagement reads the ConMon results for its area, so it does not repeat a monitored check. The ConMon plan in force is still the interim plan of 2027-11-27, as `evidence/CO-2.1.2/2029.md` records.

## 2. Risk Scores

Likelihood and impact each run from 1 to 3, and the score is their product. Each signal below is a repository record the office read on or before 2030-02-26.

| Area | Documents covered | Likelihood | Impact | Score | Signal in the records |
|---|---|---|---|---|---|
| Policy lifecycle: review, approval, publication, and version control | System Security Policy, Governance Program Charter Section 1, and all 20 registered documents as documents | 3 | 3 | 9 | Every later audit measures practice against these documents. The policy check passes, so a gap it does not test would stay hidden. ConMon versions 1.1 to 1.4 appear after an interim AO approval of 1.0 (`tools/github/wiki/Continuous-Monitoring-Plan.md`) |
| Exception, waiver, and risk acceptance handling | Governance Program Charter Section 5, Policy Exception Register, Risk Acceptance Process | 3 | 3 | 9 | Waiver HW-001 lapsed on 2029-09-30 with no new decision, and the job it covered stayed suspended until CCB-2027-194 on 2029-12-31 |
| Change control and board condition closure | CMP, Configuration Control Board Decision Log | 3 | 3 | 9 | 135 conditions due by 2029-06-30 and 36 later ones were re-dated to 2030-03-31, under GOV-2029-029 and CCB-2027-193 |
| Access recertification and account lifecycle | AMP | 2 | 3 | 6 | The AMP took three versions between 2029-06-22 and 2029-12-28. Monthly reconciliation found variance AMPV-2029-006 (`evidence/ID-5.2.1/2029-12.md`) |
| Continuous monitoring, POA&M, and remediation timeliness | ConMon, POA&M procedure, VPMP, Risk Register procedure | 2 | 3 | 6 | Eight proposed ConMon changes await the AO (`tools/conmon/reviews.yaml`). This follows the policy lifecycle audit, so its findings set the criteria |
| AI/ML board decisions and model release | AI/ML Governance Charter, AISP, ASP | 2 | 3 | 6 | Several board conditions on AI services are re-dated to 2030-03-31, and AIUC-006 has no certified record |
| Backup restore tests and incident exercises | CP, IRP | 2 | 3 | 6 | The alternate site standby condition on CCB-2027-156 is re-dated to 2030-03-31. The IRP still records only an interim approval |
| Key, data, media, privacy, and supply chain handling | KMP, DMP, Media Protection Procedures, Privacy Program Charter and Policy, SCRM | 2 | 2 | 4 | The KMP's post-quantum milestones moved to 2030-06-30 (`evidence/DA-3.2.2/2029.md`) |
| Training, rules of behavior, and logging procedures | Training Procedures, Rules of Behavior, logging procedures | 1 | 2 | 2 | Monitored by recurring cycles with records on file |
| Risk program and compliance program | Risk Management Program Charter, Compliance Program Plan, Ongoing Authorization procedure | 1 | 2 | 2 | Recurring reviews hold records, though the Compliance Program Plan's approval is still pending |

Three areas tie at the highest score of 9. The office places policy lifecycle first because it sets the criteria for the other two. Exception handling precedes change control, since a lapsed waiver leaves a rule unenforced with no record, while a late condition still shows in the decision log.

## 3. Schedule

| Engagement | Area | Notice | Fieldwork | Report due |
|---|---|---|---|---|
| IA-2030-01 | Policy lifecycle | 2030-02-26 | 2030-03-02 to 2030-04-10 | 2030-04-30 |
| IA-2030-02 | Exception, waiver, and risk acceptance handling | 2030-06-15 | 2030-07-01 to 2030-08-14 | 2030-08-31 |
| IA-2030-03 | Change control and board condition closure | 2030-09-15 | 2030-10-01 to 2030-11-13 | 2030-11-30 |
| IA-2031-01 | Access recertification and account lifecycle | 2031-01-02 | 2031-01-15 to 2031-02-26 | 2031-03-13 |
| IA-2031-02 | Continuous monitoring, POA&M, and remediation timeliness | 2031-03-16 | 2031-04-01 to 2031-05-14 | 2031-05-30 |
| IA-2031-03 | AI/ML board decisions and model release | 2031-06-16 | 2031-07-01 to 2031-08-13 | 2031-08-29 |
| IA-2031-04 | Backup restore tests and incident exercises | 2031-09-15 | 2031-10-01 to 2031-11-12 | 2031-11-28 |
| IA-2032-01 | Key, data, media, privacy, supply chain, training, rules of behavior, logging, risk, and compliance documents | 2032-01-02 | 2032-01-12 to 2032-02-11 | 2032-02-26 |

The last engagement groups the documents with the lowest scores. It still reaches each of them inside the two-year cycle. Follow-up verification under CO-3.1.3 is scheduled separately for each finding and does not wait for these dates.

## 4. Coverage Check

| Governing document | Engagement that audits its execution |
|---|---|
| System Security Policy, Governance Program Charter | IA-2030-01, IA-2030-02 |
| AMP | IA-2031-01 |
| CMP | IA-2030-03 |
| VPMP, ConMon, POA&M procedure, Risk Register procedure | IA-2031-02 |
| ASP, AISP, AI/ML Governance Charter | IA-2031-03 |
| CP, IRP | IA-2031-04 |
| Risk Acceptance Process, Policy Exception Register | IA-2030-02 |
| KMP, DMP, Media Protection Procedures, Privacy Program Charter and Policy, SCRM, Training Procedures, Rules of Behavior, logging procedures, Risk Management Program Charter, Compliance Program Plan, Ongoing Authorization procedure | IA-2032-01 |
| Runbooks beneath each standard | With their parent standard's engagement |

Every document in the charter's Section 4 appears in at least one row. IA-2030-01 also tests each registered document's review and approval record, so every document is touched once in the first quarter.

## 5. Method for Every Engagement

Each engagement compares the procedure with the records it should produce, the state it should leave, and the accounts of its performers. The office states each population and its sampling rule in the report. Samples come from the program's own records, never from a list the owner prepares for the audit.

The office reviews each area against the Risk Management Program Charter's assessment method, its risk appetite, and its remediation ranking. A procedure that conflicts with them is reported as a document finding.

## Approval

Approved by Margit Szalai, chief of the internal review office (notional), on 2030-02-26. The program manager received the plan and the IA-2030-01 engagement notice on the same date.
