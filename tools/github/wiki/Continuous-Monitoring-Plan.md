> **Notional system.** KESTREL is fictional. This page stands in for a governing plan in KESTREL's self-hosted Confluence. Its names, thresholds, and decisions are invented to show a completed Continuous Monitoring Plan.

# KESTREL Continuous Monitoring Plan (ConMon)

This plan sets what KESTREL monitors, how often each control is checked and assessed, and who hears the result. It carries out the design decisions in the [Compliance section of the SADD](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/13-compliance.md). The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/13-compliance.md) selects the tools that collect each metric, and a substitution there revises this plan.

**NIST Control Mapping:** CA-1 (partial), CA-7 (partial), CA-7(3) (partial), and PM-31 (partial), held through CO-2.1.

> **The full plan.** This is version 2.0, the full Continuous Monitoring Plan. The government AO approved it on 2030-06-26 under condition C12 of the decision on IATT-2028-EXT2, in [`decision-c12-conmon-plan.md`](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/decision-c12-conmon-plan.md). It replaces the interim plan of 2027-11-27 and governs every metric, frequency, and report below.

> **The plan in force.** Version 2.0 is in force from 2030-07-01, so the July 2030 monthly summary is the first one it governs. Version 1.0 was the plan in force through 2030-06-30. Version 2.0 holds versions 1.1 to 1.4, the twelve changes in [`reviews.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/conmon/reviews.yaml), amendments A1 to A4, and the AO's own change CMR-2030-05.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| ConMon Version | 2.0 |
| Date | 2030-07-08 |
| Prepared By | KESTREL ISSM, with the Platform Team and the Security Team as owners of the monitoring tools |
| Approved By | The AO, as the full plan, on 2030-06-26, effective 2030-07-01 |
| Source SADD Version | 1.0 |
| Source SIP Version | 1.4 |
| Source SCTM Version | 0.103. The assessment tiers were rechecked against it, and every control family it holds has a tier. |
| Source CCSD Version | 1.2. Rows 6, 8, 10, and 13 remain its High rows, the rows Sections 2 and 3 name. |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-25 | KESTREL ISSM | Initial draft, marking the metrics that form the interim plan for Phase 1 |
| 1.0 | 2027-11-27 | KESTREL ISSM | Re-dated the tailoring action 3 metric to 2028-12-31, started each metric in its producing outcome's phase, named who schedules checks before CO-1.2 exists, and approved by the AO as the interim plan |
| 1.1 | 2028-07-18 | KESTREL ISSM | The first annual review. Read all 36 metrics, set the yearly review in Section 5, and proposed six changes for the full plan |
| 1.2 | 2028-09-29 | KESTREL ISSM | Added the compliance status store and the tracking of each compliance finding to Section 4 |
| 1.3 | 2029-02-17 | KESTREL ISSM | Added the evidence completeness and quality review to Section 4 |
| 1.4 | 2029-06-22 | KESTREL ISSM | Added the review of proposed evidence-to-control mappings to Section 4 |
| 1.4.1 | 2030-06-10 | KESTREL ISSM | The 2030 annual review, with no change to the text. Version 1.0 stays the plan in force until the AO decides the full plan under C12. The review proposed CMR-2030-01 to CMR-2030-04, which went to the AO with the full plan on 2030-06-12 |
| 2.0 | 2030-07-08 | KESTREL ISSM | The full plan, approved by the AO on 2030-06-26 and in force from 2030-07-01. Holds CMR-2028-01 to CMR-2030-04, amendments A1 to A4, and CMR-2030-05. Published under condition K1, and recorded by the board in CCB-2027-206 |

---

## Purpose and Scope

This plan covers KESTREL's whole authorization boundary. That includes every KESTREL location, the fleet and ground segment, and KESTREL's AI models and agents. The ground segment and the fleet follow the same metrics as the rest, checked in the ways their equipment allows. Every outcome that schedules a check or an assessment uses the frequencies the AO approves here.

---

## 1. Monitoring Strategy and Metrics

*Traces to CO-2.1.1.*

KESTREL monitors what would change a decision. Each metric below names the decision that follows when it crosses its threshold, and the owner who makes it. A metric no decision depends on is dropped. Where a metric's tool does not exist yet, it starts in the phase shown.

| Focus Area | Metric | Producing Outcome | Threshold That Triggers Action | Owner | From |
|---|---|---|---|---|---|
| Identity | Accounts dormant 35 days and still enabled | ID-1.8 | Any | Platform Team | Phase 1 |
| Identity | Access reviews completed on time | ID-1.9 | Any review past its due date | ISSM | Phase 2 |
| Identity | Standing privileged role assignments outside break-glass | ID-4.3 | Any | Platform Team | Phase 1 |
| Identity | Break-glass account use | ID-4.6 | Any use | ISSM | Phase 1 |
| Identity | AI agent tool approvals past their expiry | ID-3.3 | Any still in use | Owning team lead | Phase 3 |
| Identity | Unused grants still in place 14 days after their removal proposal | ID-1.7 | Any | IT Operations | Phase 1 |
| Device and Infrastructure | Critical and high vulnerabilities past their VPMP deadline | DI-4.8 | Any | Owning team | Phase 1 |
| Device and Infrastructure | Unapproved configuration drift on Tier 0 or DMZ assets | DI-4.4 | Any | Platform Team | Phase 2 |
| Device and Infrastructure | Agentable hosts without a reporting EDR sensor | DI-5.4 | Any for more than 24 hours | Platform Team | Phase 1 |
| Device and Infrastructure | Assets without a resolving owner | DI-1.3 | Any for more than 14 days | Platform Team | Phase 1 |
| Device and Infrastructure | Fleet configuration drift from the manufacturer baseline | DI-4.7 | Any | Fleet Operations | Phase 3 |
| Network and Environment | Firewall running policy differing from its repository | NE-1.1 | Any for more than 1 business day | Platform Team | Phase 1 |
| Network and Environment | Public access re-enabled on a managed service | NE-2.1 | Any | Platform Team | Phase 1 |
| Network and Environment | Reachable services missing from the PPSM baseline | NE-2.12 | Any | Security Team | Phase 1 |
| Network and Environment | Rogue access points or unauthorized radios | NE-1.8 | Any | Security Team | Phase 2 |
| Network and Environment | Sessions outside the conduit model, at the IT/OT DMZ from Phase 2 and at the sites from Phase 3 | NE-1.6 | Any | Security Team | Phase 2 |
| Application | Pipeline gate overrides | AP-4.5 | Any without a recorded approval | PMO ISSE | Phase 1 |
| Application | Fielded dependencies with critical vulnerabilities past deadline | AP-5.12 | Any | Owning team | Phase 1 |
| Application | Unsigned images admitted to a cluster | AP-2.13 | Any | Platform Team | Phase 1 |
| AI | Model drift past its certified threshold | AI-9.1 | Any | ML Team | Phase 3 |
| AI | Production models with no drift check inside their window | AI-9.1 | Any | ML Team | Phase 3 |
| AI | Canary prompt failures | AI-9.5 | Any | ML Team | Phase 3 |
| AI | Agent actions outside approved scope | AI-8.7 | Any | Owning team lead | Phase 3 |
| Data | Certificates within 30 days of expiry without a renewal | DA-3.9 | Any | Platform Team | Phase 1 |
| Data | Key operations by an identity outside its role | DA-3.6 | Any | Security Team | Phase 1 |
| Detection | Tier 1 log sources silent | DE-3.1 | Any for more than 1 hour | Security Team | Phase 1 |
| Detection | Telemetry feed to the CSSP stalled | RS-1.7 | Any for more than 1 hour | Platform Team | Phase 1 |
| Detection | Time drift between the cloud and the data center | DE-3.4 | More than 1 second | Platform Team | Phase 1 |
| Response | Incidents acknowledged within the IRP's deadlines | RS-2.5 | Below 95 percent in a month | ISSM | Phase 2 |
| Recovery | Tier 1 backup jobs missed or failed | RC-1.6 | Any | Each backup job's owning team, escalated to the Platform Team lead | Phase 1 |
| Recovery | Tier 1 systems in the backup coverage baseline with no matching job, or with no restore test inside its window, from 2030-07-01 | RC-1.7 | Any | Platform Team | Phase 2 |
| Recovery | Restore tests failed | RC-3.2 | Any | Platform Team | Phase 2 |
| Recovery | Restore results outside their recovery objective with no disposition after 30 days | RC-3.2 | Any | Program manager | Phase 2 |
| Governance | Expired exceptions still in effect | GV-2.2 | Any | ISSM | Phase 1 |
| Governance | Accounts with lapsed training or rules of behavior still enabled | GV-2.3 | Any | Platform Team | Phase 1 |
| Governance | CCSD tailoring action 3's date | GV-5.10 | The replacement payload processing workstation not fielded by 2028-12-31 | PMO ISSE | Phase 1 |
| Governance | CCSD tailoring action 6's annual review | GV-5.10 | Review not held within 30 days of its anniversary | PMO ISSE | Phase 1 |
| Risk | POA&M milestones overdue | RK-1.8 | Any | ISSM | Phase 1 |
| Risk | Risk acceptances within 30 days of expiry | RK-1.4 | Any without a renewal decision | ISSM | Phase 1 |
| Compliance | Hosts not scanned in their scan window | CO-1.2 | Any | Platform Team | Phase 2 |
| Compliance | Evidence gaps for controls in the next assessment cycle | CO-1.3 | Any 30 days before the cycle | ISSOs | Phase 1 |

**Ground segment and fleet.** Fleet equipment is never actively scanned in flight. Its metrics come from the passive sensors and from checks in maintenance windows or on landed aircraft.

---

## 2. Monitoring and Assessment Frequencies

*Traces to CO-2.1.1.*

**Monitoring frequencies.** *Traces to CO-1.2.1.* Automated Technical Control Compliance Monitoring (`CO-1.2`) schedules the cloud, container, host, and fleet checks from this table. Its [schedule](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/schedule.yaml) names each surface's row, and a check fails when a surface's frequency differs from its row here. Each owning team schedules the other checks in its own tool at these frequencies.

| Check | Frequency |
|---|---|
| Configuration and policy checks in the cloud | Continuous, with results every 24 hours |
| Firewall policy comparison | On every pipeline run, and every 24 hours |
| Authenticated vulnerability scans of on-premises hosts | Every 7 days |
| Container and benchmark checks | On every build, and every 24 hours on running clusters |
| Log source health and telemetry to the CSSP | Every 5 minutes |
| Dormancy | Every 24 hours |
| Fleet baseline checks | In each maintenance window, and on each landed aircraft before its next flight |
| POA&M milestones and risk acceptances | Every month |

**Assessment frequencies.** Every control is assessed at least once in a three-year cycle, with a third of the families each year. Controls that change often or protect High integrity are assessed more often. The SCA runs the independent assessments. The ISSOs self-assess between them in Jira.

| Control Family | Assessment Frequency | Basis for the Tier |
|---|---|---|
| SC, for the key, signing, and datalink controls | Every quarter | They protect CCSD rows 6, 10, and 13, whose failure could put commands or code on an aircraft |
| AC and IA, for privileged access | Every quarter | Privileged access decays fast, and its failure is severe |
| CM and SI, for configuration and flaw remediation | Every quarter by self-assessment, and in Year 2 by the SCA | They change with every release |
| AC, IA, AU, PE, PS, and PT | Year 1 of each cycle | Access and accountability, assessed together |
| CM, SI, RA, SA, SR, MA, and MP | Year 2 of each cycle | Configuration, flaws, and the supply chain |
| CP, IR, AT, PL, PM, and CA | Year 3 of each cycle | Plans, readiness, and program management |
| SC, apart from the key, signing, and datalink controls | Year 1 of each cycle | Boundary and transmission protection |
| Inherited controls | When each provider's assessment renews | Accepted on the provider's current assessment under Inherited Control Validation (`GV-5.12`) |

The first three-year cycle started on 2029-07-01, as the [assessment calendar](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/assessments.yaml) holds it. The cycle does not restart on a later ATO decision, so no control waits longer for its assessment. Version 1.4.1 said the first cycle starts after the ATO decision on 2029-06-30, the date that decision was then due. No decision came by then, and amendment A3 holds the start at 2029-07-01.

The Security Team has confirmed it can staff these frequencies. A frequency nobody can resource is raised before approval, never missed afterward.

---

## 3. Security Status Reporting

*Traces to CO-2.1.1.*

| Recipient | Cadence | Content | Out-of-Cycle Trigger |
|---|---|---|---|
| AO | Monthly in summary | Metrics against thresholds, open POA&M items by severity, and accepted risks | Any threshold breach on a CCSD row rated High, namely rows 6, 8, 10, and 13 |
| AO | Quarterly in full | The summary, plus assessment results, POA&M milestone status, and authorization status under GV-5.10 | A reauthorization trigger under GV-5.10 |
| Program manager | Monthly | The AO's summary, plus schedule effects of open findings | Any item the AO is told of out of cycle |
| Steering committee | Monthly | The posture dashboard, the risk register, and exception trends each quarter | A finding that needs a decision above the Configuration Control Board |
| PMO ISSE | Weekly | Pipeline gate results, and findings against the security design | A gate override, or a finding that changes the SADD |
| CSSP | Continuous | All telemetry, through Splunk | A stalled feed |

**Filing the monthly summary.** Each monthly summary to the AO is its own record in eMASS, filed in the evidence repository beside that month's POA&M review. It states the metrics breached, open POA&M items by severity, accepted risks, and each authorization condition. It also reports each component's test traffic standing from the [open board conditions register](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/board-conditions.yaml), as condition C4 of IATT-2028-EXT2 reads. A summary is kept as sent, and a correction to it is filed beside it as its own dated record, as condition C5 of IATT-2028-EXT2 reads. A check fails any month that has ended without its summary.

**One picture for the AO.** The ISSM builds every AO report from the Splunk posture dashboard and eMASS, not from each tool's own report. The quarterly report is also the authorization status report under Periodic Authorization Status Reporting (`GV-5.10.3`). The AO therefore receives one consistent picture.

**Reporting at once.** The ISSM tells the AO within one business day when any of these occur:

- A threshold breach on CCSD row 6, 8, 10, or 13
- A reauthorization trigger, such as a new interconnection or a slip of CCSD tailoring action 3's date
- An assessment cycle slipping by more than 30 days

---

## 4. Monitoring and Assessment Procedures

*Traces to CO-2.1.1.*

**Who runs each monitor.** The Platform Team operates the scanning and configuration tools, ACAS, Defender for Cloud, and Azure Policy. The Security Team reads every result in Splunk and reviews each finding. Fleet Operations runs the fleet checks in maintenance windows. Nobody reviews a monitor they operate.

**From failed check to finding.** A failed check opens a Jira Service Management ticket to the asset's owning team. The ticket carries the VPMP deadline for its severity. A finding that will miss its deadline becomes a POA&M item in eMASS before the deadline passes. Plan of Action and Milestones (`RK-1.8`) governs it. An ISSO closes a finding only after verifying the fix by the original check.

**One compliance status store.** *Traces to CO-1.2.1, CO-1.2.2, and CO-1.2.3.* Every hour, the last step of the configuration drift job takes each evaluation's machine-readable result into one store. The store keys each result to the asset and the baseline it was checked against. It reads Azure Policy states, compliant and not, and the STIG checklists the ISSOs accepted in STIG Manager, and it can also read OpenSCAP ARF, kube-bench, and fleet results entered by hand. An asset in the inventory with no result inside its surface's window reads stale, so a scanner that stops reporting never shows a clean view. A rule that passed and now fails, or a newly covered rule that fails, alerts the asset's owning team. A rule that keeps failing raises nothing new. Fleet drift alerts the owner and stops there, with no automated correction.

**Tracking each finding.** Every non-compliant finding goes into the [compliance finding register](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/findings.yaml) and ends as fixed, deviated, or accepted. Its deadline is the configuration monitoring deadline for its severity. A fix is verified by an ISSO through a rescan. A deviation cites its entry in a register the policy exception index lists, and an acceptance cites a granted risk acceptance. A finding that will miss its deadline binds to the POA&M item that owns it, and the register holds no milestones of its own. ASD STIG findings in fielded applications stay with STIG Risk Tracking (`AP-5.2`).

**Evidence.** Every result is filed in the program evidence repository, held in immutable Blob storage, under Compliance Evidence Collection and Retention (`CO-1.3`). Each artifact is tagged to its control and outcome. Fleet and OT evidence is entered by hand after each maintenance window.

**Checking the evidence first.** *Traces to CO-1.3.3.* At least 30 days before each cycle in the assessment calendar opens, an ISSO runs the [completeness report](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/completeness.py) for the cycle's controls. It lists controls with no evidence apart from controls whose evidence has passed its window. A missing control is a collection gap, sent to the activity that should have filed, and a stale one is a cadence problem, sent to the cycle that should have run. Automation cannot tell whether a record shows what it is tagged as showing, so the ISSO then samples at least five of the cycle's records by hand. A record that does not show its control becomes a follow-up task. Each review is filed in [`quality.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/quality.yaml), and a check fails a cycle whose review is late. The first reviews fall due 2029-06-01, ahead of the cycles opening on 2029-07-01.

