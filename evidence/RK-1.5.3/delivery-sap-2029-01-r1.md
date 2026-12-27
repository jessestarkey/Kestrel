# Security Assessment Plan SAP-2029-01, Revision 1: KESTREL

> **Notional system.** KESTREL is fictional. This record shows what an independent assessor's full Security Assessment Plan for a system holds, as the authorizing official approved it.

## Document Control

| Field | Value |
|---|---|
| Plan | SAP-2029-01, Revision 1 (SAP-2029-01-R1) |
| Version | Revision 1, the annual revision under the plan's twelve-month rule |
| Base plan | SAP-2029-01, delivered 2028-12-15, scope reviewed 2028-12-17, approved by the government AO on 2028-12-18 |
| This revision | Delivered 2029-12-21, scope reviewed 2029-12-21 by Marcus Oyelaran, ISSM, and Jordan Ellery, PMO ISSE |
| Approved | 2029-12-23, by the government AO, with four conditions |
| Re-approval due | 2030-12-23 |
| Author | The Independent Assessment Branch (notional), the SCA, Colette Marchetti (notional), lead assessor |
| System of record | eMASS (notional), under KESTREL's system record |
| Handling | CUI |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| SAP-2029-01 | 2028-12-15 | Colette Marchetti, lead assessor | The plan for the ATO assessment and every calendar cycle that opens before re-approval |
| SAP-2029-01-R1 | 2029-12-21 | Colette Marchetti, lead assessor | The annual revision. It names the team for each 2030 cycle, closes the missed 2029 quarters from records, and completes the ATO assessment's AI testing. It also limits agent identity work in production to examination, books tests near deception assets ahead, and adds slip reporting |

## 1. Purpose

This plan states how the SCA assesses the security controls of KESTREL, and on what dates. It states methods, objects, people, and schedule. It never states results, which belong to the Security Assessment Report.

The plan serves three purposes. It governs the ATO assessment, ato-2029, through its completion. It governs every calendar cycle that opens before 2030-12-23. It also governs the annual security review the Compliance Program Plan places with the SCA.

## 2. The System, Its Boundary, and the Authorization

KESTREL is an ISR analytics platform. Twelve unmanned aircraft collect sensor data and run onboard detection models, and an IL5 cloud and on-premises backend retrains the models and serves results to analysts, operators, and coalition partners.

| Field | Value |
|---|---|
| Authorization framework | DoD RMF, under DoDI 8510.01 |
| Cloud impact level | IL5, under the DoD Cloud Computing SRG |
| Categorization | High confidentiality, High integrity, Moderate availability, selected per objective under CNSSI 1253, as CCSD Section 5 records |
| Control catalog | NIST SP 800-53 Rev 5, assessed with NIST SP 800-53A Rev 5 |
| Boundary | The IL5 cloud's hub, ten spokes, and recovery network, the mission data center and its alternate site, and the UAS fleet, as `docs/01-system-description.md` draws it |
| Outside the boundary | The IL6 enclave, which holds its own authorization. The plan assesses only KESTREL's side of the cross domain connection |
| Authorization supported | The ATO decision on KESTREL's package, and the continuous monitoring that follows it under the Continuous Monitoring Plan |

## 3. Scope

### 3.1 The Control List Is the SCTM's

The plan's control list is the SCTM's, never a second copy. The ISSM records the scope the reviewers saw in `tools/compliance/sap-scope.yaml`, written by `check_assessments.py --record-scope`. For this revision the scope was recorded on 2029-12-21.

The recorded scope holds 368 controls KESTREL implements in whole or in part, designated System-Specific or Hybrid. It holds 49 controls KESTREL inherits. A Hybrid control is assessed for KESTREL's part here, and for the provider's part through the provider's package.

