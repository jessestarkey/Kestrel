# KESTREL Security Architecture and Design Document (SADD)

> **Notional system.** KESTREL is fictional. The names, dates, and decisions below are invented to show a SADD in progress, and nothing here describes a real program or a real authorization.

This SADD is KESTREL's RMF "Step 2.5: Design." It turns the control set the AO approved in the [CCSD](../02-ccsd.md) into an architecture KESTREL's engineers can build, using the SABER 2.0 as the outcome catalog. It is split across files so each focus area can be read and revised on its own. This file holds the document-wide sections, and each focus area's file holds its part of Section 5.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| SADD Version | 1.1 |
| Date | 2030-08-31 |
| Prepared By | KESTREL PMO ISSE |
| Approved By | Submitted to the KESTREL Authorizing Official (AO) on 2030-08-31. Version 1.0, approved by the AO on 2027-10-16, stays the design basis until the AO approves 1.1 |
| Classification / Handling | Notional, Unclassified |
| Security Categorization | Confidentiality High, Integrity High, Availability Moderate (see Section 2) |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-11 | KESTREL PMO ISSE | Initial draft with the document-wide sections and the Identity focus area |
| 0.2 | 2026-11-11 | KESTREL PMO ISSE | Wrote the remaining eleven focus areas, for AO approval |
| 0.3 | 2026-11-17 | KESTREL PMO ISSE | Applied the independent reviews of every focus area. Brought privileged access workstations into scope and took classified endpoint monitoring out. Added flows F29 to F38, the Microsoft 365 DoD tenant, and a second data center circuit |
| 0.4 | 2026-11-20 | KESTREL PMO ISSE | Moved to SABER v2.0 (in progress), adding agent memory and capability composition to the design and scoping multi-agent orchestration out. Added the developer coding agent and flow F39. |
| 0.5 | 2026-11-24 | KESTREL PMO ISSE | Separated model and use case governance, admitted platform models, and corrected the exception approval wording |
| 0.6 | 2026-11-25 | KESTREL PMO ISSE | Recorded the SCTM's full selection check in the gap register, with the outcome holding each unclaimed control and the proposed system-wide owners |
| 0.7 | 2026-11-25 | KESTREL PMO ISSE | Took up the 19 control claims SABER v2.0 added from the SCTM's findings, and closed their gap register rows |
| 0.8 | 2026-11-25 | KESTREL PMO ISSE | Added detection rules and emulation for the AI models and agents, and ATLAS to the detection coverage review, under SABER v2.0 |
| 0.9 | 2026-11-25 | KESTREL PMO ISSE | Allowed persistent memory for an agent the review board approves, with the coding agent as the first, and kept agents that reach the fleet stateless |
| 0.10 | 2026-11-26 | KESTREL PMO ISSE | Took up the 21 claims SABER v2.0 added for controls the design met unclaimed, closed their gap register rows, and recorded portable storage sanitization as not applicable |
| 0.11 | 2026-11-30 | KESTREL PMO ISSE | Took up the AC-18(5) claim SABER v2.0 added for antenna and transmit power, closing the last unassigned control |
| 1.0 | 2027-10-16 | KESTREL PMO ISSE | Approved by the AO as KESTREL's design basis, after the AO approved CCSD version 1.1 the same day. The approval came about eleven months after version 0.8 was submitted |
| 1.1 | 2030-08-31 | KESTREL PMO ISSE | Took up SABER 2.0, adding Inference Session and Cache Isolation (`AI-8.17`), System Restoration and Reconstitution (`RC-3.6`), 14 activities under existing outcomes, the CO-2.3 rename, and the SABER's maturity, text, and claim changes, CCB-2027-217. Submitted to the AO for approval |

---

## 1. Purpose and Scope

This SADD translates the control set the AO approved in CCSD version 1.0 into KESTREL's security architecture, applying the SABER's POMAV model (Protect, Operate, Manage, Automate, Visualize). It sits between RMF Step 2 (Select), which produced the approved control set, and RMF Step 3 (Implement), which produces the Security Implementation Plan. It ends where implementation begins.

It covers the one KESTREL authorization boundary, namely the IL5 cloud's hub and ten spokes, the on-premises mission data center and its alternate site, and the UAS fleet. The IL6 enclave is a separate system with its own SADD. This document designs only KESTREL's side of the cross domain connection to it.

**Boundary case-outs:**

