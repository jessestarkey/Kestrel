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
| Procedure Version | 1.2 |
| Date | 2029-06-22 |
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

**Reporting.** Open items go to the AO by severity in the monthly summary, and milestone status in the quarterly report, under the Continuous Monitoring Plan's reporting section. Rebaselines appear in the quarterly milestone status.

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
| POAM-2028-001 | The CSSP's analysts share the VDI address range with every other host pool, so no firewall rule can admit them to Splunk without admitting the other pools too | Requirement gap, CCB-2027-070 | SC-7, AC-17 | Medium | Platform Team | None | 2028-06-30 | Completed | None |
| POAM-2028-002 | US Gov Arizona lacks the GitLab and Artifactory backups, a circuit path to a hub, and a copy of the OpenTofu state, so the cloud spokes could not be rebuilt there | Requirement gap, SIP 0.28 | CP-7, CP-10 | High | Platform Team | None | 2029-02-28 | Completed | RISK-2028-001 |
| POAM-2028-003 | Six uses in the cryptographic inventory name no validated module, so KESTREL cannot yet show they run on FIPS 140-3 validated cryptography | Inspection, CCB-2027-084 | SC-13 | Medium | Security Team | None | 2029-02-28 | Completed | RISK-2028-002 |
| POAM-2028-004 | Ten products in the threat model register passed or will pass their model due dates unmodeled, so they run without a reviewed design gate | Continuous monitoring, RK-1.8.2 2028-04 review | SA-15, RA-3 | Medium | Security Team | Model the seven platform products due 2028-04-30 and review their gates, 2030-03-29 | 2030-06-15 | Delayed | RISK-2028-003 |
| POAM-2028-005 | Eighteen accepted findings from the Confluence threat model passed their due dates with no recorded fix. PLAT-1201 to PLAT-1217 passed on 2028-03-31, and PLAT-1218 (Confluence's file logs need a log shipper) and PLAT-1220 (the first IRP tabletop with a Confluence scenario) on 2028-09-30 | Continuous monitoring, RK-1.8.2 2028-08 and 2028-09 reviews | SA-15, RA-3 | Medium | Platform Team | Fix the eleven findings still open, including the log shipper and the Confluence tabletop, re-run the model, and take any finding still open to the Risk Acceptance Process as its own entry, 2030-03-15 | 2030-03-31 | Delayed | RISK-2028-004 |
| POAM-2028-006 | The four use cases on the foundation model deployment test prompt injection only through their own content paths, so a technique found against one is not tried against the others | Requirement gap, The program-level AI threat assessment's estate weakness AIA-2028-001 | RA-3, SA-11 | Medium | ML Team | None | 2029-03-31 | Completed | RISK-2028-010 |
| POAM-2028-007 | The automation controller's database runs PostgreSQL 15, past its end of life on 2027-11-11, and its risk acceptance needed a third extension | Continuous monitoring, RK-1.4.3 2028-Q4 re-review, ACC-2028-004's third extension | SA-22, SI-2 | Low | IT Operations | None | 2029-03-31 | Completed | None |
| POAM-2028-008 | The catalog host that sweeps every data store for unlabeled columns is not built, so no store has had its first report-only pass and the catalog's view of where information lives is unverified | Continuous monitoring, GV-1.5.3 2028-12 decision log review, CCB-2027-112's third missed date | CM-12(1) | Low | Data Team | None | 2029-03-31 | Completed | None |
| POAM-2029-001 | A Confluence finding lost its acceptance on 2029-06-30: the shared home's NFS share admits any host that reaches its private endpoint | Continuous monitoring, RK-1.4.3 2029-Q2 re-review, ACC-2028-001 expired 2029-06-30 | IA-3, AC-3 | Low | Platform Team | Move the shared home to the chosen service, unless the government AO first extends the acceptance, 2030-04-30 | 2030-05-31 | Ongoing | RISK-2028-005 |
| POAM-2029-002 | A Confluence finding lost its acceptance on 2029-06-30: the session cookie is not bound to the device that signed in | Continuous monitoring, RK-1.4.3 2029-Q2 re-review, ACC-2028-002 expired 2029-06-30 | SC-23 | Low | Platform Team | Bind the session or shorten it under the AMP, unless the government AO first extends the acceptance, 2030-04-30 | 2030-05-31 | Ongoing | RISK-2028-006 |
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
