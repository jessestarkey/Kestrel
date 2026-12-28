> **Notional system.** KESTREL is fictional. This page stands in for the signed policy in KESTREL's self-hosted Confluence. Its statements, dates, and signature are invented to show a completed system security policy.

# KESTREL System Security Policy

This policy is the top tier of KESTREL's security documentation. It states what KESTREL requires, and the standards and procedures beneath it state the values and the steps. It sits beneath DoD issuances and the parent organization's enterprise cybersecurity policy, notional, and nothing in it relaxes either.

**NIST Control Mapping:** PM-1 (partial), and the policy half of AC-1, AT-1, AU-1, CA-1, CM-1, CP-1, IA-1, IR-1, MA-1, MP-1, PL-1, RA-1, SA-1, SC-1, SI-1, and SR-1, held through GV-1.1.

*Traces to GV-1.1.1, GV-1.1.2, and GV-1.1.3.*

| Field | Value |
|---|---|
| Version | 1.0.3, signed 2030-06-23 |
| Issued | 2028-05-12 |
| Signed by | Program manager, Dana Whitfield |
| Sits beneath | The parent organization's enterprise cybersecurity policy, notional, and DoD issuances |
| Review | Each year, and on a boundary change, a re-categorization, the AO's retailoring of the control set, a serious incident, an assessment finding against the policy, or a significant change |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 1.0 | 2028-05-12 | Program manager | First issue, signed by the program manager |
| 1.0.1 | 2029-05-08 | ISSM | The first annual review, with no change needed. Row added on 2030-06-11 under CCB-2027-204 |
| 1.0.2 | 2030-05-06 | ISSM | The second annual review, with no change needed. Row added on 2030-06-11 under CCB-2027-204 |
| 1.0.3 | 2030-06-23 | ISSM, with the PMO ISSE | Added the two review triggers the charter already applies, an assessment finding against the policy and a significant change, answering IA-2030-01-05. Signed by the program manager |

