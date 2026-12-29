# KESTREL Security Implementation Plan

> **Notional system.** KESTREL is fictional. The names, dates, budgets, and decisions below are invented to show a Security Implementation Plan in progress. The products are real and are named only to show realistic choices, which implies no endorsement and no claim about any product's current authorization.

This plan carries KESTREL's SADD into RMF Step 3. It names the products that implement each SADD outcome, tailors each choice to where it runs, names the team that delivers it, and places it in a rollout sequence. Its records become the stories and tasks in KESTREL's issue tracker. It is split across files so each focus area can be read on its own. This file holds the document-wide sections, and each focus area's file holds its part of Section 4.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| SIP Version | 1.5 |
| Date | 2030-08-31 |
| Prepared By | KESTREL PMO ISSE, with the performer's team leads |
| Approving Authority | KESTREL program manager, who controls the program's engineering staff, contracts, and budget |
| Source SADD Version | 1.1, submitted to the AO on 2030-08-31. SADD 1.0, approved by the AO on 2027-10-16, stays the design basis until the AO approves 1.1 |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-11 | KESTREL PMO ISSE | Initial draft against SADD 0.2 |
| 0.2 | 2026-11-20 | KESTREL PMO ISSE | Phased every activity, applied the reviews of every focus area, and moved to SADD 0.4 and SABER v2.0, adding the coding agent |
| 0.3 | 2026-11-24 | KESTREL PMO ISSE | Applied the Manage review, moving the interim ConMon plan, POA&M, PIA, and AI inventory into Phase 1 and the package into Phase 3, and wrote every Manage record from its intent |
| 0.4 | 2026-11-25 | KESTREL PMO ISSE | Replaced OWASP Threat Dragon with the program's custom Threagile image and modular threat model repository, so each model is YAML in GitLab and the pipeline catches a stale one at merge |
| 0.5 | 2026-11-25 | KESTREL PMO ISSE | Selected Agent Threat Rules and Splunk behavioral rules for AI detection, PyRIT and garak for AI emulation, and Defender for AI Services pending its Azure Government check |
| 0.6 | 2026-11-25 | KESTREL PMO ISSE | Selected promptfoo for canary prompt testing and as the regression gate for fixed jailbreak and injection findings, with its remote calls disabled |
| 0.7 | 2026-11-25 | KESTREL PMO ISSE | Gave the coding agent persistent memory per repository and per developer, in Azure AI Search with OPA write authorization and LLM Guard screening, bringing back AI-8.15.2 and AI-8.15.3 |
| 0.8 | 2026-11-26 | KESTREL PMO ISSE | Moved 18 Level 2 Security Team activities from Phase 2 to Phase 3, taking the team from about 47 to 40 effort points a month in Phase 2 |
| 0.9 | 2026-11-26 | KESTREL PMO ISSE | Added the three activities SABER v2.0 added. Pinned coding agent credentials to Phase 3 with the agent, and marked portable storage sanitization not applicable |
| 0.10 | 2026-11-26 | KESTREL PMO ISSE | Narrowed eleven dependencies to the activities each outcome waits on, and pinned the DMP and IRP reviews past the first build |
| 0.11 | 2026-11-30 | KESTREL PMO ISSE | Added Antenna Selection and Transmission Power Calibration, which SABER v2.0 added for AC-18(5) |
| 0.12 | 2026-11-30 | KESTREL PMO ISSE | Published the dependency graph, and removed the accepted dependency warnings the activity-level dependencies replaced |
| 0.13 | 2027-02-15 | KESTREL PMO ISSE | Selected STIG Manager as the system of record for STIG reviews, in six records |
| 0.14 | 2027-09-30 | KESTREL PMO ISSE | Re-baselined under CCB-2027-019: Phase 1 runs to 2028-06-30, the later phases move nine months, and the ATO decision moves to 2029-06-30 |
| 0.15 | 2027-10-16 | KESTREL PMO ISSE | Rebased on SADD version 1.0, which the AO approved |
| 0.16 | 2027-10-18 | KESTREL PMO ISSE | Recorded Trestle's role in the SSP as it is used: loading and checking the generated OSCAL, rather than drafting it |
| 0.17 | 2027-10-27 | KESTREL PMO ISSE | Corrected DA-3.10's tailoring: key administration is Tier 0, activated from a privileged access workstation rather than an admin VDI session |
| 0.18 | 2027-11-26 | KESTREL PMO ISSE | Moved AP-1.2's intake from Jira Software to Jira Service Management, for its approval step and request portal, and to keep intake beside the SIA records and the asset inventory |
| 0.19 | 2027-12-23 | KESTREL PMO ISSE | Extended AP-2.6's ClamAV scanning to Confluence's uploads through Akeles Attachment Checker, after Confluence's threat model found attachments unscanned |
| 0.20 | 2028-01-07 | KESTREL PMO ISSE | Onboarded Defender for Endpoint straight to the DoD tenant and held Azure Arc and Defender for Cloud, since Microsoft does not confirm their DoD tenant integration in Azure Government |
| 0.21 | 2028-01-08 | KESTREL PMO ISSE | Placed vulnerability findings in remediation tiers by the decision model of CISA BOD 26-04, read from CISA's KEV catalog and CISA Vulnrichment by an hourly tiering job |
| 0.22 | 2028-01-08 | KESTREL PMO ISSE | Took up SABER v2.0's AI Assistance in Security Functions outcome and its seven AI-assisted security activities, which wait for Phase 4 at Maturity Level 3 |
| 0.23 | 2028-01-09 | KESTREL PMO ISSE | Replaced DI-2.1's claim that Azure Policy denies console creation, which it cannot do, with the landing zone pipeline, the Tier 0 workstation path, and detection of changes made outside code |
| 0.24 | 2028-01-10 | KESTREL PMO ISSE | Separated recovery objectives, which set backups and recovery, from mission criticality, which sets severity and remediation order, in the Recovery and Risk selections |
| 0.25 | 2028-01-21 | KESTREL PMO ISSE | Recorded CCSD tailoring action 6 as approved in ID-4.6's selection, and limited direct Azure Monitor alerting to the cloud break-glass accounts, since on-premises hosts reach Azure Monitor only through Azure Arc |
| 0.26 | 2028-01-25 | KESTREL PMO ISSE | Added Microsoft Intune to DI-4.1's selection, co-managing the compliance workload so Entra ID receives each workstation's and session host's compliance state (CCB-2027-082) |
| 0.27 | 2028-01-30 | KESTREL PMO ISSE | Took up SABER v2.0's Browser and Development Tool Extension Control under DI-5.1, scheduled with its other activities, CCB-2027-084 |
| 0.28 | 2028-01-30 | KESTREL PMO ISSE | Recorded in RC-3.3 the three rebuild prerequisites not yet built in US Gov Arizona: GitLab and Artifactory backups, a circuit path to an Arizona hub, and a copy of the OpenTofu state |
| 0.29 | 2028-03-01 | KESTREL PMO ISSE | Selected Entrust KeyControl Vault as the KMIP key manager for backup encryption, aligned the DI-5.2 and DI-5.3 tailoring with direct Defender for Endpoint onboarding, and corrected the categorization wording, CCB-2027-093 and CCB-2027-094 |
| 1.0 | 2028-03-27 | KESTREL PMO ISSE | Approved by the program manager after review by the chief engineer, the team leads, the contracting officer, and the budget lead. Each record now carries its story's status from the board, and the quarterly review's steps are set out. Corrected Section 1, which still said the SADD awaited approval |
| 1.1 | 2028-06-03 | KESTREL PMO ISSE | Moved ID-1.1's provisioning from Entra ID Governance to Ansible writing to Active Directory, so no cloud service writes into the Tier 0 directory, and recorded RC-2.3's compliance-mode copy at the alternate site, CCB-2027-110 and CCB-2027-112 |
| 1.2 | 2028-06-30 | KESTREL PMO ISSE | Moved NE-2.7's just-in-time access to Ansible, since Defender for Servers is held, and recorded ID-2.5's device posture as each party's managed egress, CCB-2027-116 |
| 1.3 | 2029-04-05 | KESTREL PMO ISSE | Selected the AI gateway in place of GitLab feature flags for AI-8.14, since the feature flag rules admit no security relevant flag, CCB-2027-175 |
| 1.4 | 2030-01-09 | KESTREL PMO ISSE | Carried the 23 Phase 3 activities that wait on outside parties past their phase, to finish by 2030-05-31, CCB-2027-198 |
| 1.5 | 2030-08-31 | KESTREL PMO ISSE | Took up SABER 2.0. Recorded the 11 activities it added that KESTREL had already performed in their delivered phases, added Phase 5 for the 8 it had not, and pinned 12 delivered activities to the phase they were delivered in, CCB-2027-217 |