- **Personnel and physical security** belong to the PSO, as the SABER itself excludes them. Where an outcome depends on them, such as badge events at the operating sites, its External Dependencies field names the dependency.
- **Enterprise email and collaboration** come from the parent organization and are outside the boundary.
- **Airworthiness** is certified separately. This document covers the cybersecurity of the aircraft and ground systems, not their flight safety.

---

## 2. System Categorization and Tailoring Basis

| Element | Value |
|---|---|
| Authorization Framework | DoD RMF (DoDI 8510.01) |
| Cloud Impact Level (DoD Cloud Computing SRG) | IL5 |
| FIPS 199 / CNSSI 1253 Impact Level (Confidentiality) | High |
| FIPS 199 / CNSSI 1253 Impact Level (Integrity) | High |
| FIPS 199 / CNSSI 1253 Impact Level (Availability) | Moderate |
| Resulting NIST SP 800-53 Rev 5 Baseline | Selected per objective under CNSSI 1253, from the High confidentiality, High integrity, and Moderate availability columns |
| Categorization and Control Selection Document (CCSD) | Version 1.1, approved by the AO on 2027-10-16. Version 1.0 was approved on 2026-10-02, and 1.1 changes no impact value or control selection. It adds the alternate site to the boundary, along with the performer interconnection, the in-boundary foundation model, and the Microsoft 365 DoD tenant. It also adds the vendor and parent organization device paths, tailoring action 6, and the contingent recast of action 3. |

The PMO ISSE drafted the CCSD, the SCA reviewed it, and the AO approved version 1.0 and then version 1.1. This SADD is built against version 1.1 and does not re-derive it. A CCSD revision that changes the approved control set is a revision trigger. High confidentiality comes from one information type, the command link and root signing key material, which lives only in the HSMs and the datalink crypto modules. The design concentrates its High confidentiality controls there.

**Applicable overlays,** carried from CCSD Section 6:

| Overlay | Applies? | Notes |
|---|---|---|
| SAP Overlay(s) | No | KESTREL is not a special access program. |
| Classified Information Overlay | No | KESTREL holds no classified information. |
| Privacy Overlay (Low / Moderate / High) | Yes, Low | Incidental imagery of people in raw collection, never indexed or retrieved by person. |
| Intelligence Community (IC) Overlay | No | KESTREL is a DoD system under a DoD AO. |
| Space Platform Overlay | No | |
| Cloud Computing Overlay | Yes | Every IL5 spoke and the cloud hub, together with the SRG's IL5 requirements. |
| Cross Domain Solution (CDS) Overlay | No | The enterprise provider's cross domain solution carries it. KESTREL's side falls under Cross Domain Solution (CDS) Transfer Procedures (`NE-2.10`). |
| NIST SP 800-82 Rev. 3 OT Overlay | Yes | The UAS fleet. |
| DoD AI Cybersecurity Risk Management Tailoring Guide | Yes, as tailoring guidance | The detection models, the LLM analyst assistant, and the mission-planning agent. |

**Adjacent compliance regimes.** Three regimes bear on KESTREL without modifying its control baseline, so they are tracked outside this document. Airworthiness belongs to the program's airworthiness authority. Section 508 accessibility applies to the analyst portal and belongs to the engineering lead. Foreign disclosure and export control govern every release through the partner API and belong to the program's foreign disclosure officer.

---

## 3. Architecture Overview

KESTREL is a hybrid ISR analytics platform inside one IL5 authorization boundary. The IL5 cloud is a hub and ten spokes organized by team. The platform team runs the shared pipeline and registry, the ML team trains and serves every model, and two mission teams, split by payload vendor, run the applications analysts and partners reach through the DMZ. Every spoke-to-spoke flow crosses the cloud hub's NGFW, which denies traffic between the two mission teams. It also denies dev/test to prod traffic, apart from F25's shared services in Platform Prod. The on-premises mission data center holds the authoritative data lake, the identity provider, the PKI and HSMs, and the security monitoring platform. Two dedicated circuits from different carriers join it to the cloud on diverse paths to different meet-me points. An alternate site in a parent organization facility holds a warm standby of identity and the PKI and copies of the backups, on its own circuit. All three circuits ride DISN through the Boundary Cloud Access Point. The UAS fleet flies the missions and runs detection models on board. Outside the boundary, an enterprise cross domain solution carries baselines to the IL6 enclave and released products back. The [system description](../01-system-description.md) holds the full diagram and data flows.

**Deployment footprint for this program:**

- [x] Cloud
- [x] On-Premises
- [x] Hybrid
- [x] Cyber-Physical System (OT/ICS)
- [ ] Air-Gapped/Isolated