**How it is kept.** This page is generated from [`framework.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/framework.yaml). A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/check.py) in the Validate infrastructure workflow traces every statement to the policy and procedures row for its family in the [SCTM](https://github.com/jessestarkey/Kestrel/blob/main/docs/05-sctm/index.md). It fails when a family in the SCTM has no statement, or when the SCTM and this policy name different documents for a family. A retailoring of the control set therefore shows which statements must change.

---

## 1. Tiers

KESTREL's documents sit in three tiers. Each document cites the tier directly above it by name and version.

| Tier | What it is | Approved by | Cites |
|---|---|---|---|
| Policy | A statement of what KESTREL requires and who is accountable for it, with no values or steps | The program manager | The parent organization's enterprise policy and DoD issuances |
| Standard | A governing plan or charter that sets assessable mandatory values, such as cadences, thresholds, and approved configurations | The Configuration Control Board, or the AO where the AO reserves approval | The KESTREL System Security Policy |
| Procedure | A runbook or work instruction that states the steps to meet a standard | The ISSM | The standard it carries out |

A standard states an assessable mandatory value, while a procedure states steps. A policy a machine can enforce is also written as code, and the code cites the document it enforces.

---

## 2. Scope and Applicability

This policy binds every location and every population below. A standard or procedure may narrow its scope but never widen it.

| Location | What it covers |
|---|---|
| il5-cloud | The IL5 cloud's hub, ten spokes, and recovery network |
| data-center | The mission data center |
| alternate-site | The alternate site, in a parent organization facility |
| it-ot-dmz | The IT/OT DMZ between the data center and the ground segment |
| ground-segment | The ground segment control-system enclave, namely the ground control stations, launch and recovery equipment, and ground segment network |
| fleet | The UAS fleet, including aircraft operating disconnected in flight |
| performer-laptops | The performer laptops that hold source code and reach the VDI |

| Population | Who it covers |
|---|---|
| government | Government staff with a KESTREL account |
| performer | Performer and subcontractor staff |
| partner | Partner nation users |
| vendor | Vendor support staff |
| cssp | CSSP analysts |

**Control-system enclave.** The `ground-segment` location is the control-system enclave, and this policy binds it by name.

**Air-gapped enclave.** KESTREL has no air-gapped enclave. Aircraft that operate disconnected in flight are bound as part of the fleet.

**Outside this policy.**

- The IL6 enclave, a separate system beyond flows F12 and F13, under its own authorization
- Parent organization facilities and personnel security, held by the PSO under the enterprise policy

---

## 3. Policy Statements

Each statement covers one control family. The documents named beside it hold the procedures that carry it out.

| Family | Statement | Procedures |
|---|---|---|
| AC: Access control | Access to KESTREL is granted by role, for the least privilege the role needs, to identities that are proofed, sponsored, and reviewed on a fixed cadence. | [Account Management Plan (AMP)](Account-Management-Plan) |
| AT: Awareness and training | Every user is trained before receiving access and each year after, and every person in a security role completes the training that role requires. | [Security Awareness and Training Procedures](Security-Awareness-and-Training-Procedures) |
| AU: Audit and accountability | KESTREL records security-relevant events from every component, protects the records from change, and keeps them for the periods the standards set. | [Audit and Accountability Procedures, CMP Section 15](Configuration-Management-Plan) |
| CA: Assessment, authorization, and monitoring | KESTREL's controls are assessed before authorization and monitored continuously after it, on the cadence the AO approves. | [Continuous Monitoring Plan (ConMon)](Continuous-Monitoring-Plan) |
| CM: Configuration management | Every component is built from an approved baseline and changed only through controlled change, with security impact weighed before approval. | [Configuration Management Plan (CMP)](Configuration-Management-Plan) |
| CP: Contingency planning | KESTREL plans, tests, and keeps the means to restore its mission functions within the recovery objectives the business impact analysis sets. | [Contingency Plan (CP)](Contingency-Plan) |
| IA: Identification and authentication | Every person, device, and workload is uniquely identified and authenticated, with phishing-resistant authentication for people. | [Account Management Plan (AMP)](Account-Management-Plan) |
| IR: Incident response | KESTREL detects, reports, contains, and recovers from incidents, and reports them to the AO and the CSSP within the times the standards set. | [Incident Response Plan (IRP)](Incident-Response-Plan) |
| MA: Maintenance | Maintenance is scheduled, approved, recorded, and performed only by authorized staff with approved tools. | [Configuration Management Plan (CMP)](Configuration-Management-Plan) |
| MP: Media protection | Media holding KESTREL information is marked, protected, transported, and sanitized according to the information it holds. | [Media Protection Procedures](Media-Protection-Procedures) |
| PE: Physical and environmental protection | Held outside KESTREL. | The parent organization's enterprise policy, through the PSO, and Azure Government for the cloud regions |
| PL: Planning | KESTREL's security is planned and documented in the SSP and the governing plans, and every user agrees to the rules of behavior before access. | [Governance Program Charter](Governance-Program-Charter) |
| PM: Program management | The program manager runs KESTREL's security program through the roles, boards, and plans the Governance Program Charter sets. | [Governance Program Charter](Governance-Program-Charter) |
| PS: Personnel security | Held outside KESTREL. | The parent organization's enterprise policy, through the PSO |
| PT: PII processing and transparency | Personal information is processed only for an authorized purpose, minimized, and handled under the Privacy Program Charter and Policy. | [Privacy Program Charter and Policy](Privacy-Program-Charter-and-Policy) |
| RA: Risk assessment | KESTREL assesses risk continuously, scans for vulnerabilities, and remediates them within the times the standards set. | [Risk Management Program Charter](Risk-Management-Program-Charter), [Vulnerability and Patch Management Plan (VPMP)](Vulnerability-and-Patch-Management-Plan) |
| SA: System and services acquisition | Every acquisition states its security requirements, and every contract carries the security clauses its supplier's risk requires. | [Supply Chain Risk Management Plan (SCRM)](Supply-Chain-Risk-Management-Plan) |
| SC: System and communications protection | KESTREL protects information in transit and at rest with approved cryptography, and separates its networks by trust zone with deny-by-default boundaries. | [Key Management Plan (KMP)](Key-Management-Plan), [Configuration Management Plan (CMP)](Configuration-Management-Plan) |
| SI: System and information integrity | KESTREL remediates flaws, protects against malicious code, and verifies the integrity of its software, firmware, and information. | [Vulnerability and Patch Management Plan (VPMP)](Vulnerability-and-Patch-Management-Plan) |
| SR: Supply chain risk management | KESTREL buys only from assessed suppliers and authorized sources, inspects what it receives, and manages supply chain risk across each component's life. | [Supply Chain Risk Management Plan (SCRM)](Supply-Chain-Risk-Management-Plan) |

---

## 4. Document Register

Every document in the framework, with its tier, owner, and scope.

| Document | Tier | Owner | Locations | Populations |
|---|---|---|---|---|
| [Governance Program Charter](Governance-Program-Charter) | Standard | PMO ISSE | All | All |
| [Account Management Plan (AMP)](Account-Management-Plan) | Standard | IT Operations | All | All |
| [Configuration Management Plan (CMP)](Configuration-Management-Plan) | Standard | Platform Team | All | Government staff with a KESTREL account, Performer and subcontractor staff, Vendor support staff |
| [Vulnerability and Patch Management Plan (VPMP)](Vulnerability-and-Patch-Management-Plan) | Standard | Security Team | All | Government staff with a KESTREL account, Performer and subcontractor staff, Vendor support staff, CSSP analysts |
| [Risk Management Program Charter](Risk-Management-Program-Charter) | Standard | ISSM | All | Government staff with a KESTREL account, Performer and subcontractor staff |
| [Application Security Plan (ASP)](Application-Security-Plan) | Standard | PMO ISSE | The IL5 cloud's hub, The mission data center, The IT/OT DMZ between the data center and the ground segment, The ground segment control-system enclave, The UAS fleet, The performer laptops that hold source code and reach the VDI | Government staff with a KESTREL account, Performer and subcontractor staff, Vendor support staff |
| [AI/ML Security Plan (AISP)](AI-ML-Security-Plan) | Standard | ML lead | The IL5 cloud's hub, The mission data center, The IT/OT DMZ between the data center and the ground segment, The UAS fleet, The performer laptops that hold source code and reach the VDI | Government staff with a KESTREL account, Performer and subcontractor staff, Vendor support staff |
| [Data Management Plan (DMP)](Data-Management-Plan) | Standard | Data Team | All | All |
| [Key Management Plan (KMP)](Key-Management-Plan) | Standard | Platform Team (Tier 0 administrators) | All | Government staff with a KESTREL account, Performer and subcontractor staff |
| [Incident Response Plan (IRP)](Incident-Response-Plan) | Standard | ISSM | All | All |
| [Contingency Plan (CP)](Contingency-Plan) | Standard | Platform Team | All | Government staff with a KESTREL account, Performer and subcontractor staff, CSSP analysts |
| [Supply Chain Risk Management Plan (SCRM)](Supply-Chain-Risk-Management-Plan) | Standard | Supply chain lead | All | Government staff with a KESTREL account, Performer and subcontractor staff, Vendor support staff |
| [Continuous Monitoring Plan (ConMon)](Continuous-Monitoring-Plan) | Standard | ISSM | All | Government staff with a KESTREL account, Performer and subcontractor staff, CSSP analysts |
| [Privacy Program Charter and Policy](Privacy-Program-Charter-and-Policy) | Standard | Privacy officer | All | All |
| [AI/ML Governance Charter, including the responsible AI policy](AI-ML-Governance-Charter) | Standard | Chief engineer | The IL5 cloud's hub, The mission data center, The IT/OT DMZ between the data center and the ground segment, The UAS fleet | Government staff with a KESTREL account, Performer and subcontractor staff, Vendor support staff |
| [Media Protection Procedures](Media-Protection-Procedures) | Standard | Fleet Operations and IT Operations | All | Government staff with a KESTREL account, Performer and subcontractor staff, Vendor support staff |
| [Security Awareness and Training Procedures](Security-Awareness-and-Training-Procedures) | Procedure | ISSM | All | All |
| [Audit and Accountability Procedures, CMP Section 15](Configuration-Management-Plan) | Procedure | Security Team | All | Government staff with a KESTREL account, Performer and subcontractor staff, CSSP analysts |
| [KESTREL Rules of Behavior](Rules-of-Behavior) | Standard | ISSM | All | All |

Each standard also lists the runbooks and procedures beneath it that carry their own page, with the owner, the approver, and the date the next review is due.

| Procedure | Under | Owner | Approver | Review due |
|---|---|---|---|---|
| [Break-Glass Account Retrieval](Break-Glass-Account-Retrieval) | [Account Management Plan (AMP)](Account-Management-Plan) | Platform Team (Tier 0 administrators) | The ISSM | 2031-06-26 |
| [Risk Acceptance Process](Risk-Acceptance-Process) | [Risk Management Program Charter](Risk-Management-Program-Charter) | PMO ISSE, with the ISSM | The Configuration Control Board | 2031-07-21 |
| [Risk Register procedure](Risk-Register) | [Risk Management Program Charter](Risk-Management-Program-Charter) | ISSM | The Configuration Control Board | 2031-07-21 |
| [POA&M procedure](Plan-of-Action-and-Milestones) | [Risk Management Program Charter](Risk-Management-Program-Charter) | ISSM | The Configuration Control Board | 2031-05-12 |
| [HSM Security World Ceremony](HSM-Security-World-Ceremony) | [Key Management Plan (KMP)](Key-Management-Plan) | Platform Team (Tier 0 administrators) | The ISSM | 2031-06-26 |
| [Key Escrow and Recovery](Key-Escrow-and-Recovery) | [Key Management Plan (KMP)](Key-Management-Plan) | Platform Team (Tier 0 administrators) | The Configuration Control Board | 2031-07-22 |
| [Certificate Revocation](Certificate-Revocation) | [Key Management Plan (KMP)](Key-Management-Plan) | Platform Team (Tier 0 administrators) | The Configuration Control Board, with the KMP | 2031-07-22 |
| [Ongoing Authorization](Ongoing-Authorization) | [Continuous Monitoring Plan (ConMon)](Continuous-Monitoring-Plan) | ISSM | The ISSM, as agreed with the AO | 2031-07-23 |
| [Compliance Program Plan](Compliance-Program-Plan) | [Continuous Monitoring Plan (ConMon)](Continuous-Monitoring-Plan) | PMO ISSE, with the ISSM | Each section's own authority | 2031-07-24 |

---

## Approval

Signed by Program manager, Dana Whitfield, 2028-05-12. Version 1.0.3 signed 2030-06-23.

**Circulated To:** the steering committee, the Configuration Control Board, every document owner, and every team lead.