---

## 1. Purpose and Source

This plan carries KESTREL's SADD, version 1.0, into RMF Step 3. It records the products and services chosen for each of the SADD's 367 in-scope outcomes and the tailoring each choice needs across the cloud, the data center, the alternate site, and the fleet. It also names the team accountable for delivering each one and places it in a four-phase rollout built around KESTREL's funding, dependencies, and schedule. The AO approved the SADD as version 1.0 on 2027-10-16, and this plan was rebased on it in version 0.15.

**Approving authority note:** the AO approves the SADD, but only the program manager commits the staff, contracts, and budget this plan assumes. The program manager therefore approves this plan.

**Platform choices.** KESTREL standardizes on Microsoft Azure Government at IL5 for the cloud, with US Gov Virginia as the primary region and US Gov Arizona for recovery. Active Directory in the mission data center remains the identity system of record, with Microsoft Entra ID as its cloud projection. Defender for Endpoint, Defender for Identity, Defender for Cloud Apps, and Purview Information Protection come from KESTREL's Microsoft 365 DoD tenant at IL5. A self-hosted Atlassian and GitLab stack inside Platform Prod holds the work itself. Jira tracks the work, GitLab holds source and runs the pipeline, and Confluence holds the governing plans and runbooks. A Palo Alto Networks rule base, managed once in Panorama, runs on both hubs and the alternate site. Splunk in the data center is the security monitoring platform.