**Affected Components footprint for this program.** Most checked values come from the component tables in the system description. Values marked † come from its prose, such as its data flows or its users section.

- [x] **Compute**
    - [x] Virtual Machine/Server
    - [x] Container
    - [x] Container Orchestration Control Plane
    - [x] Serverless/Platform Service
    - [x] Cryptographic Hardware/HSM
    - [x] Cloud Account/Subscription/Tenant Boundary †
- [x] **Storage/Database**
    - [x] Database Service
    - [x] Object/File Storage
    - [x] Artifact/Model Registry
    - [x] Removable Media
    - [x] Message Queue/Event Stream
    - [ ] Cache
    - [ ] Search Index
    - [x] Analytics/Warehouse Service
    - [x] Vector Store/Embedding Index
    - [x] Security Information and Event Management (SIEM) Platform
    - [x] Secrets Vault
    - [x] Backup/Archive Repository
- [x] **Network Infrastructure**
    - [x] Routing/Switching Fabric
    - [x] Wireless/RF Infrastructure
    - [x] Segmentation Policy
    - [x] Network Firewall
    - [x] Load Balancer/Reverse Proxy/API Gateway
    - [x] Web Application Firewall
    - [x] DDoS Protection
    - [x] Intrusion Detection/Prevention System (IDPS)
    - [x] Service-Native/Resource-Level Firewall
    - [x] DNS Infrastructure
    - [x] Remote Access/VPN Gateway
    - [x] Network Access Control (NAC)
    - [x] Private Connectivity/Dedicated Circuit
    - [x] Managed Service Network Integration ‡
    - [x] Cross-Domain/Boundary Transfer
    - [x] Industrial Protocol Filtering (OT DPI)
    - [x] OT/ICS Zone-Conduit Segmentation (IEC 62443)
    - [x] OT/ICS Passive Network Monitoring
    - [x] Network Telemetry/Monitoring Platform
- [x] **Identity Platform**
    - [x] Directory/Platform Core Infrastructure
    - [x] Identity Lifecycle and Governance †
    - [x] Human Authentication
    - [x] Cloud Workload/Native Platform Identity †
    - [x] Application and Service Account Identity †
    - [x] AI Agent Identity
    - [x] OT/Legacy Device Identity
    - [x] Privileged Access Management
    - [x] PKI/Certificate Authority
    - [x] External/Federated Trust †
- [x] **Device/Workstation**
    - [x] Managed Device (Laptop/Desktop)
    - [ ] Mobile Device
    - [x] Virtual Desktop Infrastructure (VDI)
    - [x] Privileged Access Workstation (PAW)
- [x] **Application/API**
    - [x] First-Party/Custom Application Code
    - [x] Third-Party Dependency (Embedded Library/Package)
    - [x] Self-Hosted Third-Party Application (COTS)
    - [x] API/Interface Contract
    - [x] Client-Side/Browser-Executed Code
    - [x] Third-Party Runtime Service Dependency ‡
    - [x] Infrastructure-as-Code (IaC)
    - [x] CI/CD Pipeline
- [x] **AI/ML System**
    - [x] Third-Party API Model
    - [x] Self-Hosted Model
    - [x] Base/Pretrained Model †
    - [x] Fine-Tuned Model
    - [x] Foundation Model
    - [x] Embedding Model
    - [x] Retrieval-Augmented Generation (RAG)
    - [x] AI Agent
    - [x] Prompt/Instruction Layer
    - [x] AI Interface/Inference Endpoint
- [x] **OT/ICS Device**
    - [x] Industrial Controller/SCADA
    - [x] Legacy IT (Unpatchable, Non-Industrial)
    - [x] Edge/Embedded AI Device

**POMAV summary:**

| Element | Role in this program |
|---|---|
| **Protect** (Zero Trust Protections) | All six focus areas are in scope. Identity and Device and Infrastructure carry the key material and OT device work behind the High ratings. Application and Artificial Intelligence carry the two release paths, continuous to IL5 production and periodic to the aircraft and the IL6 enclave. |
| **Operate** (Defensive Cyber Operations) | Detection, Response, and Recovery are all in scope. The CSSP monitors around the clock from outside and contains incidents that cannot wait through pre-approved playbooks, while the performer's Security Team tunes detection for KESTREL's OT and AI systems and carries out hands-on response. Recovery must restore an airborne fleet's command path as well as the data lake. |
| **Manage** (Mission Assurance Management) | Governance, Risk, and Compliance are all in scope for one authorization package under one AO, with continuous monitoring across cloud, on-premises, hybrid, and OT environments. |
| **Automate** (cross-cutting) | Automation concentrates in the build and certification pipeline and the model lifecycle, where Application and Artificial Intelligence carry most of the Automate activities. Section 8 gives the counts. |
| **Visualize** (cross-cutting) | Posture views roll up to the security monitoring platform and the program's posture reporting to the AO. Section 8 gives the counts. |

