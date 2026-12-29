> **Notional system.** KESTREL is fictional. This page stands in for the ongoing authorization procedure in KESTREL's self-hosted Confluence. Its triggers come from the [trigger criteria](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/triggers.yaml), and a check in the Validate infrastructure workflow holds them to the Security Impact Analysis intake, the CCSD, and the authorization record.

# KESTREL Ongoing Authorization

This page sets out how KESTREL keeps its authorization current between decisions. It covers two things: which changes, findings, and dates need the AO, and the status report the AO receives each quarter. It carries out the design decisions for Ongoing Authorization (`GV-5.10`) in the [Governance section of the SADD](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/11-governance.md).

**NIST Control Mapping:** CA-6 (partial), held through GV-5.10.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| Procedure Version | 1.2 |
| Date | 2030-08-31 |
| Prepared By | Marcus Oyelaran, ISSM |
| Agreed By | The government AO, for the interim authorization to test of 2028-02-04 |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 1.0 | 2028-03-01 | ISSM | Agreed the reauthorization triggers with the AO, and set the quarterly status report |
| 1.1 | 2029-02-17 | ISSM | Added the authorization posture dashboard in Section 3 |
| 1.1.1 | 2030-07-23 | ISSM | The first review since version 1.1, held on 2030-07-23 under POAM-2030-021. The triggers and the quarterly report still hold under IATT-2028-EXT2, so no text changed |
| 1.1.2 | 2030-08-30 | ISSM | Recorded that ATO-2030 of 2030-08-30 ended the interim authorization to test, and that the posture in Section 3 now reads the conditions of ATO-2030. No criterion changed |
| 1.2 | 2030-08-31 | ISSM | Added Section 4, the procedure for ending the authorization and decommissioning KESTREL, which SABER 2.0 added as GV-5.10.4 (CCB-2027-217). No trigger or report changed |

---

## 1. Reauthorization Trigger Criteria

*Traces to GV-5.10.2.*

The ISSM and the AO agreed these criteria in advance, so nobody decides after the fact whether a change needed the AO. Each criterion is written as a change an engineer recognizes, and each takes one of three responses:

- **Reauthorization:** the ISSM tells the AO within one business day of learning of it. The change does not take effect until the AO amends the authorization, issues a new one, or refuses.
- **Notification:** the ISSM tells the AO within one business day, and the AO decides whether to call for reauthorization.
- **None:** the change keeps its own record, and the next quarterly status report lists it.

<!-- triggers:start -->
**Reauthorization**

| Trigger | Kind | How it is detected | Due | Flagged by the intake |
|---|---|---|---|---|
| A new interconnection | System change | The intake's interconnections element, and every SIA record | Not applicable | Yes |
| A new partner nation | System change | The ISSM, on every SIA record and every draft partner agreement | Not applicable | Yes |
| A new payload vendor | System change | The ISSM, on every SIA record and every new supplier in the supplier register | Not applicable | Yes |
| A new foundation model | System change | The ISSM, on every SIA record, and the AI Component Catalog's review | Not applicable | Yes |
| A new AI use case, or a model released outside its approved envelope | System change | The AI/ML Governance Review Board, and every SIA record | Not applicable | Yes |
| A move to a new cloud region, provider, or impact level, or a new operating site | System change | The intake's boundary element, and every SIA record | Not applicable | Yes |
| A fielded aircraft, a live mission, or a release to partners or the IL6 enclave before the ATO | System change | tools/authorization/check.py, which fails an aircraft flow not limited to the test assets | Not applicable | Yes |
| A change the Security Impact Analysis finds significant | System change | The ISSM's significance determination on each SIA record | Not applicable | No |
| A new authorizing official | System change | The program manager, on notice from the parent organization | Not applicable | No |
| A change to the CCSD's information types | Categorization change | The intake's information types element, on any change to the CCSD | Not applicable | Yes |
| A rise in any objective's categorization level | Categorization change | tools/authorization/check_categorization.py, which fails on a CCSD revision until the categorization is reassessed | Not applicable | Yes |
| An authorization condition past its due date, or a POA&M item behind one scheduled to finish after it | Finding | tools/authorization/check.py, and the monthly POA&M review | Not applicable | No |
| A slip of the payload processing workstation's replacement past 2028-12-31 | Elapsed interval | The Continuous Monitoring Plan's tailoring action 3 metric | 2028-12-31 | Yes |
| The authorization reaching its end date | Elapsed interval | The ISSM, from the authorization record | 2031-08-31 | No |