**Authorization of each product.** Before any product is bought, Inherited Control Validation (`GV-5.12`) confirms its DoD authorization at the impact level it will run at. A product that fails that check is substituted, and the substitution is recorded in this plan and, if it changes a control's implementation, in the SSP and SCTM.

**Known product risk.** Atlassian has announced the end of its Data Center products. The Configuration Control Board re-evaluates the Jira, Jira Service Management, and Confluence choice by the end of Phase 3, while there is still time to migrate before support ends.

---

## 2. Rollout Phasing Strategy

The phases follow dependencies first. Identity, keys, the pipeline, and logging come before anything that relies on them, and detection comes after the telemetry it reads. Phases are set per activity, since the activities under one outcome often differ in urgency. An activity's SABER Maturity Level sets its default. Level 1, which the SABER marks as required for ATO, keeps its outcome's place in the dependency sequence. That place is its capability's unless the selections place the outcome separately, and the work must land by the end of Phase 3, when the ATO decision is due. Level 2 waits for Phase 2 at the earliest, and Level 3 waits for Phase 4. A pin moves an activity earlier only where KESTREL's design depends on it from the first build, or where building it in costs far less than retrofitting it. Early pins also cover what the interim authorization to test needs in Phase 1, and fleet work proven on the spare stations and the simulator before the fleet integrates. A pin also brings a scan or check forward to the phase of the gate, alert, or workflow that acts on it. It can also bring work forward to precede the first use it protects, such as fuzzing before the first high-to-low transfer. A pin moves one later only where the work cannot start until the fleet or the components it covers arrive, or cannot be used before Phase 2, such as a first periodic review. A pin also holds a delivered activity in the phase it was delivered in when a later SABER release changes its maturity level, so the plan keeps the record of what was built when. Phase 1 runs nine months rather than six, because it holds the foundation every team builds on. Each pin states its reason in its record. Three recovery records, RC-1.1, RC-1.2, and RC-3.1, start in Phase 1 on provisional objectives, ahead of the business impact analysis they depend on. They wait only on the recovery objectives and their provisional figures, not on the full analysis. Where a record needs only part of another outcome, its dependencies name those activities, and the build checks each against that activity's own phase. Records that rely on the interim authorization to test or the interim IRP name those activities in the same way, and run on to the ATO decision and the full IRP. The [dependency graph](https://jessestarkey.github.io/Kestrel/dependencies/) shows every record by the phase it starts in, with what it waits on and what waits on it. A record starts in the phase of its earliest activity and stays open until its last one lands, so one outcome remains one story. Work finishing in Phase 3 is due by 2029-04-30, two months before the ATO decision on 2029-06-30, so the SCA has time to assess it. The assessment's own outputs follow it instead. The SAR and the annual review are due by 2029-05-31, the RAR by 2029-06-09, and the package by 2029-06-15, ahead of the decision on 2029-06-30.