---

## 4. How to Read Section 5

Each focus area file follows the SABER template's outcome block. Every in-scope outcome carries six fields, and every activity beneath it carries its description and the SABER's seven activity fields.

- **Carried from the SABER 2.0 unchanged:** NIST Control Mapping, Security Impact, and every activity field. Deployment Type and Affected Components are carried as well, but narrowed to the values KESTREL actually fields.
- **Written for KESTREL:** Design Intent and External Dependencies. Design Intent says what the outcome requires in KESTREL's terms. It overrides an activity's carried description where the two differ, such as an activity that applies to only part of KESTREL's footprint.
- **Scoped out:** an outcome is dropped when none of its deployment types or affected components are in KESTREL's footprint, or when tailoring removes it. Each focus area file ends with its dropped outcomes and the reason for each.

---

## 5. Pillar, Focus Area, and Capability Design

| Pillar | Focus Area | Outcomes In / Out | Activities | Status |
|---|---|---|---|---|
| Protect | [ID: Identity](02-identity.md) | 32 / 0 | 142 | Written |
| Protect | [DI: Device and Infrastructure](03-device-and-infrastructure.md) | 29 / 0 | 117 | Written |
| Protect | [NE: Network and Environment](04-network-and-environment.md) | 28 / 2 | 125 | Written |
| Protect | [AP: Application](05-application.md) | 55 / 0 | 154 | Written |
| Protect | [AI: Artificial Intelligence](06-artificial-intelligence.md) | 81 / 1 | 191 | Written |
| Protect | [DA: Data](07-data.md) | 27 / 0 | 84 | Written |
| Operate | [DE: Detection](08-detection.md) | 20 / 1 | 99 | Written |
| Operate | [RS: Response](09-response.md) | 20 / 0 | 62 | Written |
| Operate | [RC: Recovery](10-recovery.md) | 17 / 0 | 44 | Written |
| Manage | [GV: Governance](11-governance.md) | 34 / 0 | 126 | Written |
| Manage | [RK: Risk](12-risk.md) | 14 / 0 | 45 | Written |
| Manage | [CO: Compliance](13-compliance.md) | 10 / 0 | 35 | Written |

Three outcomes drop out across the whole framework by decision rather than footprint. Unidirectional Gateways (`NE-2.9`) drops because the ground segment conduit carries traffic both ways, so a firewalled conduit with protocol inspection protects it instead. User Activity Monitoring (`DE-1.9`) drops because KESTREL has no classified endpoints, so CNSSD 504 does not apply. Native Email Messaging Service (`NE-3.6`) drops because KESTREL runs no email service and the AO approved removing SI-8.

Eleven activities inside in-scope outcomes do not apply. Derived/Mobile Credentials (`ID-2.1.3`) has nothing to issue, since KESTREL has no mobile devices. National Security Systems PKI Hardware Token Management (`ID-2.2.5`) covers NSS PKI tokens for SECRET and higher networks. KESTREL is an unclassified national security system whose users authenticate with DoD PKI CACs, so the tokens belong to the IL6 enclave. Wireless Network Authentication (WPA2/3-Enterprise) (`NE-1.8.2`) has nothing to authenticate, since KESTREL has no wireless LAN. Service Public Access Allow-List Configuration (`NE-2.3.3`) has no public service to restrict. On-Premises Reverse-Proxy WAF Deployment (`NE-2.6.5`) is not needed, since nothing on premises faces users. Manual Cross-Domain Media Transfer (`NE-2.10.7`) is prohibited outright. Dataset De-Identification and Disclosure Review's re-identification testing (`DA-1.7.2`) waits for a first dataset release, since KESTREL releases none. Media Downgrading Procedures (`DA-1.8.4`) has nothing to downgrade, since KESTREL holds no classified data. Pre-Connection Portable Storage Sanitization (`DA-1.8.5`) has nothing to sanitize, since portable storage never connects to the system, and wiping the intake media would destroy what it carries. High-Risk Travel Device Configuration (`DI-4.1.6`) has nothing to configure, since KESTREL's workstations never travel. NSA-Approved Cryptography for Classified Data (`DA-3.1.4`) sits on the IL6 side, since KESTREL protects no classified information. The Security Implementation Plan marks all eleven as not applicable.