| Family | Implemented | Inherited | Assessed in |
|---|---|---|---|
| AC | 44 | 0 | year-1, with six controls also in quarterly-privileged |
| AT | 7 | 0 | year-3 |
| AU | 26 | 0 | year-1 |
| CA | 14 | 0 | year-3 |
| CM | 32 | 0 | year-2 |
| CP | 35 | 0 | year-3 |
| IA | 25 | 1 | year-1, with IA-2(1) also in quarterly-privileged |
| IR | 19 | 1 | year-3 |
| MA | 12 | 0 | year-2 |
| MP | 9 | 0 | year-2 |
| PE | 2 | 24 | year-1 |
| PL | 8 | 0 | year-3 |
| PM | 14 | 10 | year-3 |
| PS | 1 | 9 | year-1 |
| PT | 7 | 4 | year-1 |
| RA | 12 | 0 | year-2 |
| SA | 23 | 0 | year-2 |
| SC | 31 | 0 | year-1-sc, with seven controls also in quarterly-keys |
| SI | 32 | 0 | year-2 |
| SR | 15 | 0 | year-2 |
| **Total** | **368** | **49** | |

The SCTM row of each control holds its designation, narrative, and evidence records. Assessors read the row, not a copy of it, at the start of each cycle.

### 3.2 Inherited Controls

The 49 inherited controls are assessed through each provider's authorization package, under Inherited Control Validation. The SCA does not re-test a provider's control. It confirms that KESTREL may rely on the provider's assessment.

The providers are Azure Government, Microsoft 365 DoD, DISA, the DoD PKI, the CSSP, the enterprise cross domain solution, and the parent organization. The government AO accepts each provider's results once. The SCA confirms the four acceptance terms in `tools/compliance/assessments.yaml` for each provider at each cycle:

1. The provider's authorization is current, and its latest assessment falls within its own renewal period.
2. The assessment covers the specific service KESTREL uses, in the regions or sites where it uses it.
3. KESTREL's configuration of the service stays within what the provider's authorization assumes.
4. No open finding in the provider's package affects the control KESTREL inherits.

The SCA reads the ISSM's quarterly provider authorization status check as its source for terms 1 and 4. It examines KESTREL's configuration for term 3. A failed term makes the inherited control Other Than Satisfied for KESTREL until the provider or the program resolves it.

### 3.3 Controls the Tailoring Adds

The CCSD's tailoring adds SR-11(3) and SA-9(5), which have no NIST SP 800-53A Rev 5 procedure written for KESTREL's parameters. Section 5.3 gives their local procedures.

## 4. Environments and How Each Is Reached

| Environment | What it holds | How the assessors reach it |
|---|---|---|
| Cloud | The IL5 landing zone, its hub, every spoke, and the AKS clusters | Read-only assessor accounts in the tenant and subscriptions, the evidence repository, and the infrastructure code. Tests run in Dev/Test spokes, and in production only as Section 8 allows |
| Data center | The ACI fabric, the KVM hosts, the data lake, and the management segments | A visit booked through the ISSM, with an escort, and read-only console views. Configuration exports come through the ISSM |
| Alternate site | The alternate processing site and its replicas | A visit booked through the ISSM, in the parent organization's facility under its access rules |
| Fleet | The UAS fleet | Only through a spare aircraft's equipment on the bench, a spare ground control station, and the simulator. No assessor touches a live aircraft or a station that controls one |
| AI models | The training, certification, and serving of each model | Each model's evidence annex, and testing of the deployed configuration in ML Dev/Test. No production model or agent is tested |

The AI agent identities in production, for the coding agent service and the mission-planning agent, are examined where they run. The AI assessor reads their role assignments and token scope for IA-4, IA-5, and AC-6. Nothing is tested in production for these identities.

## 5. Assessment Procedures

### 5.1 How the Procedures Apply

Every catalog control uses its NIST SP 800-53A Rev 5 procedure, with its assessment objectives as written. The assessors apply the three methods that publication defines. Examine reads documents, records, and configuration. Interview asks the people who run the control. Test exercises the mechanism and compares the result with the expected behavior.

Depth and coverage follow the High integrity and High confidentiality objectives. Controls in the flight safety and keys tier take focused depth and full coverage of the components the CCSD rows name. Other controls take focused depth with a representative sample of components, chosen by the assessor and named in the cycle record.