An interim authorization to test (`GV-5.7`) covers Phases 1 to 3. Integration during those phases uses synthetic data, spare aircraft, and the simulator, so no live mission data or flight depends on a system that is not yet authorized. Models train on government-furnished prior collection the AO admits under the interim authorization, plus synthetic and simulator data. They are re-certified once live collection arrives after the ATO.

| Phase | Target Timeframe | Dependencies Satisfied / Rationale | Funding Status | Major Outcomes in This Phase |
|---|---|---|---|---|
| Phase 1, Foundation | 2027-01-01 to 2028-06-30 | Builds what everything else assumes, namely the landing zone and hubs, identity and privileged access, keys and PKI, the pipeline, logging into the security monitoring platform, backups on the four-hour recovery objective, an interim IRP, and the governance bodies and core plans. | Funded (FY27 base RDT&E and O&M, and FY28 base for the extension) | 470 activities. 166 records start here: ID (24), DI (18), NE (17), AP (31), AI (3), DA (22), DE (10), RS (2), RC (7), GV (24), RK (5), CO (3) |
| Phase 2, Protect and Operate | 2028-07-01 to 2028-12-31 | Needs Phase 1 identity, keys, pipeline, and logging. Hardens and watches the estate, and adds application security gates, data protection, the remaining backups and recovery, detection content, and incident response. Stands up the data curation path and the training pipeline. | Funded (FY28 and FY29 base RDT&E and O&M) | 503 activities. 137 records start here: ID (6), DI (9), NE (9), AP (22), AI (37), DA (5), DE (5), RS (18), RC (9), GV (9), RK (4), CO (4) |
| Phase 3, Mission, AI, and Fleet | 2029-01-01 to 2029-06-30 | Needs Phase 2 gates and detection. Runs AI Cyber T&E and Certification to Field for the first models. Builds serving guardrails, retraining, and the fleet and ground segment controls. Ends with the SCA assessment and the ATO decision. | Pending approval (FY29 RDT&E and O&M increment) | 196 activities. 59 records start here: ID (2), DI (2), NE (2), AP (1), AI (40), DE (2), RC (1), GV (1), RK (5), CO (3) |
| Phase 4, Maturity | 2029-07-01 to 2029-12-31 | Needs a fielded system to tune against. Adds the Level 3 maturity outcomes, such as deception, breach and attack simulation, and RASP. | Unfunded (FY29 and FY30 request) | 36 activities. 4 records start here: AP (1), DE (3) |
| Phase 5, SABER 2.0 Increment | 2030-09-01 to 2031-06-30 | Needs the authorized system. Builds the activities SABER 2.0 added after the ATO decision that KESTREL had not already performed, two months ahead of ATO-2030 ending, so the SCA can assess them before reauthorization. | Funded (FY30 and FY31 base O&M) | 8 activities. 1 records start here: AI (1) |

**Carried work.** Phase 4 ended on 2029-12-31 with 23 Phase 3 activities still open. Each waits on a party outside the program: the SCA for the SAR, the RAR, and the annual review, the parent organization's internal review office, an external auditor, or Microsoft's approval of modified content filtering. The authorization package waits on the SAR and RAR in turn. Under CCB-2027-198 the program manager carried these activities past their phase, to finish by 2030-05-31. That is the end the government AO granted on 2030-01-08 for the extended interim authorization to test.

**Phase 5.** SABER 2.0 added 19 activities in KESTREL's scope after the ATO decision of 2030-08-30 (CCB-2027-217). KESTREL had already performed 11 of them, so each is recorded in the phase it was delivered in. The other 8 run in Phase 5, the SABER 2.0 Increment, from 2030-09-01 to 2031-06-30. Phase 5 ends two months before ATO-2030 ends on 2031-08-31, so the SCA can assess its work before reauthorization. Level 1 work normally lands by the end of Phase 3, when the ATO decision was due. The seven Level 1 activities in Phase 5 are exempt from that rule, since the SABER did not contain them when the AO decided. Each is named in its record.

---

## 3. Implementation Record

Each record in Section 4 follows the template's record pattern. Every record cites its SADD outcome by ID rather than restating the design intent or control mapping, which stay in the SADD. Each record also carries a table giving every activity under its outcome its phase and the seven activity-level metadata fields. The metadata is carried from the SABER. It is re-rated only where a governing plan sets a different cadence or a product decision changes the effort, cost, or timing the SABER assumed, and the record marks each re-rated value with its source. An activity that does not apply to KESTREL is marked not applicable with its reason, and the SADD lists the same activities.