One activity runs under a CCSD exception. Emergency Account Authentication Protections (`ID-4.6.2`) uses console-only passwords for the directory and ground segment break-glass accounts under CCSD tailoring action 6, proposed in version 1.1. For those accounts, the SABER mapping's note that emergency accounts reuse the standard authentication policy does not hold.

---

## 6. External System and Service Dependencies

This table rolls up the External Dependencies field from every focus area.

| Dependency | Depended On By (Outcome ID(s)) | Nature of Dependency | Owning Party |
|---|---|---|---|
| DoD PKI | ID-1.1, ID-1.2, ID-2.1, ID-2.2, DA-3.7, GV-5.6, GV-5.12 | Proofing through CAC issuance, user certificates, and revocation status | DoD PKI |
| Contractor CAC sponsorship and DMDC | ID-1.1, ID-2.2 | Sponsorship, issuance, and revocation of performer CACs | Program office and DMDC |
| External Certificate Authorities and partner PKIs | ID-1.2, ID-2.1, ID-2.2, ID-3.4, DA-3.7, GV-5.6 | Partner certificates and assertions, and their revocation status | Each issuing authority, under the partner memoranda of agreement |
| IL5 cloud provider | ID-1.3, ID-2.3, ID-2.5, ID-2.6, ID-3.1, DI-1.1, DI-2.4, DI-3.1, DI-3.2, DI-3.4, DI-4.4, DI-4.6, DI-4.8, NE-1.2, NE-2.1 to NE-2.6, NE-3.4, AP-2.9, AI-1.3, AI-1.5, AI-8.3, AI-8.8, AI-8.9, AI-9.8, AI-9.9, DA-1.4, DA-1.8, DA-2.4, DA-2.5, DA-3.3, DA-3.5, DA-3.11, DA-3.12, DE-1.1, DE-2.1, DE-3.1, DE-3.4, RS-1.1, RS-1.4, RS-3.5, RC-1.2, RC-2.3, RC-3.3, RC-3.4, GV-3.3, GV-4.6, GV-5.12 | Native workload identity, resource inventory and configuration state, physical hosts and network devices, platform patching, private endpoints and the circuit's cloud side, firewall, WAF, and DNS services, the hosted foundation models with their content filters, the HSM-backed key management service, native detection, response actions, and control-plane logging, its security team's contact path, time service, native backup, and a second IL5 region for recovery, inherited under the provisional authorization | Cloud provider |
| Boundary Cloud Access Point | ID-2.5, NE-2.5, NE-2.13, GV-5.12 | The only inbound path, its network-origin signal, and upstream filtering and flood absorption | DoD |
| DISA network services | NE-1.6, NE-2.1, NE-2.13, NE-3.3, RC-3.4 | DISN carriage of the circuits through the access point's meet-me points, each operating site's backhaul, and the DoD parent DNS zone | DISA |
| DISA's eMASS | RK-1.3, RK-1.4, RK-1.5, RK-1.6, RK-1.7, RK-1.8 | The authorization system of record holding the POA&M, the assessment plan, and the reports | DISA |
| Enterprise cross domain service provider | NE-2.10, GV-5.6, GV-5.12 | The cross domain solution, its product selection, and its accreditation | Cross domain service provider, under the interconnection agreement |
| IL6 enclave owner | NE-2.10, AI-2.2, AI-7.4, AI-9.8, RS-3.5, GV-5.6 | Release review for every high-to-low product, and joint handling of any spill traced to one | IL6 enclave program |
| DISA PPSM program | NE-2.12 | The PPSM registry and Category Assurance List | DISA |
| Penetration testing provider | NE-1.5, NE-2.7, AP-3.5, AI-5.7, AI-6.3, DE-1.2, CO-2.3 | Independent tests of the whole system, its external paths, and its segmentation, and an AI red team for new use cases and foundation model changes, as a check on the design | Provider, under each engagement's rules of engagement |
| Cyber defense service provider | ID-4.2, DI-4.8, DI-5.4, DI-5.5, NE-2.7, NE-3.1, NE-3.2, NE-3.5, NE-3.7, AI-9.4, DA-1.4, DE-1.1, DE-1.2, DE-1.3, DE-1.4, DE-1.5, DE-1.7, DE-3.1, DE-3.2, RS-1.2, RS-1.3, RS-1.5, RS-1.6, RS-1.7, RS-3.1, RS-3.2, RS-4.1, GV-5.6, GV-5.12, RK-2.1, RK-2.2, RK-2.3 | Analysts in the CSSP host pool with read access and pre-approved containment playbooks, forwarded telemetry, IAVM relay, threat intelligence, signatures, external exposure reports, purple team participation, its own retained copy of security telemetry, round-the-clock triage, directives, and reporting to the DoD reporting chain | CSSP, under its service agreement |
| Performer laptops and device management | ID-2.5, ID-4.2, DI-4.1, NE-2.7, AP-2.1, AP-2.4, AI-3.1, AI-3.4, DE-1.8, RS-1.6, GV-2.3, GV-3.2, GV-5.6 | CMMC Level 2 laptops as the origin for developer and Tier 1 sessions, and each laptop's compliance signal | The performer, under the interconnection agreement |
| Parent organization's managed devices | ID-2.5, NE-2.7, DI-4.1 | Program office staff's devices and their compliance signal, under the interconnection agreement | Parent organization |
| Parent organization's and performer's personnel systems | ID-1.8 | Departure signals that trigger deprovisioning | Parent organization and performer |
| PSO's physical access control systems | ID-1.10, DE-1.8 | Badge events at the data center and each operating site | PSO |
| PSO's insider threat program | DE-1.6, RS-3.5 | Receives insider threat referrals and spill reports, and owns every case | PSO |
| Parent organization's alternate site | ID-1.10, DI-2.4, RC-2.3, RC-3.3, RC-3.4, GV-5.12 | Space, power, and physical security for KESTREL's equipment at the site, escorted maintenance, priority access in an emergency, and badge events from the facility's access control system | Parent organization |
| Circuit carriers | NE-2.1, RC-3.4 | Three dedicated circuits, two for the data center from different carriers on diverse paths and one for the alternate site, carried over DISN inside KESTREL's own encrypted tunnels, with priority restoration | Carriers, under contract |
| DNS threat feed provider | NE-3.5, GV-5.6 | Malicious-domain feeds pulled by zone transfer, with no query data sent back | Feed vendor, under contract |
| Paging service | RS-1.5, GV-5.6 | Out-of-band pages to on-call staff over F29 | Provider, under contract |
| Exposure and leak monitoring service | NE-3.7, DE-1.8 | Outside-in discovery of public names, services, and leaked code | Provider, under contract |
| Microsoft 365 DoD tenant | ID-1.4, ID-1.6, DI-5.1, DI-5.2, DI-5.3, DI-5.4, DI-5.5, NE-2.4, AP-2.9, DA-1.6, DE-1.1, DE-2.5, GV-5.12 | Endpoint and identity threat protection, and rights protection for reports released to partners, authorized at IL5 | Microsoft |
| Parent organization's enterprise services | GV-1.1, GV-2.3 | Enterprise security policy KESTREL's policy sits beneath, and phishing exercises on its email systems | Parent organization |
| Parent organization's internal review office | CO-3.1 | Independent audits of whether KESTREL's plans are carried out | Parent organization |
| DoW CIO, DoD, and NIST AI guidance | GV-1.6, GV-4.5 | The zero trust reference architecture and target, and the AI frameworks and directives KESTREL maps to | DoW CIO, DoD, and NIST |
| Security Control Assessor | RK-1.5, RK-1.6, RK-1.7, CO-2.2, CO-2.3 | Independent assessment, and the Security Assessment Plan, SAR, and RAR | SCA, for the AO |
| DoD intelligence producers and DC3's DIB Cybersecurity program | RK-2.1, RK-2.2, RK-2.3 | Threat intelligence, and indicator sharing on the performer's side | DoD and DC3 |
| Requirement issuers and DISA's STIG and SCAP content | CO-1.1, CO-1.2, DI-3.1 | The statutes, regulations, and issuances binding KESTREL, and the baselines its scans evaluate against | DoD, OMB, and DISA |
| External auditors and inspectors | CO-3.2 | Audits and inspections by inspectors general, GAO, cyber readiness inspectors, DCMA, and DIBCAC | Each auditing body |
| DoD component privacy office | CO-4.1, CO-4.2, RS-1.6 | Oversight of the privacy program and approval of each privacy impact assessment | DoD component |
| DoD authoritative time service | DE-3.4 | Reference the data center's time servers check against | DoD |
| Airworthiness and systems-safety authority | AI-1.8 | Safety-impact determinations for onboard models and the mission-planning agent | The program's airworthiness authority |
| Aircraft, ground station, payload, and launch equipment vendors | ID-3.7, ID-4.7, DI-2.4, DI-3.4, DI-3.5, DI-4.8, DI-4.9, NE-2.7, NE-2.8, NE-2.11, NE-3.9, AP-2.6, AP-2.12, AI-8.12, DA-1.2, DA-3.1, DA-3.2, DA-3.4, RC-1.4, GV-3.1, GV-3.3, GV-3.4 | Devices that accept program-issued identities, support under agreement, hardening guidance, firmware and patch validation, datalink crypto modules, documented command sets, the payload vendors' certified conversion software, SBOMs for every delivery, the aircraft's onboard trusted execution environment, the datalink crypto modules and their post-quantum roadmap, and the data rights terms the vendor attributes encode | Each vendor |
| Public package indexes and image sources | AP-2.7, AP-2.14, AI-4.6 | Third-party packages and the upstream images the hardened bases derive from, reached only through the package mirror | Each index's maintainers |
| COTS software suppliers | AP-2.6, AP-2.12, GV-3.1 | Scanned deliveries and SBOMs under their contracts | Suppliers, under contract |
| Data center hardware and HSM vendors | GV-3.1, GV-3.3, GV-3.4 | Servers, firewalls, workstations, and HSMs bought through authorized resellers, with tamper-evident delivery | Vendors and resellers, under contract |
| Pretrained model and foundation model publishers | AI-1.3, AI-1.5, AI-4.7, AI-8.3, GV-3.3, GV-4.6 | Pretrained checkpoints with their signatures or digests, and the foundation model versions the cloud provider serves | Each publisher |
| Partner nations | ID-1.2, DA-1.6, RS-1.6, GV-5.6 | Honoring rights protection on released report documents, and receiving notice when their data is affected | Each partner nation, under its memorandum of agreement |
| DoD Vulnerability Disclosure Program | AP-5.10, DA-1.7 | Researcher reports against KESTREL's internet-reachable endpoints | DoD Cyber Crime Center |