**Mapping new evidence to controls.** *Traces to CO-1.3.5.* Until the compliance review assistant enters use, the ISSOs tag each new evidence record to its controls and read the completeness report by hand. The assistant's procedure below applies only from the day AIUC-006 enters use with a Certification to Field record, as [`use-cases.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml) shows. From then, the assistant reads each new evidence record and each control the record does not yet show. It runs as the alert triage assistant's evidence-mapping task, through the AI gateway, and proposes each control a record demonstrates with a quoted passage. A proposal that cites nothing in its request is dropped before anyone reads it. An ISSO accepts or rejects every proposal within 30 days, and only an accepted proposal adds a control to the record's tags. The proposals and decisions are filed in [`mapping.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/mapping.yaml), and a [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/mapping.py) fails a decision by anyone else, or an accepted proposal whose control the record still lacks. The assistant never judges whether a control is satisfied, which remains the SCA's call.

**Feeding each assessment.** The ISSM hands the SCA the monitoring results for the cycle's controls. The SCA's Security Assessment Plan then tests what monitoring does not already show, rather than repeating it.

---

## 5. Trend Analysis and Cadence Adjustment

*Traces to CO-2.1.3.*

**When and who.** The ISSM and the PMO ISSE analyze the monitoring results as a whole every six months. The full plan took effect on 2030-07-01, so the first analysis falls due on 2030-12-31, six months from that date. Each analysis, and each yearly review of this plan, is recorded in [`reviews.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/conmon/reviews.yaml). A check fails when a review or an analysis falls overdue.

**What they look for.**

- A metric or frequency whose findings nobody acts on, which is dropped or retuned
- A finding learned from an audit, an incident, or a vendor notice, which shows a missing metric
- Several clean cycles in a row, which justify a longer interval
- Repeated findings in one place, which justify a shorter interval

Relaxing a frequency is as legitimate as tightening one. Each proposed change goes to the AO for approval under Periodic Review and Revision, and nothing changes until the AO approves it.

**The yearly review.** The ISSM and the PMO ISSE also read every metric against its producing outcome each year, as built. Each review's result, the changes it proposed, and the AO's decision on each change are recorded in [`reviews.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/conmon/reviews.yaml). The latest yearly review was held on 2030-06-10, so the next falls due on or before 2031-06-10.