An implemented control is never Satisfied on examination alone where its procedure calls for a test and the mechanism can be reached. Where a test cannot be run, the determination says so and states which method it rests on.

The table below states, once for each family, the objects examined, the roles interviewed, and the mechanisms tested. A control's own procedure in NIST SP 800-53A Rev 5 decides which of these apply to it.

### 5.2 Procedures by Family

| Family | Examine | Interview | Test |
|---|---|---|---|
| AC | The AMP, role bundles, Entra ID and Active Directory exports, Conditional Access policies, the tier model, privileged role eligibility, access reviews, and the agent identity register | The ISSM, the Tier 0 administrators, IT Operations, and a team lead for each spoke | Account creation and removal on a test identity, a denied cross-tier sign-in, session lock and termination, and a break-glass use booked through the ISSM |
| AT | The training plan, completion records, role-based training rosters, and the insider threat material | The ISSM, the training lead, and two users from different teams | A sample of completion records traced to the identity record of each user |
| AU | The audit policy, `infra/splunk/sources.yaml`, index retention, audit record content by source, and the review records | The Logging Administrators and the Security Team analyst on duty | A generated event from each sampled source found in its index with its required fields, and a forwarder outage raising its alert |
| CA | The SSP, the SCTM, the POA&M, the Continuous Monitoring Plan, interconnection agreements, and penetration test reports | The ISSM and the PMO ISSE | Reruns of the repository's checks against the committed configuration, and a sample of POA&M closures traced to their source records |
| CM | The CMP, baselines, the decision log, change records, waivers, STIG checklists, and the software inventory | The Platform Team lead, the board chair, and the Tier 0 administrators | A drift scan compared with its baseline, a change that bypasses review being refused, and a denied unapproved package |
| CP | The contingency plan, backup coverage, restore test records, the alternate site plan, and exercise records | The Platform Team lead and the contingency coordinator | A restore from the immutable store into the isolated environment, observed by the assessor |
| IA | The AMP, CAC and certificate profiles, authenticator policies, the workload identity register, and the external trust register | The Tier 0 administrators and IT Operations | Sign-in with each authenticator class, a revoked certificate refused, and a sampled workload identity holding only its registered scope |
| IR | The IRP, the CSSP agreement, incident records, exercise records, and the spillage procedure | The ISSM, the incident response lead, and the CSSP liaison | A tabletop the assessor observes, and a sample of incident records traced from detection to closure |
| MA | Maintenance records, the maintenance tool register, vendor session records, and the fleet maintenance windows | Fleet Operations and IT Operations | A scheduled maintenance window opening and closing access on the bench |
| MP | The DMP, media protection procedures, media labels, sanitization records, and transport records | The records officer and the Data Team lead | A sample of sanitization records traced to the media register |
| PE | KESTREL's two implemented PE controls, PE-2 and PE-3, with visitor and access records at each site | The site security lead | A walk of the controlled spaces during the site visit |
| PL | The SSP, the rules of behavior, the security architecture, and the baseline tailoring | The PMO ISSE and the ISSM | None beyond tracing the SSP's statements to the SCTM rows |
| PM | The program-level plans, the risk management charter, and the measures of performance | The program manager and the ISSM | None beyond tracing each plan to its approval record |
| PS | KESTREL's one implemented PS control, PS-7, with the external personnel agreements | The vendor sponsor | A sample of external personnel agreements traced to their accounts |
| PT | The privacy plan, PII inventory, notices, and the consent records | Mei Hartigan, privacy officer | A sample of PII stores traced to the inventory |
| RA | The categorization, the risk register, threat briefs, vulnerability scans, and the remediation ranking | The ISSM and the Security Team's threat analyst | A credentialed scan result compared with the asset inventory, and a ranking rerun on a sampled ticket |
| SA | The SADD, acquisition records, developer testing results, the threat model register, and external service agreements | The PMO ISSE, Ruth Castellanos as chief engineer, and the Platform Team lead | A pipeline run on a test branch showing each required gate, and a threat model gate review traced to its findings |
| SC | The KMP, the key register, boundary and segmentation code, TLS and cipher settings, session settings, and the HSM records | The Tier 0 administrators and the key custodians | A denied cross-segment flow, a cipher negotiation on a sampled service, a session cookie replay where the tier calls for it, and the datalink bench cases |
| SI | The VPMP, patch records, endpoint and execution control coverage, detection coverage, and integrity monitoring | The Security Team and the Platform Team lead | An integrity violation detected, a sampled detection fired by a test event, and a patch traced from advisory to install |
| SR | The SCRM plan, supplier assessments, the software bill of materials register, and anti-counterfeit records | The supply chain lead and Fleet Operations | A sampled component's provenance traced from receipt to install |