Each record's status is its story's status on the board, from the board snapshot taken on 2026-12-29. A story in the backlog or ready to start is Not Started, and a story in progress is In Progress. A Done story is Delivered, and a blocked story is Blocked. The status is refreshed from each snapshot without a new version, since it reports progress rather than changing the plan.

---

## 4. Implementation Records by Focus Area

| Pillar | Focus Area | Records | Activities | Not Started | In Progress | Blocked | Delivered |
|---|---|---|---|---|---|---|---|
| Protect | [ID: Identity](02-identity.md) | 32 | 142 | 0 | 0 | 0 | 32 |
| Protect | [DI: Device and Infrastructure](03-device-and-infrastructure.md) | 29 | 117 | 0 | 1 | 0 | 28 |
| Protect | [NE: Network and Environment](04-network-and-environment.md) | 28 | 125 | 0 | 0 | 0 | 28 |
| Protect | [AP: Application](05-application.md) | 55 | 154 | 0 | 1 | 0 | 54 |
| Protect | [AI: Artificial Intelligence](06-artificial-intelligence.md) | 81 | 191 | 1 | 1 | 0 | 79 |
| Protect | [DA: Data](07-data.md) | 27 | 84 | 0 | 1 | 0 | 26 |
| Operate | [DE: Detection](08-detection.md) | 20 | 99 | 0 | 1 | 0 | 19 |
| Operate | [RS: Response](09-response.md) | 20 | 62 | 0 | 0 | 0 | 20 |
| Operate | [RC: Recovery](10-recovery.md) | 17 | 44 | 0 | 1 | 0 | 16 |
| Manage | [GV: Governance](11-governance.md) | 34 | 126 | 0 | 0 | 0 | 34 |
| Manage | [RK: Risk](12-risk.md) | 14 | 45 | 0 | 0 | 0 | 14 |
| Manage | [CO: Compliance](13-compliance.md) | 10 | 35 | 0 | 0 | 0 | 10 |
| | **Total** | **367** | **1224** | **1** | **6** | **0** | **360** |

---

## 5. Issue Tracker Mapping

KESTREL's issue tracker is Jira Software Data Center in Platform Prod. GitLab merge requests link to their Jira issues through the GitLab integration, and Confluence holds the plans and runbooks the issues point to.

| SABER Level | Issue Tracker Level | Notes |
|---|---|---|
| Focus area | Initiative | One initiative per focus area, in Jira's plans hierarchy |
| Capability | Epic | The capability ID and title become the epic name |
| Outcome | Story | The outcome ID is the story's external ID field, and the story links to the SADD outcome. Its fix version is the phase of its earliest activity |
| Activity | Sub-task | The activity ID is the sub-task's external ID field, and its fix version is its own phase |

**Metadata field carry-over:** each of the seven activity-level fields in Section 4 becomes a Jira custom field on the sub-task. Namely, these are Control Type, Cross-Cutting Discipline, Maturity Model, ConMon Activity, Level of Effort, Cost, and Time Estimation. Each story and sub-task carries its phase as a Jira fix version, and each story carries its Accountable Team in the Jira team field, so the plan's sequence is the tracker's sequence. The import is generated from this plan's records, so no one transcribes it by hand.

**Done and continuous controls.** A story or sub-task is Done once the control is built, accepted, its evidence filed, and the SSP updated. That holds for continuous and periodic controls too, since the card tracks implementing the control, not operating it. From then on, a continuous control's state lives in the security monitoring platform and the continuous monitoring dashboards. A periodic control, such as a quarterly access review, gets its own small issue each cycle on the cadence the continuous monitoring plan sets, linked to the control's sub-task and closed with that cycle's evidence. Each card's ConMon Activity field shows which kind it is, and a saved board view of Done items that are not One-Time lists the controls now in operation.

---

## 6. Contracting and Procurement Cross-References

Each contract below groups the products bought under one vehicle. The Records column counts the Section 4 records that depend on it. Every contract draws from the Standard Security Clause Library (`GV-3.2.1`), and the four marked as needing a new clause must have that clause written before award.

