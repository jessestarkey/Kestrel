# RC: Recovery

*KESTREL Security Implementation Plan, Section 4 (Operate). Each record implements the outcome of the same ID in the [SADD](../03-sadd/10-recovery.md), which holds its design intent and control mapping. See the [index](index.md) for the phases, issue tracker mapping, and contracts. Activity-level metadata is carried from the SABER.*

## RC-1: Backup Automation and Coverage

### RC-1.1: Backup Coverage Strategy

**Selected Tool / Product / Service:** Jira Service Management Assets, Confluence Data Center

**Environment-Specific Tailoring:** Each asset carries a recovery-objective tag and a mission-criticality tag in Jira Service Management Assets, both set from the business impact analysis. Assets on the four-hour objective are tagged in Phase 1 against provisional figures. The tags are confirmed when the analysis completes in Phase 2. HSM key backups go only to the alternate site's nShield, wrapped, and never to Veeam.

**Accountable Team:** Platform Team

**Dependencies:** DI-1.3, RK-3.2.1, RC-3.1.1

**Funding Line:** FY27, FY28, and FY29 O&M, platform and security operations

**Rollout Phase:** Phase 1, Foundation, with work through Phase 2

**Target Date / Sprint:** 2028-12-31

**Contracting / Procurement Reference:** [C03](index.md#6-contracting-and-procurement-cross-references)

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-1.1.1: Backup Scope/Coverage Requirements Definition | 1 (pinned) | Documentation | None | Level 1 | Periodic (Annual) | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
| RC-1.1.2: Coverage Gap Analysis across Supported, Unsupported, and OT/Legacy Backup Workstreams | 2 | Process | None | Level 1 | Periodic (Annual) | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
| RC-1.1.3: Backup Coverage Strategy Periodic Review and Update | 2 | Documentation | None | Level 1 | Periodic (Annual) | Low | One-Time: Low; Recurring: Low | Short-term (1–3 months) |

**Pinned:** RC-1.1.1: The four-hour services are built in Phase 1, so their backups start then. Provisional objectives hold until the Phase 2 business impact analysis confirms them.

### RC-1.2: Automated Backup for Supported Services

**Selected Tool / Product / Service:** Veeam Data Platform, Azure Backup, NetApp StorageGRID with S3 Object Lock, Azure Blob Storage with immutability policies

**Environment-Specific Tailoring:** Azure Backup protects cloud services in immutable vaults copied to US Gov Arizona. Veeam protects the data center, with copies to the alternate site and to immutable Blob storage in the second region. Services on the four-hour objective are protected from Phase 1 under provisional figures, and the rest join in Phase 2. The pipeline and Ansible bind each resource to its objective's policy.

**Accountable Team:** Platform Team

**Dependencies:** DI-1.3, DA-3.5, RC-3.1.1, IL5 cloud provider

**Funding Line:** FY27, FY28, and FY29 O&M, platform and security operations

**Rollout Phase:** Phase 1, Foundation, with work through Phase 2

**Target Date / Sprint:** 2028-12-31

**Contracting / Procurement Reference:** [C15](index.md#6-contracting-and-procurement-cross-references), [C01](index.md#6-contracting-and-procurement-cross-references), [C16](index.md#6-contracting-and-procurement-cross-references)

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-1.2.1: Automated Backup Job Deployment and Scheduling | 1 (pinned) | Technical | Automate | Level 1 | Continuous | Moderate | One-Time: Moderate; Recurring: Moderate | Short-term (1–3 months) |
| RC-1.2.2: Backup Schedule/Retention/Scope Parameter Configuration | 1 (pinned) | Technical | None | Level 1 | Periodic (Annual) | Low | One-Time: Low; Recurring: Moderate | Short-term (1–3 months) |

**Pinned:** RC-1.2.1 and RC-1.2.2: The four-hour services are built in Phase 1, so their backups start then. Provisional objectives hold until the Phase 2 business impact analysis confirms them.

### RC-1.3: Backup Unsupported Services

**Selected Tool / Product / Service:** Veeam Data Platform, Ansible Automation Platform

**Environment-Specific Tailoring:** Ansible jobs export Jira Service Management, the ACI controller, the vault contents, and the network appliances on their tier's schedule. Veeam protects the exports. Foundation model deployments are code, so they need no backup.

**Accountable Team:** Platform Team

**Dependencies:** RC-1.2

**Funding Line:** FY28 and FY29 O&M, platform and security operations

**Rollout Phase:** Phase 2, Protect and Operate

**Target Date / Sprint:** 2028-12-31

**Contracting / Procurement Reference:** [C15](index.md#6-contracting-and-procurement-cross-references), [C21](index.md#6-contracting-and-procurement-cross-references)

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-1.3.1: Native Backups | 2 | Technical | None | Level 1 | Continuous | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
| RC-1.3.2: Custom Backups | 2 | Technical | None | Level 1 | Continuous | High | One-Time: Moderate; Recurring: Moderate | Medium-term (3–6 months) |

### RC-1.4: OT/Legacy Configuration and Engineering Backup

**Selected Tool / Product / Service:** the aircraft and ground equipment manufacturer's tools, Veeam Data Platform

**Environment-Specific Tailoring:** Fleet Operations captures station configuration, launch equipment logic, and aircraft firmware with the manufacturers' offline tools, in maintenance windows only. Captures go to Veeam without datalink key material. An emergency restore outside a window needs the operations lead.

**Accountable Team:** Fleet Operations

**Dependencies:** RC-1.2, DA-3.4, Aircraft and ground equipment manufacturers

**Funding Line:** FY29 RDT&E, fleet integration, with the Phase 3 share pending approval

**Rollout Phase:** Phase 3, Mission, AI, and Fleet

**Target Date / Sprint:** 2029-04-30

**Contracting / Procurement Reference:** [C26](index.md#6-contracting-and-procurement-cross-references), [C15](index.md#6-contracting-and-procurement-cross-references)

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-1.4.1: Engineering Workstation/PLC Configuration Backup | 3 | Technical | None | Level 1 | Periodic (Event-Driven) | High | One-Time: Moderate; Recurring: Low | Medium-term (3–6 months) |
| RC-1.4.2: OT Asset Firmware and Configuration Version Archival | 3 | Technical | None | Level 1 | Periodic (Event-Driven) | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
| RC-1.4.3: OT Backup Restoration Coordination with Plant Operations | 3 | Process | None | Level 1 | Periodic (Event-Driven) | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |

### RC-1.5: Backup Policy Enforcement

**Selected Tool / Product / Service:** Azure Policy, Veeam Data Platform, OpenTofu

**Environment-Specific Tailoring:** Azure Policy and the OpenTofu modules bind each resource's Azure Backup policy from its recovery-objective tag. The pipeline rejects an untagged resource. Veeam policies on premises follow the same objectives.

**Accountable Team:** Platform Team

**Dependencies:** RC-1.2

**Funding Line:** FY28 and FY29 O&M, platform and security operations

**Rollout Phase:** Phase 2, Protect and Operate

**Target Date / Sprint:** 2028-12-31

**Contracting / Procurement Reference:** [C01](index.md#6-contracting-and-procurement-cross-references), [C15](index.md#6-contracting-and-procurement-cross-references), plus open source components

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-1.5.1: Automated Backup Policy Assignment/Binding to In-Scope Resources | 2 | Technical | Automate | Level 1 | Continuous | Moderate | One-Time: Moderate; Recurring: Low | Short-term (1–3 months) |
| RC-1.5.2: Backup Policy Definition and Scope/Retention Standards | 2 | Documentation | None | Level 1 | Periodic (Annual) | Low | One-Time: Low; Recurring: Low | Short-term (1–3 months) |

### RC-1.6: Backup Health and Operations Monitoring

**Selected Tool / Product / Service:** Veeam Data Platform, Azure Backup, Splunk Enterprise

**Environment-Specific Tailoring:** Veeam and Azure Backup job results go to Splunk, and a failure alerts the Platform Team's backup operators. IT Operations runs the routine checks, a sample is test-restored each week, and a Splunk dashboard shows each tier's state.

**Accountable Team:** Platform Team

**Dependencies:** RC-1.2, DE-3.1

**Funding Line:** FY27, FY28, and FY29 O&M, platform and security operations

**Rollout Phase:** Phase 1, Foundation, with work through Phase 2

**Target Date / Sprint:** 2028-12-31

**Contracting / Procurement Reference:** [C15](index.md#6-contracting-and-procurement-cross-references), [C01](index.md#6-contracting-and-procurement-cross-references), [C06](index.md#6-contracting-and-procurement-cross-references)

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-1.6.1: Backup Health Monitoring | 1 (pinned) | Technical | None | Level 1 | Continuous | Low | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
| RC-1.6.2: Alert Configuration | 1 (pinned) | Technical | None | Level 1 | Continuous | Low | One-Time: Low; Recurring: Low | Immediate (less than one sprint) |
| RC-1.6.3: Backup Integrity/Restorability Verification | 2 | Technical | Automate | Level 1 | Periodic (Monthly) | Moderate | One-Time: Low; Recurring: Moderate | Short-term (1–3 months) |
| RC-1.6.4: Backup/DR Posture Dashboard | 2 | Technical | Visualize | Level 2 | Continuous | Moderate | One-Time: Moderate; Recurring: Low | Short-term (1–3 months) |

**Pinned:** RC-1.6.1: Four-hour backups start in Phase 1, so their job health is watched from then. RC-1.6.2: Four-hour backups start in Phase 1, so a failed job must alert from then.

### RC-1.7: Backup Compliance and Coverage Monitoring

**Selected Tool / Product / Service:** Jira Service Management Assets, Veeam Data Platform, Azure Backup

**Environment-Specific Tailoring:** A weekly job compares Jira Service Management Assets with what Veeam and Azure Backup protect, at each tier's settings. A gap opens a ticket to the owning team, and fleet capture gaps go to Fleet Operations.

**Accountable Team:** Platform Team

**Dependencies:** RC-1.2, DI-1.1

**Funding Line:** FY28 and FY29 O&M, platform and security operations

**Rollout Phase:** Phase 2, Protect and Operate

**Target Date / Sprint:** 2028-12-31

**Contracting / Procurement Reference:** [C03](index.md#6-contracting-and-procurement-cross-references), [C15](index.md#6-contracting-and-procurement-cross-references), [C01](index.md#6-contracting-and-procurement-cross-references)

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-1.7.1: Backup Policy/Retention Compliance Monitoring | 2 | Technical | None | Level 1 | Continuous | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
| RC-1.7.2: Backup Coverage Gap Identification and Remediation | 2 | Process | None | Level 1 | Periodic (Monthly) | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |

## RC-2: Backup Data Protection

### RC-2.1: Backup Access and Operations Security

**Selected Tool / Product / Service:** Veeam Data Platform, Azure Backup, CyberArk Privileged Access Manager, Splunk Enterprise

**Environment-Specific Tailoring:** Every Veeam role is Tier 0, held through vaulted accounts that the Tier 0 administrators check out of CyberArk. Deleting backups or shortening retention needs a second approver through CyberArk, and the console requires MFA. Azure Backup's multi-user authorization uses a Resource Guard held by the Tier 0 administrators. The Security Team audits every such action in Splunk.

**Accountable Team:** Platform Team

**Dependencies:** RC-1.2, DA-3.5, DE-3.1

**Funding Line:** FY27, FY28, and FY29 O&M, platform and security operations

**Rollout Phase:** Phase 1, Foundation, with work through Phase 2

**Target Date / Sprint:** 2028-12-31

**Contracting / Procurement Reference:** [C15](index.md#6-contracting-and-procurement-cross-references), [C01](index.md#6-contracting-and-procurement-cross-references), [C07](index.md#6-contracting-and-procurement-cross-references), [C06](index.md#6-contracting-and-procurement-cross-references)

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-2.1.1: Access Control Configuration | 1 (pinned) | Technical | None | Level 1 | Periodic (Quarterly) | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
| RC-2.1.2: Destructive Backup Operation Protection | 2 | Technical | None | Level 2 | Continuous | Moderate | One-Time: Moderate; Recurring: Low | Short-term (1–3 months) |

**Pinned:** RC-2.1.1: The four-hour services are built in Phase 1, so their backups start then. Provisional objectives hold until the Phase 2 business impact analysis confirms them.

### RC-2.2: Backup Data Encryption

**Selected Tool / Product / Service:** Veeam Data Platform, Azure Backup, Entrust nShield 5 HSMs, Entrust KeyControl Vault for KMIP, Azure Key Vault Premium

**Environment-Specific Tailoring:** Veeam encrypts each backup job under its own key pair in Entrust KeyControl, which is rooted in the nShield HSMs, since Veeam needs a KMIP key manager. Azure Backup vaults use customer-managed keys in Key Vault Premium. Each mission team's zone has its own key and vault.

**Accountable Team:** Platform Team

**Dependencies:** RC-1.2, DA-3.5

**Funding Line:** FY27, FY28, and FY29 O&M, platform and security operations

**Rollout Phase:** Phase 1, Foundation, with work through Phase 2

**Target Date / Sprint:** 2028-12-31

**Contracting / Procurement Reference:** [C15](index.md#6-contracting-and-procurement-cross-references), [C01](index.md#6-contracting-and-procurement-cross-references), [C10](index.md#6-contracting-and-procurement-cross-references)

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-2.2.1: Encryption Configuration | 1 (pinned) | Technical | None | Level 1 | Continuous | Low | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
| RC-2.2.2: Backup Encryption Key Lifecycle Management | 1 (pinned) | Technical | None | Level 1 | Periodic (Annual) | Moderate | One-Time: Low; Recurring: Moderate | Short-term (1–3 months) |

**Pinned:** RC-2.2.1 and RC-2.2.2: The four-hour services are built in Phase 1, so their backups start then. Provisional objectives hold until the Phase 2 business impact analysis confirms them.

### RC-2.3: Backup Immutability and Redundancy

**Selected Tool / Product / Service:** Veeam Data Platform, NetApp StorageGRID with S3 Object Lock, Azure Blob Storage with immutability policies, Azure Backup

**Environment-Specific Tailoring:** Every copy is locked until its retention expires. A StorageGRID bucket at the alternate site holds each backup set's copy under compliance-mode S3 Object Lock. The hardened repositories and the Veeam copy in US Gov Arizona are in governance mode, as Veeam supports them. Copies go to the alternate site and to US Gov Arizona. A spill in a locked copy is sanitized by destroying its backup set's key.

**Accountable Team:** Platform Team

**Dependencies:** RC-1.2, DA-3.5, Parent organization's alternate site, IL5 cloud provider

**Funding Line:** FY27, FY28, and FY29 O&M, platform and security operations

**Rollout Phase:** Phase 1, Foundation, with work through Phase 2

**Target Date / Sprint:** 2028-12-31

**Contracting / Procurement Reference:** [C15](index.md#6-contracting-and-procurement-cross-references), [C16](index.md#6-contracting-and-procurement-cross-references), [C01](index.md#6-contracting-and-procurement-cross-references)

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-2.3.1: Immutability Configuration | 1 (pinned) | Technical | None | Level 1 | Continuous | Moderate | One-Time: Low; Recurring: Moderate | Short-term (1–3 months) |
| RC-2.3.2: Geographic Redundancy | 2 | Technical | None | Level 2 | Continuous | Moderate | One-Time: Moderate; Recurring: High | Medium-term (3–6 months) |

**Pinned:** RC-2.3.1: The four-hour services are built in Phase 1, so their backups start then. Provisional objectives hold until the Phase 2 business impact analysis confirms them.

## RC-3: Recovery Readiness

### RC-3.1: Recovery Objective Definition (RTO/RPO)

**Selected Tool / Product / Service:** Confluence Data Center

**Environment-Specific Tailoring:** The program manager approves each recovery objective's figures from the business impact analysis. Provisional objectives hold from Phase 1 until that analysis confirms them in Phase 2. Aircraft storage modules keep each recording until its backup completes. A system that misses its objective in a test is raised to the AO.

**Accountable Team:** Program Office (program manager)

**Dependencies:** RK-3.2.1

**Funding Line:** FY27, FY28, and FY29 program management

**Rollout Phase:** Phase 1, Foundation, with work through Phase 2

**Target Date / Sprint:** 2028-12-31

**Contracting / Procurement Reference:** [C03](index.md#6-contracting-and-procurement-cross-references)

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-3.1.1: RTO/RPO Determination per Recovery Tier | 1 (pinned) | Documentation | None | Level 1 | Periodic (Annual) | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
| RC-3.1.2: RTO/RPO Validation against Actual Recovery Test Results | 2 | Process | None | Level 1 | Periodic (Annual) | Low | One-Time: Low; Recurring: Low | Short-term (1–3 months) |

**Pinned:** RC-3.1.1: The four-hour services are built in Phase 1, so their backups start then. Provisional objectives hold until the Phase 2 business impact analysis confirms them.

### RC-3.2: Backup Recovery Testing

**Selected Tool / Product / Service:** Veeam Data Platform, Azure Backup, JFrog Artifactory

**Environment-Specific Tailoring:** The Platform Team restores a quarterly sample from every tier using only the written procedure. The identity provider and one mission team's prod spoke are fully restored once a year. Fleet capture restores to spares or the simulator join in Phase 3, once captures exist. The registry restore re-verifies every signature.

**Accountable Team:** Platform Team, with Fleet Operations for fleet captures

**Dependencies:** RC-1.2, RC-3.1

**Funding Line:** FY28 and FY29 O&M, platform and security operations, with the fleet slice as RDT&E fleet integration, with the Phase 3 share pending approval

**Rollout Phase:** Phase 2, Protect and Operate, with work through Phase 3

**Target Date / Sprint:** 2029-04-30

**Contracting / Procurement Reference:** [C15](index.md#6-contracting-and-procurement-cross-references), [C01](index.md#6-contracting-and-procurement-cross-references), [C05](index.md#6-contracting-and-procurement-cross-references)

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-3.2.1: Recovery Testing Strategy | 2 | Documentation | None | Level 1 | Periodic (Annual) | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
| RC-3.2.2: Recovery Procedure Validation | 2 | Process | None | Level 1 | Periodic (Quarterly) | High | One-Time: Low; Recurring: Moderate | Medium-term (3–6 months) |

### RC-3.3: Disaster Recovery Capabilities

**Selected Tool / Product / Service:** OpenTofu, Veeam Data Platform, Active Directory Domain Services, Active Directory Certificate Services, CyberArk Privileged Access Manager, ExpressRoute circuits from two carriers and the alternate site's circuit, Infoblox NIOS

**Environment-Specific Tailoring:** OpenTofu rebuilds the cloud spokes in US Gov Arizona after the repository and runners are restored there. The alternate site's standby directory, issuing authority, DNS, and CyberArk vault take over if the data center is lost. A failover exercise runs each year. Three prerequisites are not yet built. GitLab's and Artifactory's backups must reach the Arizona store, the circuits need a path to an Arizona hub, and the OpenTofu state needs a copy there.

**Accountable Team:** Platform Team

**Dependencies:** RC-1.2, RC-3.1, RC-3.4, RC-4.1, NE-2.1, Parent organization's alternate site, IL5 cloud provider

**Funding Line:** FY28 and FY29 O&M, platform and security operations

**Rollout Phase:** Phase 2, Protect and Operate

**Target Date / Sprint:** 2028-12-31

**Contracting / Procurement Reference:** [C15](index.md#6-contracting-and-procurement-cross-references), [C02](index.md#6-contracting-and-procurement-cross-references), [C07](index.md#6-contracting-and-procurement-cross-references), [C25](index.md#6-contracting-and-procurement-cross-references), [C12](index.md#6-contracting-and-procurement-cross-references), plus open source components

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-3.3.1: Full-Scale Disaster Recovery/Failover Exercise | 2 | Process | None | Level 1 | Periodic (Annual) | High | One-Time: High; Recurring: High | Medium-term (3–6 months) |
| RC-3.3.2: CP Tabletop Exercise Facilitation | 2 | Process | None | Level 1 | Periodic (Semi-Annual) | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
| RC-3.3.3: DR Exercise Findings Remediation and Plan Update | 2 | Process | None | Level 1 | Periodic (Event-Driven) | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |

### RC-3.4: Alternate Site and Telecommunications Readiness

**Selected Tool / Product / Service:** ExpressRoute circuits from two carriers and the alternate site's circuit, Entrust nShield 5 HSMs, Veeam Data Platform

**Environment-Specific Tailoring:** The data center's two circuits come from different carriers to different meet-me points, and traffic fails between them each quarter. The alternate site's own circuit is proven in the yearly failover exercise. The alternate site holds the warm standbys, the second nShield, and the backup copies. Services on the one-day objective restore into recovery spokes in US Gov Arizona.

**Accountable Team:** Platform Team

**Dependencies:** RC-3.1, NE-2.1, Parent organization's alternate site, Circuit carriers, DISA network services

**Funding Line:** FY28 and FY29 O&M, platform and security operations

**Rollout Phase:** Phase 2, Protect and Operate

**Target Date / Sprint:** 2028-12-31

**Contracting / Procurement Reference:** [C25](index.md#6-contracting-and-procurement-cross-references), [C10](index.md#6-contracting-and-procurement-cross-references), [C15](index.md#6-contracting-and-procurement-cross-references)

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-3.4.1: Alternate Processing/Work Site Designation and Agreement | 2 | Process | None | Level 1 | Periodic (Annual) | High | One-Time: High; Recurring: High | Long-term (6+ months) |
| RC-3.4.2: Alternate Telecommunications Service Agreement and Redundancy | 2 | Technical | None | Level 1 | Periodic (Annual) | High | One-Time: High; Recurring: High | Long-term (6+ months) |

### RC-3.5: Manual/Fail-Safe Operational Fallback Readiness

**Selected Tool / Product / Service:** Confluence Data Center

**Environment-Specific Tailoring:** Stations fly on local smart card sign-in, and aircraft keep recordings on their storage modules until the lake returns. The program manager authorizes entering and ending fallback. Fleet drills start when the fleet integrates in Phase 3.

**Accountable Team:** Fleet Operations, with the mission teams

**Dependencies:** RC-3.1

**Funding Line:** FY28 and FY29 RDT&E, fleet integration, with the Phase 3 share pending approval

**Rollout Phase:** Phase 2, Protect and Operate, with work through Phase 3

**Target Date / Sprint:** 2029-04-30

**Contracting / Procurement Reference:** [C03](index.md#6-contracting-and-procurement-cross-references)

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-3.5.1: Manual Operational Procedure Documentation | 2 | Documentation | None | Level 2 | Periodic (Annual) | Moderate | One-Time: Low; Recurring: Low | Medium-term (3–6 months) |
| RC-3.5.2: Fail-Safe/Degraded-Mode Operational Training and Drills | 2 | Process | None | Level 1 | Periodic (Annual) | Moderate | One-Time: Low; Recurring: Moderate | Short-term (1–3 months) |
| RC-3.5.3: Fallback Trigger Criteria and Activation Authority Definition | 2 | Documentation | None | Level 2 | Periodic (Annual) | Low | One-Time: Low; Recurring: Low | Short-term (1–3 months) |

### RC-3.6: System Restoration and Reconstitution

**Selected Tool / Product / Service:** Veeam Data Platform, OpenTofu

**Environment-Specific Tailoring:** Veeam restores the data center's systems, and OpenTofu rebuilds the cloud spokes, in the recovery tier order CP Section 3 sets, from the copy Pre-Restoration Clean-State Verification released after a security incident. Each restored system is validated against the CP's known state before it returns to service. Transaction log replay onto a restored database is planned for Phase 5.

**Accountable Team:** Platform Team

**Dependencies:** RC-3.1, RC-4.1, RC-1.2, RS-3.6

**Funding Line:** FY28, FY29, FY30, and FY31 O&M, platform and security operations, with the Phase 5 share in the SABER 2.0 increment

**Rollout Phase:** Phase 2, Protect and Operate, with work through Phase 5

**Target Date / Sprint:** 2031-06-30

**Contracting / Procurement Reference:** [C15](index.md#6-contracting-and-procurement-cross-references), plus open source components

**Status:** In Progress

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-3.6.1: Prioritized System Restoration | 2 | Process | None | Level 1 | Periodic (Event-Driven) | High | One-Time: Low; Recurring: Moderate | Short-term (1–3 months) |
| RC-3.6.2: Reconstitution Validation and Return to Service | 2 | Process | None | Level 1 | Periodic (Event-Driven) | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
| RC-3.6.3: Transaction-Level Recovery | 5 (pinned) | Technical | None | Level 1 | Periodic (Event-Driven) | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |

**Pinned:** RC-3.6.3: SABER 2.0 added it after the ATO decision, so it is scheduled in the SABER 2.0 increment (CCB-2027-217).

## RC-4: Contingency Planning

### RC-4.1: Contingency Plan (CP)

**Selected Tool / Product / Service:** Confluence Data Center

**Environment-Specific Tailoring:** The CP lives in Confluence, with a printed copy at each site so it survives the loss of the identity provider. Fleet Operations writes the fleet and ground segment sections, and activating the alternate site is an AO review trigger.

**Accountable Team:** Platform Team, with Fleet Operations for the fleet sections

**Dependencies:** GV-5.1, RC-3.1, RK-3.2

**Funding Line:** FY28 and FY29 O&M, platform and security operations, with the fleet slice as RDT&E fleet integration

**Rollout Phase:** Phase 2, Protect and Operate

**Target Date / Sprint:** 2028-12-31

**Contracting / Procurement Reference:** [C03](index.md#6-contracting-and-procurement-cross-references)

**Status:** Delivered

**Activity-Level Metadata:**

| Activity | Phase | Control Type | Cross-Cutting Discipline | Maturity Model | ConMon Activity | Level of Effort | Cost | Time Estimation |
|---|---|---|---|---|---|---|---|---|
| RC-4.1.1: CP Development and Authoring | 2 | Documentation | None | Level 1 | One-Time | Moderate | One-Time: Moderate; Recurring: Low | Short-term (1–3 months) |
| RC-4.1.2: CP Review and Approval | 2 | Process | None | Level 1 | Periodic (Event-Driven) | Low | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
| RC-4.1.3: CP Periodic Review and Revision | 2 | Documentation | None | Level 1 | Periodic (Annual) | Low | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
| RC-4.1.4: Contingency Roster and Contact Information | 2 | Process | None | Level 1 | Periodic (Annual) | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
| RC-4.1.5: Contingency Information Sharing and Disclosure Procedures | 2 | Documentation | None | Level 1 | Periodic (Annual) | Moderate | One-Time: Low; Recurring: Low | Short-term (1–3 months) |