---

## Appendix: Live Records

**Monitoring Trend Analysis Record** *(CO-2.1.3)*: Each analysis's and each yearly review's date, the results reviewed, the changes proposed, and the AO's decision on each, held in [`tools/conmon/reviews.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/conmon/reviews.yaml).

---

## Approval

**Reviewed By:** The ISSM, and the program manager as system owner.

**Approved By:** The AO, as the full Continuous Monitoring Plan, version 2.0, under condition C12 of IATT-2028-EXT2, in [`decision-c12-conmon-plan.md`](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/decision-c12-conmon-plan.md). Decision [CCB-2027-206](Configuration-Control-Board-Decision-Log) records it. The AO approved version 1.0 as the interim plan on 2027-11-27, which [CCB-2027-049](Configuration-Control-Board-Decision-Log) records.

**Approval Date:** 2030-06-26, effective 2030-07-01.

A later change to version 2.0 goes to the AO under Periodic Review and Revision below, and nothing changes until the AO approves it. The AO decides each such change within 15 working days of receipt.

---

## Periodic Review and Revision

**Review Cadence:** Annually, as a floor. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/conmon/check.py) in the Validate infrastructure workflow holds the plan to the SIP, the CCSD, and the SCTM on every change.

**Revision Triggers:**
- The trend analysis proposes a change the AO approves
- A finding from an audit, an incident, or a vendor notice shows a missing metric
- The AO retailors the control set, arriving through a new SCTM version
- A significant change to the system or its boundary, such as a new spoke or the fleet's integration in Phase 3
- A product substitution recorded in the Security Implementation Plan, for any tool this document names