| Contract | Selected Product / Service | Required Contract Clause(s) | Source | Status | Records |
|---|---|---|---|---|---|
| C01 | Microsoft Azure Government (IL5) | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, DFARS 252.239-7010 | Standard Security Clause Library | Open | 133 |
| C02 | Microsoft 365 DoD and Windows enterprise licensing | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, DFARS 252.239-7010 | Standard Security Clause Library | Open | 42 |
| C03 | Atlassian Data Center (Jira Software, Jira Service Management, Confluence) | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery, vulnerability disclosure | Standard Security Clause Library | Open | 128 |
| C04 | GitLab Ultimate, self-managed | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery, vulnerability disclosure | Standard Security Clause Library | Open | 53 |
| C05 | JFrog Artifactory Enterprise+ with Xray, self-hosted | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery, vulnerability disclosure | Standard Security Clause Library | Open | 31 |
| C06 | Splunk Enterprise, Enterprise Security, and SOAR, self-hosted | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery, vulnerability disclosure | Standard Security Clause Library | Open | 87 |
| C07 | CyberArk Privileged Access Manager, self-hosted | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery, vulnerability disclosure | Standard Security Clause Library | Open | 19 |
| C08 | Palo Alto Networks VM-Series, PA-Series, and Panorama | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery, firmware signing | Standard Security Clause Library | Open | 21 |
| C09 | Cisco ACI, APIC, and Identity Services Engine | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery, firmware signing | Standard Security Clause Library | Open | 10 |
| C10 | Entrust nShield 5 HSMs and KeyControl Vault for KMIP | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, FIPS 140-3 Level 3 validation, firmware signing | Standard Security Clause Library | Open | 19 |
| C11 | Keyfactor Command, self-hosted | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery | Standard Security Clause Library | Open | 10 |
| C12 | Infoblox NIOS and Threat Defense | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery | Standard Security Clause Library | Open | 6 |
| C13 | Nozomi Networks Guardian and Central Management Console | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery | Standard Security Clause Library | Open | 8 |
| C14 | Corelight sensors | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery | Standard Security Clause Library | Open | 5 |
| C15 | Veeam Data Platform | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery | Standard Security Clause Library | Open | 15 |
| C16 | NetApp StorageGRID | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, firmware signing | Standard Security Clause Library | Open | 12 |
| C17 | Acalvio ShadowPlex, on-premises | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery | Standard Security Clause Library | Open | 1 |
| C18 | AttackIQ Enterprise, on-premises | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery | Standard Security Clause Library | Open | 1 |
| C19 | Contrast Security Assess and Protect, on-premises | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery | Standard Security Clause Library | Open | 2 |
| C20 | Microchip SyncServer S650 time servers | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, firmware signing | Standard Security Clause Library | Open | 2 |
| C21 | Red Hat Enterprise Linux and Ansible Automation Platform | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery | Standard Security Clause Library | Open | 14 |
| C22 | Pomerium Enterprise, self-hosted | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, SBOM delivery, vulnerability disclosure | Standard Security Clause Library | Open | 3 |
| C23 | Bastille Enterprise RF detection | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, firmware signing | Standard Security Clause Library | Open | 1 |
| C24 | Yubico YubiKey 5 FIPS Series | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, FIPS 140-3 validation | Standard Security Clause Library | Open | 1 |
| C25 | Two diverse data center circuits and the alternate site's circuit | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, path diversity, priority restoration | New clause needed (path diversity, priority restoration) | Open | 3 |
| C26 | Aircraft, ground control station, and launch equipment manufacturer | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, DFARS 252.204-7021, SBOM delivery, firmware signing, onboard TEE support | New clause needed (onboard TEE support) | Open | 20 |
| C27 | Payload Vendor A and Payload Vendor B | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, DFARS 252.204-7021, SBOM delivery, data rights terms | Standard Security Clause Library | Open | 2 |
| C28 | Penetration testing provider, including AI red team | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, DFARS 252.204-7021, rules of engagement | New clause needed (AI red team scope) | Open | 4 |
| C29 | Tenable Attack Surface Management and GitGuardian public monitoring | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver | Standard Security Clause Library | Open | 3 |
| C30 | Blancco Drive Eraser | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver | Standard Security Clause Library | Open | 3 |
| C31 | CSSP service agreement amendment for containment playbooks | Containment role and playbook terms | New clause needed (CSSP containment role) | Open | 5 |
| C32 | Trellix Application Control for the legacy payload processing workstation | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, support for the workstation operating system | Standard Security Clause Library | Option, exercised only if the replacement workstation slips | 1 |
| C33 | Paging service | DFARS 252.204-7012, FAR 52.204-25, FAR 52.204-30, CNSA 2.0 support or an NSA-approved exception or AO waiver, page content limited to an incident ID and severity | Standard Security Clause Library | Open | 3 |