For the AI models, the AI assessor applies the same families to each model's lifecycle. The assessor examines each evidence annex, the robustness register, and the certification gate records. The assessor tests the deployed configuration in ML Dev/Test, including its guardrails, retrieval, and tool gates.

### 5.3 Local Procedures

**SR-11(3), anti-counterfeit scanning.** The SCA examines the annual rescan record for each ground control station and each aircraft's avionics, made at a maintenance window. It traces a sample of parts that entered through vendor service channels to the rescan result. It interviews Fleet Operations on the scan method and the handling of a suspect part. It observes one rescan on the spare station or spare aircraft at the bench. The control is Satisfied when every station and aircraft has a rescan within the year and each suspect part has a recorded disposition.

**SA-9(5), processing, storage, and service location.** The SCA examines CCSD tailoring action 5 for the location parameter. It reads the region of every resource in the infrastructure code and the provider's service terms for the foundation model service and the Microsoft 365 DoD tenant. It tests by listing each deployed resource's region in the tenant and comparing it with the parameter. The control is Satisfied when no processing or storage falls outside United States regions inside the provider's IL5 authorization.

## 6. The Team

| Role | Covers | Reports to |
|---|---|---|
| Lead assessor, Colette Marchetti (notional) | The plan, every determination, the SAR, and the RAR | The government AO |
| Cloud and identity assessor | The cloud environment and the identity platform | The lead assessor |
| Data center and fleet assessor | The data center, the alternate site, and the fleet through spares and the simulator | The lead assessor |
| AI assessor | The AI models through their evidence annexes and testing in ML Dev/Test | The lead assessor |

The branch names the assessor for each cycle before its fieldwork opens and records the assignment in eMASS and with the ISSM. A change of assessor during a cycle is reported to the government AO and the ISSM.

**Independence.** Every member reports through the SCA to the government AO, outside the program manager's reporting line. No member builds, operates, or administers any part of KESTREL, and no member designed a control the plan assesses. The ISSOs' self-assessments inform a determination but never replace it.

## 7. Schedule

### 7.1 The ATO Assessment

| Phase | Opens | Ends |
|---|---|---|
| Examine and interview | 2029-01-02 | 2029-04-29 |
| Test | 2029-04-30 | 2029-05-31 |
| AI testing in ML Dev/Test, completing the ATO assessment | 2030-01-07 | 2030-01-25 |

The approved phases stay the record of the 2029 window. The SAR states which build each AI determination reflects. The branch expects to deliver the SAR on 2030-02-15 and the RAR on 2030-03-08.

### 7.2 The Annual Cycle

The first three-year cycle opened on 2029-07-01. Each cycle year runs from July to June. Each family is assessed once in the three years, and the quarterly tiers add a more frequent pass over named controls.

