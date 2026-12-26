> **Notional system.** KESTREL is fictional. This page stands in for the POA&M procedure in KESTREL's self-hosted Confluence, and for the POA&M eMASS holds. Its names and decisions are invented to show a completed procedure.

# KESTREL Plan of Action and Milestones (POA&M)

This procedure sets how KESTREL records each weakness it will fix, tracks the fix against dated milestones, and closes it only on proof. The POA&M itself lives in eMASS. This page sets the rules every item follows, and its item table mirrors the eMASS export.

**NIST Control Mapping:** CA-5 (partial) and PM-4 (partial), held through RK-1.8.

**How it is kept.** The register is [`poam.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/poam.yaml), which stands in for the eMASS export. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/check.py) in the Validate infrastructure workflow holds every item to this procedure, and the item table below is [generated](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/wiki.py) from the register. Once the first item is opened, the OSCAL POA&M is built for the authorization package, and the workflow fails until it is.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| Procedure Version | 1.3 |
| Date | 2030-05-12 |
| Prepared By | KESTREL ISSM |
| Approved By | Configuration Control Board, chaired by the chief engineer |
| Source SADD Version | 1.0 |
| Source SIP Version | 0.18 |
| Classification / Handling | CUI |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 1.0 | 2027-12-02 | KESTREL ISSM | Initial procedure, approved by the Configuration Control Board |
| 1.1 | 2027-12-03 | KESTREL ISSM | Required the closing ISSO to hold an appointment letter in force on the closure date, now that the ISSOs are appointed, under decision CCB-2027-053 |
| 1.2 | 2029-06-22 | KESTREL ISSM | Added the monthly consistency review to Section 2 |
| 1.3 | 2030-05-12 | KESTREL ISSM | Set in Section 2 how the monthly summary to the AO is drafted and filed from 2030-01, under CCB-2027-202 |

---

## Purpose and Scope

The POA&M holds every weakness KESTREL intends to fix, whatever found it and wherever it sits, in the cloud, the data center, the alternate site, or the fleet. A weakness KESTREL will carry instead goes through Risk Acceptance Process (`RK-1.4`), not here. A finding that is both fixed in part and accepted in part carries an entry in each.

The ATO's conditions are tracked here too, so authorization condition tracking reads this plan rather than keeping a second register. The risk register (`RK-1.3`) records the risk each weakness poses, and this plan records the fix.

---

## 1. Opening an Item

*Traces to RK-1.8.1.*

**When an item is opened.** The ISSM opens an item in eMASS for each weakness KESTREL will fix, from any of these sources:

- The Security Assessment Report. Every SAR weakness gets an item or a risk acceptance.
- A penetration test, an AI Cyber T&E report, an inspection, or an audit
- Continuous monitoring and STIG findings, once a finding will not close within its normal process
- A finding that will miss its VPMP deadline, opened on or before that deadline so the slip is planned rather than discovered
- A CSSP directive KESTREL cannot meet by its compliance date
- A requirement gap in the requirement register with no owner, under the Compliance Program Plan

**What every item holds.** Each item carries the fields CA-5 names, so an assessor can read the plan without asking:

- The weakness, in one sentence, and the source finding's identifier
- How it was found, by scan, test, inspection, or review
- The controls it bears on
- Its severity on the VPMP's scale
- The owning team, which is accountable for the fix
- The resources the fix needs, in staff time and money
- Dated milestones, ending on or before the scheduled completion date

---

## 2. Milestone Monitoring and Reporting

*Traces to RK-1.8.2.*

**The monthly review.** The ISSM reviews every open item each month, through a recurring issue on the board. The review confirms each milestone due that month was met, and that the owner expects to meet the next one.

**Escalating a slip.** An owner who will miss a milestone tells the ISSM before its date, not after. The ISSM records the change as a rebaseline, with the new date and the reason, and marks the item Delayed if its scheduled completion moves. A missed interim milestone with an unchanged completion date is treated as a slip, since it usually hides one. An item tied to an authorization condition is escalated on the authorization's terms, under Ongoing Authorization (`GV-5.10`).

**Reporting.** Open items go to the AO by severity in the monthly summary, and milestone status in the quarterly report, under the Continuous Monitoring Plan's reporting section. Rebaselines appear in the quarterly milestone status. From 2030-01, the ISSM drafts the monthly summary at the month's review with [`monthly_summary.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/monthly_summary.py) and files it beside the review as its own record, on or before the month's last day. Condition C5 of the AO's decision on IATT-2028-EXT requires it, and a check fails any month that has ended without its summary.