**Notification**

| Trigger | Kind | How it is detected | Due | Flagged by the intake |
|---|---|---|---|---|
| A new spoke | System change | The intake, on a file added under infra/landing-zone/spokes | Not applicable | Yes |
| Activating the alternate site | System change | The incident lead's activation under the Contingency Plan | Not applicable | Yes |
| A control the authorization rested on replaced, removed, or moved to a different provider | System change | The ISSM, on every SIA record touching the controls element | Not applicable | Yes |
| A monitoring threshold breach on CCSD row 6, 8, 10, or 13 | Finding | Splunk, against the Continuous Monitoring Plan's thresholds | Not applicable | No |
| Specific and credible threat information that KESTREL is being targeted | Finding | The CSSP's directives over F31, and the Security Team's vetting | Not applicable | No |
| A fielded model failing an adversarial re-test | Finding | The model's AI Cyber T&E record | Not applicable | No |
| Tailoring action 6's annual review | Elapsed interval | The Continuous Monitoring Plan's tailoring action 6 metric | 2028-10-16 | Yes |

**None**

| Trigger | Kind | How it is detected | Due | Flagged by the intake |
|---|---|---|---|---|
| A standard application release that touches no authorization element | System change | The intake's standing class, with the merge request as its record | Not applicable | No |
| Retraining inside a model's approved data, architecture, and evaluation envelope | System change | The continuous training pipeline's standing class, once it is built | Not applicable | No |
| Any other change the Security Impact Analysis finds not significant | System change | The ISSM's significance determination on each SIA record | Not applicable | No |
<!-- triggers:end -->

**Where engineers meet them.** Every merge request runs the Security Impact Analysis intake, which flags the triggers its paths signal and lists the rest for the ISSM to judge on each record. The intake's trigger list must match the criteria marked for it here, and the workflow check fails if the two differ. Service desk changes, including fleet maintenance, enter the same intake. The [Configuration Management Plan](Configuration-Management-Plan), Section 2, points change owners to this page.

**Dates.** Three criteria are dates, and each is checked against the record it comes from. Tailoring action 3's date comes from the CCSD, tailoring action 6's review falls a year after the AO approved it, and the interim authorization to test ends at the ATO decision. The Continuous Monitoring Plan watches the first two, so the ISSM warns the AO before each date, not after it.

**Reuse.** The same criteria decide when the PMO ISSE reissues the package accuracy attestation and when the categorization is reassessed. A criterion met during a reauthorization already under way joins that action rather than starting a second one.

**Review.** The ISSM and the AO review the criteria each year, first by 2029-02-04, the anniversary of the authorization they were agreed for. A review comes sooner after a new kind of change appears that no criterion names, or after the AO overrules a response. A change to a criterion marked for the intake changes the intake's list in the same merge request.

---

## 2. Quarterly Authorization Status Report

*Traces to GV-5.10.3.*

**Cadence and delivery.** The ISSM reports to the AO by the last day of each quarter, first by 2028-03-31. The report goes through eMASS. It is also the full quarterly report under the [Continuous Monitoring Plan](Continuous-Monitoring-Plan), Section 3, so the AO receives one picture rather than two.

**What it covers.** Each report covers five things:

1. The authorization's standing and the time left before it ends
2. Each condition, with the POA&M item it rests on and whether that item still finishes in time
3. Each change assessed since the last report, with the trigger it met, if any
4. The dated triggers that fall within the next year
5. The controls whose status moved in the quarter, and any whose move bears on the decision