| Tier | Controls | Frequency | Assessor | First due |
|---|---|---|---|---|
| quarterly-keys | SC-8, SC-8(1), SC-12, SC-12(1), SC-13, SC-17, SC-23 | Every quarter | The SCA | 2029-09-30 |
| quarterly-privileged | AC-6(1), AC-6(2), AC-6(5), AC-6(9), AC-6(10), IA-2(1) | Every quarter | The SCA | 2029-09-30 |
| quarterly-change | CM-2, CM-3, CM-3(2), CM-6, CM-7, SI-2, SI-2(2) | Every quarter by ISSO self-assessment | The ISSOs, with the SCA's independent pass in year 2 | 2029-09-30 |
| year-1 | 105 controls in AC, IA, AU, PE, PS, PT | Year 1 of each cycle | The SCA | 2030-06-30 |
| year-1-sc | 31 controls in SC | Year 1 of each cycle | The SCA | 2030-06-30 |
| year-2 | 135 controls in CM, SI, RA, SA, SR, MA, MP | Year 2 of each cycle | The SCA | 2031-06-30 |
| year-3 | 97 controls in CP, IR, AT, PL, PM, CA | Year 3 of each cycle | The SCA | 2032-06-30 |
| inherited | 49 inherited controls | When each provider's assessment renews | Each provider's own assessor, read by the SCA | When each provider renews |

The calendar in `tools/compliance/assessments.yaml` lays these tiers onto dates. The plan governs every cycle that opens before 2030-12-23. These are the 2030-Q1 to 2030-Q4 quarterly cycles, year-2-2030 from 2030-07-01, and the two year 1 cycles still open from 2029-07-01.

**The missed 2029 quarters.** The 2029-Q3 and 2029-Q4 cycles for quarterly-keys and quarterly-privileged were never assessed. The 2030-Q1 pass examines the records of both quarters. Each of those determinations states that it was reached late and by examination alone. The 2030-Q1 pass still tests the current state in full.

**The annual security review.** The SCA's annual security review covers that year's third of the families, every quarterly control, and a check that earlier fixes still hold. Its 2030 fieldwork runs from 2030-04-01 to 2030-05-15, across the cloud, the data center, the alternate site, and the fleet.

### 7.3 The Phases Within Each Cycle

| Phase | When | What happens |
|---|---|---|
| Evidence request | At least ten days before fieldwork | The assessor sends the ISSM the records, exports, and accounts the cycle needs |
| Examination | The first part of fieldwork | The assessor reads every evidence record the SCTM row links and the latest record of each periodic activity |
| Interview | Alongside examination | The assessor asks the roles in Section 5.2, booked through the ISSM |
| Testing | The second part of fieldwork | The assessor runs or observes each test in windows booked through the ISSM, under Section 8 |
| Determination | Within one week of fieldwork's end, and by the cycle's due date | The assessor records each determination and the lead assessor signs the delivery |

**Slip reporting.** When a planned phase, a role, or a delivery falls short by ten working days, the lead assessor tells the government AO and the ISSM in writing. The report names the cause and a new date.

## 8. Testing on a Live System

### 8.1 Rules

1. A test runs in Dev/Test first wherever an equivalent exists. A test in production is read-only or reversible, and the owning team stands by.
2. No assessor touches a live aircraft, a station that controls one, a production AI model, or a production agent.
3. No test reads mission data in the clear. A test that would expose it stops, and the assessor calls the ISSM.
4. Every test window is booked through the ISSM, who tells the owning team and the CSSP before it opens.
5. Test accounts are created for the window and expire at its end. The ISSM confirms their removal in writing.
6. A tester who sees a sign of a real intruder, or any effect on mission operations, stops at once and calls the ISSM.

### 8.2 Deconfliction With the CSSP

The CSSP's analysts must be able to tell a test from an attack without the test hiding from them. The ISSM sends the CSSP each window, the source addresses, and the test accounts at least five days ahead. The assessor gives the ISSM the start and end of each day's testing.

When an alert fires in a window, the CSSP calls the ISSM, who confirms within 15 minutes whether the activity is the test. Activity the ISSM cannot tie to an assessor is handled as a real incident under the IRP.

**Deception assets.** A test near a deception asset is booked through the ISSM with the Security Team in advance, so a touch is read as a test rather than an incident. A touch is recorded as a detection result.

### 8.3 How Penetration Testing Feeds the Plan