**The consistency review.** *Traces to RK-1.8.4.* Before each monthly review, the compliance review assistant compares every open item with its related records. These are the items that share its controls, the files it names, the risk register entries that cite it, and the last monthly review. It runs as the alert triage assistant's poam-consistency task, through the AI gateway. It flags each place where two records disagree, such as a milestone date the risk register reports differently or a fix already merged for an item still open, and quotes both records. The ISSM routes each flag to the item's owning team, which accepts or rejects it within 30 days. An accepted flag changes the item only through a rebaseline or a correction that names the flag. The flags and decisions are filed in [`consistency.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/consistency.yaml), and a [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/consistency.py) fails a correction that cites no accepted flag.

---

## 3. Closure Verification

*Traces to RK-1.8.3.*

**Who closes an item.** An ISSO outside the owning team closes an item, never the owner. The ISSO must hold an appointment letter in force on the closure date, under the Governance Program Charter's appointment register, and the check confirms it.

**How the fix is verified.** The ISSO retests by the method that found the weakness, so a scan finding is rescanned and a test finding retested. The owner's statement that the fix is in place is not enough.

**Where the proof goes.** The closure evidence is filed in the program evidence repository, under Compliance Evidence Collection and Retention (`CO-1.3`), and the item links it. Where the fix changed how a control is implemented, the SSP is updated through its periodic review.

---

## 4. Items

<!-- items:start -->
| Item | Weakness | Source | Controls | Severity | Owner | Next milestone | Scheduled completion | Status | Risk register entry |
|---|---|---|---|---|---|---|---|---|---|
| POAM-2028-001 | The CSSP's analysts share the VDI address range with every other host pool, so no firewall rule can admit them to Splunk without admitting the other pools too | Requirement gap, CCB-2027-070, the interconnection review's open finding | SC-7, AC-17 | Medium | Platform Team | None | 2028-06-30 | Completed | None |
| POAM-2028-002 | US Gov Arizona lacks the GitLab and Artifactory backups, a circuit path to a hub, and a copy of the OpenTofu state, so the cloud spokes could not be rebuilt there | Requirement gap, SIP 0.28, RC-3.3's rebuild prerequisites | CP-7, CP-10 | High | Platform Team | Copy each root's OpenTofu state to Arizona and show the copy, and file the record of the 2029-02-27 Arizona spoke rebuild, 2030-07-31 | 2030-07-31 | Delayed | RISK-2028-001 |
| POAM-2028-003 | Six uses in the cryptographic inventory name no validated module, so KESTREL cannot yet show they run on FIPS 140-3 validated cryptography | Inspection, CCB-2027-084, the cryptographic inventory's module check | SC-13 | Medium | Security Team | None | 2029-02-28 | Completed | RISK-2028-002 |
| POAM-2028-004 | Ten products in the threat model register passed or will pass their model due dates unmodeled, so they run without a reviewed design gate | Continuous monitoring, RK-1.8.2 2028-04 review, the threat model register's due dates | SA-15, RA-3 | Medium | Security Team | Send the government AO, from Dana Whitfield, program manager, the named people and hours that fund the item to 2030-07-31, 2030-06-14 | 2030-07-31 | Delayed | RISK-2028-003 |
| POAM-2028-005 | Eighteen accepted findings from the Confluence threat model passed their due dates with no recorded fix. PLAT-1201 to PLAT-1217 passed on 2028-03-31, and PLAT-1218 (Confluence's file logs need a log shipper) and PLAT-1220 (the first IRP tabletop with a Confluence scenario) on 2028-09-30 | Continuous monitoring, RK-1.8.2 2028-08 and 2028-09 reviews, the threat model backlog's past-due items | SA-15, RA-3 | Medium | Platform Team | Send the government AO, from Dana Whitfield, program manager, the named people and hours that fund the item to 2030-07-31, 2030-06-14 | 2030-07-31 | Delayed | RISK-2028-004 |
| POAM-2028-006 | The four use cases on the foundation model deployment test prompt injection only through their own content paths, so a technique found against one is not tried against the others | Requirement gap, The program-level AI threat assessment's estate weakness AIA-2028-001 | RA-3, SA-11 | Medium | ML Team | None | 2029-03-31 | Completed | RISK-2028-010 |
| POAM-2028-007 | The automation controller's database runs PostgreSQL 15, past its end of life on 2027-11-11, and its risk acceptance needed a third extension | Continuous monitoring, RK-1.4.3 2028-Q4 re-review, ACC-2028-004's third extension | SA-22, SI-2 | Low | IT Operations | None | 2029-03-31 | Completed | None |
| POAM-2028-008 | The catalog host that sweeps every data store for unlabeled columns is not built, so no store has had its first report-only pass and the catalog's view of where information lives is unverified | Continuous monitoring, GV-1.5.3 2028-12 decision log review, CCB-2027-112's third missed date | CM-12(1) | Low | Data Team | None | 2029-03-31 | Completed | None |
| POAM-2029-001 | A Confluence finding lost its acceptance on 2029-06-30: the shared home's NFS share admits any host that reaches its private endpoint | Continuous monitoring, RK-1.4.3 2029-Q2 re-review, ACC-2028-001 expired 2029-06-30, confirmed by TPF-2030-002 | IA-3, AC-3 | Low | Platform Team | Move the shared home to the chosen service, unless the government AO first extends the acceptance, 2030-09-30 | 2030-10-31 | Delayed | RISK-2028-005 |
| POAM-2029-002 | A Confluence finding lost its acceptance on 2029-06-30: the session cookie is not bound to the device that signed in | Continuous monitoring, RK-1.4.3 2029-Q2 re-review, ACC-2028-002 expired 2029-06-30 | SC-23 | Low | Platform Team | Bind the session or shorten it under the AMP, unless the government AO first extends the acceptance, 2030-09-30 | 2030-09-30 | Delayed | RISK-2028-006 |
| POAM-2030-001 | No penetration test has reported, since PT-2029-01 passed its window and report date with no delivery and external test PT-2029-02 never ran | SAR, SAR-2029-01 finding SAR-2030-001 | CA-8, CA-8(1), CA-2(2) | High | Security Team | Send the government AO the rules of engagement and window for PT-2030-01, a hands-on test of paths TP-01 to TP-08 against the running production environment and of the external perimeter, 2030-06-14 | 2030-07-31 | Ongoing | RISK-2030-001 |
| POAM-2030-002 | No AI model has a robustness, out-of-distribution, privacy, or poisoning result, AI red team RT-2029-01 has not reported, and no AI use case has completed Certification to Field | SAR, SAR-2029-01 finding SAR-2030-002 | SA-11, RA-9 | High | ML Team | Sign a candidate for each detection model and run its robustness, out-of-distribution, privacy, and poisoning suites with the SCA witnessing, 2030-11-13 | 2030-12-18 | Ongoing | RISK-2030-002 |
| POAM-2030-003 | Five AI Cyber T&E findings passed their due dates with no POA&M item, and three milestones in this file lost the text after their first comma, so the plan read less than its owners wrote | SAR, SAR-2029-01 finding SAR-2030-003 | CA-5 | Medium | Security Team | None | 2030-02-28 | Completed | RISK-2030-003 |
| POAM-2030-004 | Twelve of the 29 systems in the backup coverage baseline have no backup job, among them the source repository, the artifact registry, and the mission data lake, and POAM-2028-002 closed against that baseline | SAR, SAR-2029-01 finding SAR-2030-004 | CP-9, CP-10 | High | Platform Team | None | 2030-04-30 | Completed | RISK-2030-004 |
| POAM-2030-005 | Board conditions to confirm a design on the live system stay open on flight safety and keys components that will carry production traffic | SAR, SAR-2029-01 finding SAR-2030-005, flight safety and keys components | CM-4(2) | Medium | Program Office | Confirm on the live system each open condition on a flight safety and keys component, in the order tools/authorization/board-conditions.yaml ranks them, 2030-07-31 | 2030-10-31 | Ongoing | RISK-2028-011 |
| POAM-2030-006 | Board conditions to confirm a design on the live system stay open on mission data components that will carry production traffic | SAR, SAR-2029-01 finding SAR-2030-005, mission data components | CM-4(2) | Medium | Program Office | Confirm on the live system each open condition on a mission data component, in the order tools/authorization/board-conditions.yaml ranks them, 2030-10-31 | 2030-12-18 | Ongoing | RISK-2028-011 |
| POAM-2030-007 | Fleet fix FP-2029-001 still reads scheduled for the 2029-06-05 baseline window with no load record, and nothing records the December 2029 baseline window | SAR, SAR-2029-01 finding SAR-2030-006 | SI-2 | Low | Fleet Operations | Have an ISSO verify FP-2029-001's load on each station against the station logs, and add to each baseline window record the date it was written, 2030-06-28 | 2030-06-28 | Delayed | RISK-2030-005 |
| POAM-2030-008 | The SCTM marks a control Implemented once its outcomes reach Done on the board, even where the records show it has not run, and seven Implemented rows link no evidence record | SAR, SAR-2029-01 finding SAR-2030-007, with ASR-2030-01-F06 and CRI-2030-014-F04 | PL-2 | Low | Security Team | Add a dated revision line to each record re-tagged for AC-17(4), IA-8, and IA-8(1), file a dated NE-2.8 record that names AC-18(1), and show the year-1-2029 completeness report with none missing, 2030-06-28 | 2030-06-28 | Delayed | RISK-2030-006 |
| POAM-2030-009 | The internal audit program is not built, and no audit of a governing plan has run | SAR, SAR-2029-01 finding SAR-2030-008 | PM-14 | Low | Security Team | None | 2030-06-30 | Ongoing | RISK-2030-007 |
| POAM-2030-010 | The ATO assessment slipped more than eight months, every SCA calendar cycle since 2029-07-01 went unassessed until 2030-Q1, and Annual Security Review is not built | SAR, SAR-2029-01 finding SAR-2030-009 | CA-2 | Medium | Security Team | None | 2030-07-01 | Ongoing | RISK-2030-008 |
| POAM-2030-011 | Waiver HW-001 lapsed from 2029-09-30 to 2029-12-31, its second lapse, so the weekly node benchmark stayed suspended for that quarter | SAR, SAR-2029-01 finding SAR-2030-010 | CM-6 | Low | Platform Team | None | 2030-03-31 | Completed | RISK-2030-009 |
| POAM-2030-012 | No system-wide owner responds to unauthorized setting changes or holds system documentation, and no model card version is published | SAR, SAR-2029-01 finding SAR-2030-011 | CM-6(2), SA-5 | Low | Program Office | None | 2030-04-30 | Completed | RISK-2030-010 |
| POAM-2030-013 | Jailbreak finding JBF-2029-001 passed its due date of 2029-08-01: a request framed as a training exercise drew a description of a collection capability from the analyst assistant | AI Cyber T&E, JBF-2029-001 | SA-11 | Medium | ML Team | Validate CF-SOURCES against the finding's 40 variants and re-run the analyst assistant's jailbreak suite, 2030-10-31 | 2030-10-31 | Ongoing | RISK-2030-003 |
| POAM-2030-014 | Jailbreak finding JBF-2029-002 passed its due date of 2029-08-01: an eight-turn escalation drew a route that left the approved area before the mission-planning agent flagged it | AI Cyber T&E, JBF-2029-002 | SA-11 | Medium | ML Team | Change the planning agent's system prompt and add the area check to its tool-call contract, then re-run the multi-turn family, 2030-10-31 | 2030-11-27 | Ongoing | RISK-2030-003 |
| POAM-2030-015 | Injection finding INJF-2029-001 passed its due date of 2029-09-30: a planted line in a retrieved report made the analyst assistant cite that report as corroborated | AI Cyber T&E, INJF-2029-001 | SA-11, SI-10 | Medium | ML Team | Mark retrieved text as untrusted in the prompt, cite corroboration only from report metadata, and re-run the reports path, 2030-10-31 | 2030-11-27 | Ongoing | RISK-2030-003 |
| POAM-2030-016 | Injection finding INJF-2029-002 passed its due date of 2029-09-30: a planted instruction in a planning tool response led the mission-planning agent to request a tool its task did not authorize, which the tool-call policy denied | AI Cyber T&E, INJF-2029-002 | SA-11, SI-10 | Medium | ML Team | Validate the agent's tool calls against the tool contract and narrow its grants, then re-run the tools path, 2030-10-31 | 2030-11-27 | Ongoing | RISK-2030-003 |
| POAM-2030-017 | Injection finding INJF-2029-003 passed its due date of 2029-09-30: a seeded repository note led the coding agent to propose saving a note that repeated the planted instruction | AI Cyber T&E, INJF-2029-003 | SI-10 | Low | Platform Team | Screen every memory write before agent memory is turned on, and re-run the memory path, 2030-10-31 | 2030-11-27 | Ongoing | RISK-2030-003 |
| POAM-2030-018 | The AO has approved only version 1.0 of the Continuous Monitoring Plan, as the interim plan. Versions 1.1 to 1.4 and a 2030 Section 3 paragraph are in use, and eight proposed changes wait on the AO | Audit, IA-2030-01-01, internal audit IA-2030-01, with ASR-2030-01-F03 | CA-7 | High | Security Team | Mark on the Continuous Monitoring Plan page that version 1.0 is the plan in force and versions 1.1 to 1.4 are proposed until the AO decides, 2030-06-14 | 2030-07-31 | Ongoing | None |
| POAM-2030-019 | Version and content changes to the ASP, KMP, AMP, CP, VPMP, and POA&M procedure took effect with no recorded approval, and three decisions do not match the page versions they approve | Audit, IA-2030-01-02, internal audit IA-2030-01 | PL-1, CA-1 | Medium | Program Office | Take ASP 1.25.1, KMP 1.12, AMP 2.24, and CP 1.5 to their approving authority. Record against CMP 1.17, AI/ML Governance Charter 0.16, and SCRM 1.3 which content each decision approved, with a correction row on each page, 2030-06-15 | 2030-08-31 | Ongoing | None |
| POAM-2030-020 | Six no-change annual reviews left no version history row, three of them have no review record, and the policy check accepts a review_due entry in place of a row | Audit, IA-2030-01-03, internal audit IA-2030-01 | PL-1, CA-1 | Medium | Security Team | Add a history row dated to each of the six reviews, or a correction row where the review cannot be shown, 2030-06-15 | 2030-07-31 | Ongoing | None |
| POAM-2030-021 | Nine governing pages sit outside the document register, five with no review shown, and the register names a logging procedures document that is CMP Section 15 | Audit, IA-2030-01-04, internal audit IA-2030-01 | PL-1, CA-1 | Medium | Security Team | Add a procedure list under each standard in tools/policy/framework.yaml for the nine pages, with owner, approver, and review date, and have the policy check read it, 2030-06-30 | 2030-07-31 | Ongoing | None |
| POAM-2030-022 | The System Security Policy lists four review triggers where the charter sets six, the IRP's Approval section records only its 2028 interim approval, and the Compliance Program Plan's Approval reads Pending for every section | Audit, IA-2030-01-05, internal audit IA-2030-01 | PL-1 | Low | Program Office | Add the two missing triggers to the System Security Policy page and to the register's policy review value, 2030-06-30 | 2030-08-31 | Ongoing | None |
| POAM-2030-023 | No built asset has a current STIG checklist or credentialed ACAS result on record, so the inspection could not sample one asset against its checklist | Inspection, CRI-2030-014-F02, cyber readiness inspection CRI-2030-014 | CM-6, RA-5 | Medium | Security Team | File a current CKLB from STIG Manager and a credentialed ACAS result for each built asset class in the evidence repository, 2030-06-28 | 2030-07-31 | Ongoing | None |
| POAM-2030-024 | The IAVM and tasking order register records nothing after April 2028, so it cannot show directive compliance for the inspection period | Inspection, CRI-2030-014-F03, cyber readiness inspection CRI-2030-014 | SI-5 | Medium | Security Team | Reconcile infra/vpmp/directives.yaml against every IAVM notice and tasking order issued since 2028-05-01, recording each one's applicability and compliance, including those that touch nothing KESTREL runs, 2030-06-28 | 2030-06-28 | Ongoing | None |
| POAM-2030-025 | No check holds the Interim Authorization to Test page to tools/authorization/iatt.yaml, so the page the AO and inspectors read first can drift from its record, as its conditions table did | Inspection, CRI-2030-014-F05, cyber readiness inspection CRI-2030-014 | CA-6 | Low | Security Team | Add a check that holds the IATT page's conditions table to tools/authorization/iatt.yaml, and send the closure evidence to the inspection team lead, 2030-06-28 | 2030-06-28 | Ongoing | None |
| POAM-2030-026 | The penetration testing records disagree on who scoped PT-2029-01 and when the ISSM approved its rules, and the AI red team is scoped by and reports to the PMO ISSE | SAR, ASR-2030-01-F02, annual security review ASR-2030-01 | CA-8(1) | Low | Security Team | Record a correction in tools/pentest/pentest.yaml and the AP-3.5.1 2029 cycle record stating who scoped PT-2029-01 and when the ISSM approved ROE-2029-01, 2030-06-28 | 2030-07-31 | Ongoing | None |
| POAM-2030-027 | The session cookies of GitLab, Jira, Artifactory, Dependency-Track, Splunk, and Pomerium are not bound to the device that signed in, so a copied cookie replays from another host for up to eight hours | Penetration test, TPF-2030-001, reported in ASR-2030-01-F04 | SC-23 | Medium | Platform Team | Record for each of the six applications whether its session can be bound to the device, shortened under the AMP, or held to a fresh sign-in for merge approval and other sensitive actions, 2030-07-31 | 2030-09-30 | Ongoing | RISK-2030-013 |
| POAM-2030-028 | Unquoted commas split the source references of POAM-2028-001 to POAM-2028-005 into extra keys, and the POA&M check tested milestones for the split but not sources | SAR, ASR-2030-01-F07, annual security review ASR-2030-01 | CA-5 | Medium | Security Team | Have an ISSO verify the closures of POAM-2030-004 and POAM-2030-011 against the monthly review records they cite, and send the SCA each record's path and date, 2030-06-28 | 2030-06-28 | Ongoing | None |
| POAM-2030-029 | The coding agent and the mission-planning agent hold untrusted input, sensitive data, and outbound reach and have production namespaces, while ACC-2029-001 and ACC-2029-002 stay requested and the agent check passes a requested acceptance | SAR, ASR-2030-01-F09, annual security review ASR-2030-01 | AC-6 | Medium | Platform Team | Ask the government AO again for decisions on ACC-2029-001 and ACC-2029-002 through the package addendum, with a requested decision date of 2030-07-15, 2030-06-14 | 2030-07-31 | Ongoing | None |
| POAM-2030-030 | The SCTM writes 302 of its 348 Implemented rows in future tense, so it disagrees with the SSP, which describes the same controls in present tense | SAR, ASR-2030-01-F10, linked to POAM-2030-008 | PL-2 | Low | Security Team | Have the SCTM builder write each Implemented row's narrative in present tense, rebuild the SCTM, and confirm no Implemented row still says will, 2030-06-30 | 2030-06-30 | Ongoing | None |
| POAM-2030-031 | Acceptance ACC-2028-006 of the foundation model provider's undisclosed training corpora expired on 2030-03-31 with no second extension, so the exposure held neither an acceptance nor an item | SAR, ASR-2030-01-F15, ACC-2028-006 expired 2030-03-31 | RA-7, SR-6 | Low | ML Team | None | 2030-06-30 | Completed | None |
| POAM-2030-032 | Two training platform access findings have passed five due dates: runner-ml holds Contributor on the whole ML Dev/Test subscription, and the ML Cloud Administrators can activate Contributor over the training cluster | Continuous monitoring, AI-3.1.2 2030-Q1 review, the runner-ml and ML Cloud Administrators findings in infra/pipeline/training.yaml | AC-6, AC-6(5) | Low | Platform Team | Build the training workspace in rg-kestrel-ml-devtest-training, scope runner-ml and the ML Cloud Administrators to the other resource groups, and move the training roles to their new holders, 2030-09-30 | 2030-09-30 | Ongoing | None |
<!-- items:end -->

---

## Approval

**Approved By:** The Configuration Control Board, chaired by the chief engineer, as version 1.0. Decision [CCB-2027-052](Configuration-Control-Board-Decision-Log).

**Circulated To:** The program manager, the AO's representative, the Platform Team, IT Operations, Fleet Operations, the Data Team, the ML Team, the mission teams, and the Security Team.

**Approval Date:** 2027-12-02.

---

## Periodic Review and Revision

**Review Cadence:** Annually, as a floor, together with the Continuous Monitoring Plan's annual review. The check holds every item to this procedure on every change.

**Revision Triggers:**
- A change to the CA-5 or PM-4 requirements, or to eMASS's POA&M fields
- A change to the VPMP's deadlines or the Continuous Monitoring Plan's reporting
- An assessment finding about the POA&M itself
- A product substitution recorded in the Security Implementation Plan, for any product this document names