---

## 7. Control Mapping Coverage Summary

The coverage table is generated from every in-scope outcome's NIST Control Mapping and lives in [control-coverage.md](control-coverage.md). It covers all twelve focus areas already, since the mappings are carried from the SABER. KESTREL's in-scope outcomes claim 547 controls and enhancements.

---

## 8. Cross-Cutting Discipline Rollup (Automate / Visualize)

| Focus Area | Automate Activities | Visualize Activities |
|---|---|---|
| ID: Identity | 32 | 1 |
| DI: Device and Infrastructure | 30 | 4 |
| NE: Network and Environment | 32 | 1 |
| AP: Application | 83 | 6 |
| AI: Artificial Intelligence | 98 | 2 |
| DA: Data | 24 | 2 |
| DE: Detection | 15 | 4 |
| RS: Response | 11 | 1 |
| RC: Recovery | 3 | 1 |
| GV: Governance | 5 | 1 |
| RK: Risk | 3 | 1 |
| CO: Compliance | 4 | 1 |
| **Total** | **340** | **25** |

**Automate:** automation concentrates where KESTREL releases things, namely the build pipeline, Certification to Field, and the model lifecycle. These are the gates every release to production, the aircraft, and the IL6 enclave must pass.

**Visualize:** posture views roll up through the security monitoring platform and the posture reporting to the AO, with OT and AI posture shown alongside the IT estate rather than in separate tools.