Penetration testing under CA-8 is a specialized assessment under CA-2(2). The program's independent tester runs it under its own rules of engagement, which name the SCA for any change to them. The SCA reads each report and uses it in three ways.

1. Each confirmed path is evidence for the determinations of the controls it bears on, such as AC-6, SC-7, SC-23, and SI-4.
2. Each finding enters the SAR's findings or the cycle record, with the tester's inputs and the program's tier.
3. The SCA states to the AO whether the test meets CA-8 and CA-8(1), from whether it ran against the running system and whether the tester was independent.

The SCA does not repeat a path the tester has tried in the same quarter, unless a fix has since been applied and a retest is due.

## 9. Recording Results and Reaching Determinations

**Recording.** Each assessor keeps a working record for each control, naming the objects examined, the people interviewed, the tests run, and the result of each. The working record cites each evidence path in the repository. It is held in eMASS under KESTREL's system record.

**Determinations.** A control is Satisfied when its records show it implemented correctly, operating as intended, and producing the intended outcome. Otherwise it is Other Than Satisfied, and the determination names the weakness and its evidence path. An artifact a record marks Notional counts as present, as the record describes it.

The lead assessor reviews every Other Than Satisfied determination before delivery.

**The SAR.** The Security Assessment Report holds the scope and method, each determination with its basis, each finding with its controls, severity, owner, recommended route, and due date, and the branch's own limits. It also states the build each determination reflects.

**The RAR.** The Risk Assessment Report is written from the SAR's findings and the risk register under Section 1 of the Risk Management Program Charter. It scores each finding and each combined risk, places each in its appetite tier, and states the aggregate residual risk. It closes with the branch's recommendation to the AO and the conditions that would change it. The RAR is reviewed with the risk owners under RK-1.7.2 before delivery, and any correction is issued as an addendum.

## 10. Revision and Re-Approval

The government AO re-approves this plan by 2030-12-23. The SCA revises it sooner on any of three triggers:

1. The AO retailors the control set, which reaches the plan as a change in the SCTM's scope.
2. A change meets a reauthorization trigger that needs reauthorization or notification.
3. A previous cycle's report shows a procedure that could not produce a determination.

Each revision names its trigger and the record behind it. The ISSM and the PMO ISSE review its scope against the SCTM, and the AO approves it before any fieldwork it governs.

## 11. The Four Conditions on This Revision

The government AO approved this revision on 2029-12-23 with four conditions. The plan answers each as follows.

| No. | Condition | Owner | Due | How the plan answers it |
|---|---|---|---|---|
| 1 | Name the assessor for each SCA cycle that opens in 2030-Q1, and record each assignment before fieldwork opens | The SCA | 2029-12-31 | Section 6 requires a named assessor for each cycle before fieldwork, recorded in eMASS and with the ISSM. A shortfall is reported under the slip term in Section 7.3 |
| 2 | List the controls whose implementation changed after 2029-05-31, with the method that confirms each non-AI determination against the current build | The SCA | 2030-01-15 | Section 7.1 has the SAR state the build each determination reflects. The list sets the method for each changed control before the SAR |
| 3 | Deliver the 2030-Q1 key and privileged access determinations, with the 2029-Q3 and 2029-Q4 ones marked late and examination-only | The SCA | 2030-03-31 | Section 7.2 closes the missed quarters by examination and requires each determination to say so, while the 2030-Q1 pass tests in full |
| 4 | Record the approval, the scope review of 2029-12-21, and the new re-approval date in the plan record | The ISSM | 2029-12-31 | Section 3.1 ties the scope to `sap-scope.yaml`, and Document Control carries the approval and re-approval dates |

## 12. Approval

| Role | Name | Date |
|---|---|---|
| Recommended by | Colette Marchetti (notional), lead assessor, for the SCA | 2029-12-21 |
| Scope reviewed by | Marcus Oyelaran, ISSM, and Jordan Ellery, PMO ISSE | 2029-12-21 |
| Approved by | The government AO, with conditions 1 to 4 | 2029-12-23 |