The report leads with exceptions. A condition off track, a trigger met, or a control that moved against the decision comes first, and everything on track is a table entry.

**How it is built.** The ISSM drafts it with [`status_report.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/status_report.py). The script reads the authorization record, the POA&M, the trigger criteria, the evidence filed in the quarter, and the Security Impact Analysis records not yet reported. The ISSM then adds the monthly continuous monitoring summaries and writes the determination. From Phase 3, the conditions and the controls touching the basis come from the authorization posture in Section 3 instead.

**After it is sent.** The ISSM marks each reported Security Impact Analysis record with the report's cycle, so no record is reported twice or missed. The report is filed as the cycle's record in the evidence repository, and the cycle's issue on the board closes with it.

---

## 3. Authorization Posture

*Traces to GV-5.10.1.*

**What it answers.** Between decisions, the ISSM must know whether each condition of the authorization still holds, and whether each control the decision rested on still holds. The [posture](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/posture.py) answers both from what continuous monitoring already produces, recomputing none of it.

**What it reads.** For each condition, it reads the authorization record and the POA&M item the condition rests on. It shows the item's next milestone and the margin between the item's completion and the condition's due date. For each control KESTREL implements, it reads the SCTM status, the open POA&M items, the open risk register entries, the open compliance findings, and the date the newest evidence stays current until.

**What it flags.** A condition is at risk when its item is delayed or finishes after the condition is due. A control touches the basis when it has an open POA&M item, an open risk above its tolerance tier, or no evidence record. A flag is a question for the ISSM, who judges it against the trigger criteria in Section 1. The answer is a reauthorization trigger, an entry in the next status report, or neither.

**Where it is read.** The ISSM reads the [authorization posture dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/authorization-posture.yaml) in Splunk, which judges evidence age and milestone dates against the current day. Only Splunk's administrators and the Security Team's and the CSSP's readers may open it. The tables below come from the same rows, so the page and the dashboard cannot disagree.

<!-- posture:start -->
**Conditions** (generated from the authorization record and the POA&M):

| Condition | Owner | Due | POA&M item | Next milestone | Item completes | Margin in days | Standing |
|---|---|---|---|---|---|---|---|
| A1 | Program Office | 2030-10-31 | POAM-2028-004 | Send the government AO, from Dana Whitfield, program manager, the executed contract action that funds the 240 modeling hours, or the named people with their hours and the work they drop, 2030-09-13 | 2030-10-31 | 0 | At risk |
| A2 | Platform Team | 2030-09-30 | POAM-2028-005 | File the TM-001 re-run in the threat model register and its risk tracking, with each of the eleven findings' status and date, 2030-09-30 | 2030-09-30 | 0 | At risk |
| A3 | Security Team | 2030-09-30 | None | None | Not applicable | Not applicable | On track |
| A4 | Platform Team | 2030-09-30 | POAM-2030-027 | Put a measure in place that stops the TPF-2030-001 replay from outside the performer's confirmed egress range, and file its record, 2030-09-13 | 2030-09-30 | 0 | On track |
| A5 | Security Team | 2030-09-30 | None | None | Not applicable | Not applicable | On track |
| A6 | SCA | 2030-09-26 | None | None | Not applicable | Not applicable | On track |
| A7 | Security Team | 2031-08-31 | None | None | Not applicable | Not applicable | On track |
| A8 | Program Office | 2030-12-18 | POAM-2030-006 | Confirm on the live system each open condition on a mission data component, in the order tools/authorization/board-conditions.yaml ranks them, 2030-10-31 | 2030-12-18 | 0 | On track |
| A9 | Security Team | 2030-12-31 | None | None | Not applicable | Not applicable | On track |
| A10 | Security Team | 2030-10-31 | None | None | Not applicable | Not applicable | On track |
| A11 | Platform Team | 2030-11-30 | None | None | Not applicable | Not applicable | On track |
| A12 | Program Office | 2030-09-15 | None | None | Not applicable | Not applicable | On track |
| A13 | Security Team | 2030-09-30 | None | None | Not applicable | Not applicable | On track |
| A14 | Security Team | 2031-08-31 | None | None | Not applicable | Not applicable | On track |
| A15 | Security Team | 2031-08-31 | None | None | Not applicable | Not applicable | On track |
| A16 | Platform Team | 2030-12-31 | None | None | Not applicable | Not applicable | On track |
| A17 | Security Team | 2030-09-30 | None | None | Not applicable | Not applicable | On track |
| A18 | Security Team | 2030-10-31 | None | None | Not applicable | Not applicable | On track |
| A19 | Security Team | 2030-11-30 | None | None | Not applicable | Not applicable | On track |
| A20 | Program Office | 2031-07-15 | None | None | Not applicable | Not applicable | On track |

**Controls touching the basis** (38 of the 372 controls KESTREL implements):

| Control | SCTM | Open POA&M items | Open risks | What touches it |
|---|---|---|---|---|
| AC-3 | System-Specific, partially implemented | POAM-2029-001 | RISK-2028-005 RISK-2029-101 | open POA&M item, risk above tolerance |
| AC-6 | System-Specific, implemented | POAM-2030-032 POAM-2030-037 | RISK-2029-101 RISK-2029-103 RISK-2030-014 | open POA&M item, risk above tolerance |
| AC-6(5) | System-Specific, implemented | POAM-2030-032 | None | open POA&M item |
| AU-12 | System-Specific, partially implemented | POAM-2030-043 | RISK-2030-016 | open POA&M item, risk above tolerance |
| AU-6 | Hybrid, implemented | POAM-2030-043 | RISK-2030-016 | open POA&M item, risk above tolerance |
| CA-2 | System-Specific, partially implemented | None | RISK-2030-008 RISK-2030-011 | risk above tolerance |
| CA-2(2) | System-Specific, partially implemented | None | RISK-2030-001 | risk above tolerance |
| CA-5 | System-Specific, implemented | POAM-2030-042 POAM-2030-044 POAM-2030-049 | RISK-2030-003 RISK-2030-012 | open POA&M item, risk above tolerance |
| CA-7 | System-Specific, implemented | POAM-2030-018 | RISK-2028-011 | open POA&M item, risk above tolerance |
| CA-8 | System-Specific, partially implemented | None | RISK-2030-001 RISK-2030-011 | risk above tolerance |
| CA-8(1) | System-Specific, partially implemented | None | RISK-2030-001 | risk above tolerance |
| CM-2(7) | System-Specific, partially implemented | None | None | no evidence record |
| CM-3 | System-Specific, implemented | None | RISK-2028-011 | risk above tolerance |
| CM-4(2) | System-Specific, implemented | POAM-2030-005 POAM-2030-006 | RISK-2028-011 RISK-2030-011 | open POA&M item, risk above tolerance |
| CM-6 | System-Specific, partially implemented | POAM-2030-023 POAM-2030-037 POAM-2030-045 POAM-2030-046 POAM-2030-047 POAM-2030-048 | RISK-2030-009 RISK-2030-014 | open POA&M item, risk above tolerance |
| CM-7 | System-Specific, partially implemented | None | RISK-2029-102 | risk above tolerance |
| CM-7(5) | System-Specific, implemented | POAM-2030-034 POAM-2030-041 | RISK-2030-015 | open POA&M item, risk above tolerance |
| CP-10 | System-Specific, partially implemented | None | RISK-2028-001 RISK-2030-004 | risk above tolerance |
| CP-7 | System-Specific, implemented | None | RISK-2028-001 | risk above tolerance |
| IA-3 | System-Specific, implemented | POAM-2029-001 | RISK-2028-005 | open POA&M item |
| IA-5 | System-Specific, partially implemented | None | RISK-2029-103 | risk above tolerance |
| IR-2(3) | Hybrid, partially implemented | POAM-2030-050 | None | open POA&M item, no evidence record |
| PL-1 | System-Specific, implemented | POAM-2030-022 POAM-2030-047 | None | open POA&M item |
| PL-2 | System-Specific, implemented | None | RISK-2030-011 | risk above tolerance |
| RA-3 | System-Specific, partially implemented | POAM-2028-004 POAM-2028-005 POAM-2030-042 | RISK-2028-003 RISK-2028-004 RISK-2028-010 | open POA&M item, risk above tolerance |
| RA-5 | System-Specific, partially implemented | POAM-2030-023 | None | open POA&M item |
| RA-7 | System-Specific, implemented | POAM-2030-045 POAM-2030-046 POAM-2030-047 POAM-2030-048 POAM-2030-049 | None | open POA&M item |
| RA-9 | System-Specific, implemented | POAM-2030-002 | RISK-2030-002 RISK-2030-012 | open POA&M item, risk above tolerance |
| SA-11 | System-Specific, implemented | POAM-2030-002 POAM-2030-013 POAM-2030-014 POAM-2030-015 POAM-2030-016 | RISK-2028-010 RISK-2030-002 RISK-2030-003 RISK-2030-012 | open POA&M item, risk above tolerance |
| SA-15 | System-Specific, partially implemented | POAM-2028-004 POAM-2028-005 POAM-2030-042 | RISK-2028-003 RISK-2028-004 | open POA&M item, risk above tolerance |
| SC-13 | System-Specific, partially implemented | POAM-2030-036 | None | open POA&M item |
| SC-23 | System-Specific, implemented | POAM-2029-002 POAM-2030-027 | RISK-2028-006 RISK-2030-013 | open POA&M item, risk above tolerance |
| SC-28(1) | System-Specific, implemented | POAM-2030-035 POAM-2030-040 | None | open POA&M item |
| SC-8(1) | System-Specific, partially implemented | POAM-2030-036 | None | open POA&M item |
| SI-10 | System-Specific, implemented | POAM-2030-015 POAM-2030-016 POAM-2030-017 | RISK-2029-102 RISK-2030-003 | open POA&M item, risk above tolerance |
| SI-3 | System-Specific, implemented | POAM-2030-041 | RISK-2030-015 | open POA&M item, risk above tolerance |
| SI-4 | Hybrid, implemented | POAM-2030-037 POAM-2030-043 | RISK-2030-014 RISK-2030-016 | open POA&M item, risk above tolerance |
| SI-4(2) | System-Specific, implemented | POAM-2030-041 | RISK-2030-015 | open POA&M item, risk above tolerance |
<!-- posture:end -->

---

## 4. Authorization Termination and Decommissioning

*Traces to GV-5.10.4.*

This section sets out what KESTREL does when its authorization ends. Three events start it: (1) the AO denies or withdraws the authorization, (2) ATO-2030 expires with no new decision, or (3) the program manager retires the system. The AO's decision sets the pace. A denial or withdrawal names what must stop at once and what may wind down, while a planned retirement follows a schedule the program manager approves through the Configuration Control Board.

The ISSM runs the procedure in four steps. First, operations stop or wind down as the decision directs, starting with mission data flows and any interface a partner relies on. Second, the owner of each agreement in the [interconnection register](Interconnection-Agreement-Register) gives its partner the notice the agreement requires, and the connection is terminated. The register records the date of each termination. Third, the authorization package, the POA&M, the risk register, and the evidence records are preserved for their retention periods under the Data Management Plan, and the audit logs for theirs under the Configuration Management Plan's Section 13. Fourth, each component is decommissioned under the Configuration Management Plan's decommissioning procedure (Section 3), which purges or destroys its media, revokes its identities and certificates, and runs the residue check.

The ISSM records each step with its date and reports completion to the AO. The CCSD and the SSP are then marked retired rather than deleted, so the record of what was authorized survives the system.

## Periodic Review and Revision

- **Trigger criteria:** each year with the AO, and when a new kind of change appears or the AO overrules a response
- **Status report:** with the Continuous Monitoring Plan's annual review, since the two share one report
- **Any section:** a change of authorizing official, or the ATO decision, which carries these criteria forward or replaces them