**Government-furnished, so no contract is needed:** CAC PIN reset workstations, DC3's DIB Cybersecurity program, DD Form 2930, DISA SCAP Compliance Checker and STIG Viewer, Iron Bank hardened images from Platform One, Joint Knowledge Online training, Tenable Security Center (ACAS), eMASS, the CSSP, the DISA Boundary Cloud Access Point, the DoD PPSM registry, the DoD Vulnerability Disclosure Program, the PSO's physical access control system, the Supplier Performance Risk System, the cross domain service provider's enterprise CDS.

**Open source, adopted through the ASP's approved component catalog:** Adversarial Robustness Toolbox, Agent Threat Rules, cert-manager, ClamAV, cleanlab, compliance-trestle (OSCAL), CVAT, Flower federated learning, Forensic toolchain (The Sleuth Kit and Autopsy, Volatility 3, Plaso, YARA), Fuzzing harnesses (libFuzzer, AFL++, Jazzer), garak, Gatekeeper and Conftest, Gitleaks pre-commit hooks, Great Expectations, JupyterHub on AKS, KServe, kube-bench, lakeFS, Microsoft Presidio, ModelScan, ONNX Runtime quantization, Open Policy Agent policy decision service, OpenHands, OpenTofu, ORAS offline bundles, OWASP Dependency-Track, promptfoo, PyRIT, Ratify, Self-hosted Evidently, Self-hosted LLM Guard, Self-hosted OpenMetadata, Semantic Kernel, Sigstore Cosign, SonarQube for IDE, STIG Manager, from NIWC Atlantic, Syft (CycloneDX), the Platform Team's landing zone modules derived from Mission Landing Zone, Threagile (the program's custom image, with IL5 and ATLAS risk rules), Trivy misconfiguration scanning.

**Source-available, free to use under its license but not open source, so program legal counsel confirms the terms before adoption:** Packer.

---

## Approval

**Approved By:** Dana Whitfield, the KESTREL program manager, under Security Implementation Plan (`GV-5.2`). The program manager commits the engineering staff, contracts, and budget this plan assumes, so the approval rests there rather than with the AO or the Configuration Control Board. The Governance Program Charter gives the board the governing plans and the changes that shape the system, and this plan is neither.

**Reviewed By:** Before approval, each party whose commitments the plan assumes reviewed the part that binds it:

- The chief engineer and the performer's team leads reviewed each record's team, phase, and dependencies against their staffing.
- The contracting officer reviewed Section 6's contract vehicles, including the four contracts that need a new clause before award.
- The program's budget lead reviewed each funding line and each phase's funding status.
- The ISSM reviewed the Phase 1 work the interim authorization to test depends on.

**Circulated To:** the performer's team leads, the contracting officer, the program's budget lead, the ISSM, and the CSSP for its containment role.

**Approval Date:** 2028-03-27.

**Published To:** Confluence, with the stories and sub-tasks imported into Jira from this plan's records, so the approved sequence is the board's sequence.

**Approving a revision.** The PMO ISSE drafts each revision and the team leads review it. The program manager approves any revision that moves a phase, a team, a funding line, or a product. A product substitution that changes how a control is implemented also goes through Security Impact Analysis (`GV-5.11`) and the Configuration Control Board before the revision is approved. A refresh of record status from the board needs no approval, since it changes nothing the plan commits to.

---

## Periodic Review and Revision

**Review Cadence:** quarterly, by the PMO ISSE and the team leads, with each revision approved by the program manager. Each review is a recurring issue on the board, and it has four steps:

1. Compare each record's status with its story, and each phase's progress with its end date.
2. Confirm each phase's funding status with the budget lead, and each contract's status with the contracting officer.
3. List each dependency that slipped, and re-run the build's dependency order check.
4. List each product substituted or still awaiting its authorization check, and carry any change to a control's implementation into the SSP and the SCTM.

The review ends with a revision when any step changes the plan. When none does, the PMO ISSE records the review on its issue, so the plan's currency is shown either way.

**Revision Triggers:**
- A selected product is substituted, including after a failed authorization check
- A SADD revision adds or removes an outcome
- A dependency slips, or a phase's funding status changes
- The Atlassian Data Center decision is made

Where a substitution changes what a control's implementation actually is, not just which product provides it, the change also goes to the SSP and the SCTM.