---

## 9. Gap Register

| Control ID | Gap Description | Resolution | Status |
|---|---|---|---|
| PE family | Only PE-2 and PE-3 are claimed, both partially, by physical and logical access correlation (`ID-1.10`). | Addressed outside the SABER's scope. The PSO owns physical security, the IL5 cloud segments inherit it from the cloud provider, and the alternate site inherits it from the parent organization's facility. | Closed |
| PS family | Only PS-7 is claimed, partially, by vendor support access (`ID-4.7`). | Addressed outside the SABER's scope. The PSO owns personnel security. | Closed |
| AC-19, AC-19(5) | Device Compliance (`DI-4.1`) is their only owner, and KESTREL has no mobile devices. | Not applicable. The SCTM records no mobile device in the boundary. | Closed |
| PT-6 | The Privacy Overlay's system of records control has no owner. | Inherited from the component's DoD-wide SORN, as the SCTM records. | Closed |
| PM-20, PM-21, PM-26, PM-27 | Department-level privacy controls declined at `CO-4.1`. | Inherited from the DoD component privacy office. | Closed |
| SA-3(2), SI-7(17), SA-11(9) | Slices the SABER records as gaps: ML evaluation environments, browser-executed code integrity, and IAST for unsupported runtimes. | Held by `AI-7.3`, content security policy under `AP-2.9`, and DAST under `AP-3.2`. Recorded as SABER feedback. | Open |
| Narrow sole owners | CM-6(2) and SA-5 rest only on narrow outcomes. MP-8 and SI-19(3) are outside the selection. | The SCTM flags each so it is not read as system-wide. SC-4 is Hybrid, with Azure Government's dedicated hosts as the provider portion. | Open |
| AC-18(5) | No outcome held antenna and transmission power limits, and the datalinks are wireless. | Claimed in SABER v2.0 by Wireless Network Access Control (`NE-1.8`). Fleet Operations confirms the manufacturer's datalink power and antenna settings and records them in the CMP. | Closed |
| AC-18(4), MP-6(3), PT-7(1), PT-8 | Selected controls that do not apply. | Not applicable. KESTREL has no wireless LAN users can configure, connects no portable storage, collects no Social Security numbers, and runs no computer matching program. | Closed |
| AC-2(11), AC-3, AC-4(4), AU-6(5), AU-6(6), CA-3(6), CP-10(2), IR-2(1), IR-2(2), IR-8(1), SA-4(1), SA-4(2), SA-4(5), SA-9(2), SI-4(10), SI-4(20), SI-6, SI-7(2), SI-7(5) | Gaps the SCTM found where an outcome already did the work. | Claimed in SABER v2.0, so Section 7 now lists them under the outcomes that hold them. | Closed |
| AC-3(14), AU-3(1), AU-3(3), AU-5(2), CM-3(6), MA-2(2), MA-4(3), MA-5(1), PL-9, PT-5, PT-5(2), PT-7, PT-7(2), SA-8(33), SA-16, SA-21, SC-7(24), SI-5(1), SI-18, SI-18(4), SR-9(1) | Controls the SCTM found met but unclaimed. | Claimed in SABER v2.0 under the outcomes that do the work, so Section 7 lists them. SA-16 and SA-21 are added to the SCRM plan's Tier 1 clause set. | Closed |
| AC-18(1), CM-6(2), SA-5 | The SCTM holds each at an outcome the SABER does not claim it under, and said the next SADD revision would take the claim. | Still held, after review at version 1.1. SABER 2.0 claims AC-18(1) at Wireless Network Access Control (`NE-1.8`), which does not apply since KESTREL has no wireless LAN, so TT&C link security (`NE-2.8`) stays its holder. It claims SA-5 in part at Supply Chain Risk Management (`GV-3.2`) for supplier documentation, while the administrator and user documentation stays with the CMP's configuration item class (`DI-6.1`). CM-6(2) is unchanged. Each is recorded as SABER feedback. | Open |
| AC-18(4) | SABER 2.0 claims it at Wireless Network Access Control (`NE-1.8`). | Still not applicable, as the row above records, since KESTREL has no wireless LAN users can configure. | Closed |
| Full selection check | This register was checked only against the claims in Section 7 until the SCTM existed. | The SCTM checked every control in the selection, using NIST's High and privacy baselines as a stand-in for the CNSSI 1253 columns. Its gaps are recorded above. | Closed |

SI-8 is not a gap. The AO removed it in CCSD tailoring action 1, and its one owning outcome dropped out with it.

---

## 10. Approval and Periodic Review

**Approved By:** The KESTREL AO approved version 1.0 on 2027-10-16 as KESTREL's design basis, after approving CCSD version 1.1 the same day. The ISSM and the chief engineer reviewed it first. Version 1.1, which takes up SABER 2.0, was submitted to the AO on 2030-08-31 after the same review. Version 1.0 stays the design basis until the AO approves it.

**Next Review:** 2030-10-14. The first annual review was held on 2028-10-16, a year after approval, and the second on 2029-10-14 (GV-5.1.3).

**Review Cadence:** Annually, and whenever a revision trigger below occurs.

**Revision Triggers:** a CCSD revision that changes the approved control set, an overlay applied or removed, a categorization change, or the fielded architecture diverging from what this document describes. Fielding the replacement payload processing workstation is a known trigger, since it closes CCSD tailoring action 3.
