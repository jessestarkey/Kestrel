> **Notional system.** KESTREL is fictional. This page stands in for a governing plan in KESTREL's self-hosted Confluence. Its names, tiers, and decisions are invented to show a completed Supply Chain Risk Management Plan.

# KESTREL Supply Chain Risk Management Plan (SCRM)

This plan sets who KESTREL buys from, what it requires of them, and how it checks what arrives. It is written for the contracting, procurement, and receiving staff outside the security organization, as much as for the security team. It is a standard beneath the [KESTREL System Security Policy](System-Security-Policy) 1.0, and carries out its acquisition and supply chain statements. It also carries out the design decisions in the [Governance](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/11-governance.md) section of the SADD. The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/11-governance.md) is the record of each product selection, and its contracting table lists every contract this plan governs.

**NIST Control Mapping:** PM-30 (partial), SR-1 (partial), SR-2 (full), and SR-2(1) (full), held through GV-3.5.

> **Phasing.** This plan is approved in Phase 2, and from its approval it replaces the supply chain lead's interim procedure that Phase 1's questionnaires, clause library, trusted sourcing, and inspection at receipt ran on. The supply chain assessment and the dependency map start in Phase 2. Fleet inspection and rescans start in Phase 3, when the fleet arrives.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| SCRM Version | 1.3.1 |
| Date | 2030-06-11 |
| Prepared By | Supply chain lead, with the SCRM team |
| Reviewed By | ISSM and PMO ISSE |
| Approved By | Configuration Control Board, chaired by the chief engineer |
| Source SADD Version | 0.9 |
| Source SIP Version | 0.7 |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-26 | Supply chain lead | Initial draft for Configuration Control Board review |
| 0.2 | 2026-11-26 | Supply chain lead | Added developer training and personnel screening clauses to the Tier 1 set |
| 0.3 | 2027-11-03 | Supply chain lead, with the PMO ISSE | Added the post-quantum readiness questions to Section 3, under NSA advisory PP-26-4956 |
| 0.4 | 2028-01-02 | Supply chain lead, with the PMO ISSE | Placed every contracted supplier in a tier, added carried encrypted traffic to Tier 2, and pointed Section 2 and the appendix to the Supplier Register |
| 0.5 | 2028-06-03 | Supply chain lead, with the PMO ISSE | Cited the system security policy, and rewrote Section 3 around the clause library, the CMMC rule, flow-down, compliance monitoring, and CUI. Rewrote Section 5 around authorized channels, provenance evidence, and inspection at receipt |
| 1.0 | 2028-10-18 | Supply chain lead, with the PMO ISSE | Added the supply chain risk strategy as Section 7, marking and storage, and the periodic review, and approved by the board |
| 1.1 | 2028-11-24 | Supply chain lead, with the PMO ISSE | Added vendor SBOM intake to Section 3 |
| 1.2 | 2028-12-31 | Supply chain lead, with the PMO ISSE | Added the yearly supply chain risk assessment, the dependency map, and finding treatment to Sections 4 to 6 |
| 1.3 | 2029-10-16 | Supply chain lead, with the PMO ISSE | First annual review. Section 3 sends an SBOM finding still open at its due date to the steering committee, and Section 4 counts ownership as answered only in writing. Approved by the board |
| 1.3.1 | 2030-06-11 | Supply chain lead, with the PMO ISSE | Correction under CCB-2027-204. The board decided version 1.3 on 2029-10-16, and CCB-2027-195 recorded that decision after the fact on 2029-12-31 |

---

## Purpose and Scope

This SCRM plan covers every supplier of hardware, software, or services to KESTREL. That includes open-source components, which have no supplier to contract with. It does not cover the technical checks on what is delivered, such as SBOMs, build provenance, and signing. Those belong to the Application Security Plan (ASP) and the AI/ML Security Plan (AISP). DoD and provider services, such as the IL5 cloud provider and the CSSP, are relied on through their authorizations under Inherited Control Validation (`GV-5.12`). This plan covers only what their contracts add.

---

## 1. SCRM Team and Roles

*Traces to GV-3.5.1.*

The SCRM team is a standing group that meets each month and whenever a Tier 1 supplier changes. Its members are named by position.

| Position | Role on the team |
|---|---|
| Supply chain lead, Program Office | Chairs the team and owns this plan |
| Contracting officer | Puts the clauses into each contract and enforces them |
| Program legal counsel | Reviews licenses, data rights, and FOCI findings |
| PMO ISSE | Ties supplier risk to the SADD and the risk register |
| ISSM | Receives counterfeit and compromise reports |
| Platform Team's data center lead | Owns receipt and inspection of data center hardware |
| Fleet Operations' operations lead | Owns receipt and inspection of fleet equipment |
| ML Team lead | Brings AI suppliers and model publishers |

**What the team leads.**

- Vendor assessment and tiering
- The clause library and its flow-down
- The yearly supply chain assessment and dependency map
- Counterfeit reporting and disposal of suspect parts
- Tracking every supplier finding to closure
- Reviewing and revising this plan, under Periodic Review and Revision

**Marking and storage.** A live copy of this plan is CUI, and this copy is notional and unclassified. Read together, its supplier names, concentrations, and inspection indicators would show an adversary where to attack KESTREL's supply chain. It is therefore held in the SCRM Confluence space, which only the SCRM team, the ISSM, the ISSOs, and the PMO ISSE can open. The Supplier Register, the dependency map, and the supply chain risk finding register sit on restricted pages in the same space. Staff outside the security organization receive a procedural extract under Approval, never the plan itself. The plan's [record](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/scrm.yaml) holds the team, the handling, the distribution, and every revision trigger, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/check_scrm.py) holds this page to it.

---

## 2. Vendor Assessment and Risk Tiering

*Traces to GV-3.1.1 and GV-3.1.2.*

**Before award.** Every commercial supplier answers KESTREL's security questionnaire before a contract is awarded, including the Phase 1 awards. The questionnaire asks about:

- Ownership, and any foreign ownership, control, or influence
- The supplier's own key suppliers and where they are based
- Its NIST SP 800-171 assessment score and CMMC status
- Its secure development and delivery practice
- Its vulnerability disclosure and incident reporting
- Its support commitments and end-of-life notice

**Checks before award.** The supply chain lead checks each supplier's score in the Supplier Performance Risk System. The contracting officer confirms the supplier is not excluded under FAR 52.204-25, and is not named in a FASCSA order under FAR 52.204-30.

**Evidence accepted instead of an answer.** A current certificate can answer the practice questions it covers. KESTREL accepts a CMMC certificate, a SOC 2 Type II report, or an ISO/IEC 27001 certificate. No evidence answers the ownership questions, which every supplier must answer itself.

**Decision.** The supply chain lead reviews each response, and the SCRM team decides one of three outcomes.

- Proceed
- Proceed with conditions, each with an owner and a date
- Do not award

**Tiers.** A supplier's tier comes from what it can reach.

| Tier | Criteria | Examples today | Reassessed |
|---|---|---|---|
| 1 | Reaches the fleet, mission data, or keys, or builds what reaches them | The aircraft manufacturer, both payload vendors, Microsoft, Red Hat, Entrust, Yubico, CyberArk, Palo Alto Networks, Pomerium, GitLab, JFrog, Keyfactor, Contrast Security, Trellix, the penetration testing provider, and the performer | Every year |
| 2 | Holds security configuration, telemetry, or backups, or carries encrypted traffic, but no mission data in the clear | Atlassian, Splunk, Veeam, NetApp, Cisco, Infoblox, Nozomi Networks, Corelight, Acalvio, AttackIQ, Bastille, the circuit carriers | Every three years |
| 3 | Reaches no KESTREL data | Blancco, the paging service, the time server vendor, Tenable, GitGuardian | Every three years, with a shorter questionnaire |

A supplier moves up a tier when what it can reach grows. The AI/ML Governance Charter may raise an AI supplier's tier further for AI exposures.

**The register.** Each supplier's reach, tier, assessments, conditions, findings, and next reassessment are kept in the [Supplier Register](Supplier-Register). A check in the Validate infrastructure workflow derives each tier from the supplier's reach and fails if a supplier was awarded before its assessment or a reassessment is overdue.

**Open-source components.** Open source has no supplier to question or contract with. Its admission runs through the ASP's approved component catalog instead. The supply chain lead watches each admitted product for a change of ownership. Promptfoo is the first case to check, since a larger company acquired it.

---

## 3. Contract Security Requirements

*Traces to GV-3.2.1, GV-3.2.2, GV-3.2.3, and GV-3.2.4.*

**The clause library.** The library holds every security clause KESTREL uses, grouped so each contract carries only what its risk needs. Each contract's record names its kinds, such as hardware or CUI, and the kinds decide the sets it must carry. The clause index, each contract's sets, and every verification are kept in the [Contract Security Register](Contract-Security-Register). The full text of each KESTREL clause is held in Confluence with the contracting officer and program counsel.

| Clause set | Applies to | Adds |
|---|---|---|
| Base | Every contract, except a DoD service agreement | DFARS 252.204-7012, FAR 52.204-21, 52.204-23, 52.204-25, 52.204-27, and 52.204-30, CNSA 2.0 support or an approved exception, right to audit, allocation of responsibility and acceptance criteria, and flow-down to subcontractors |
| Software | Any software, firmware, or software service | SBOM delivery with component hashes, vulnerability disclosure, and notice of a compromise or a failed audit |
| Hardware | Any physical component | DFARS 252.246-7007 and 252.246-7008 for counterfeit parts, firmware signing, sourcing through authorized channels, and tamper-evident packaging with checkable serial and lot records |
| Cloud | Any cloud computing service | DFARS 252.239-7010 |
| Service | Any service run on the provider's own systems | Disclosure of the functions, ports, protocols, and services it uses, and yearly compliance evidence |
| CUI | Any supplier that will hold KESTREL's CUI on its own systems | DFARS 252.204-7019, 252.204-7020, 252.204-7021, and 252.204-7025, and KESTREL's clause on CUI held on external systems |
| Development | Any supplier that develops, integrates, or modifies KESTREL components | The functional properties and design information of the controls it delivers, a secure delivered configuration, early disclosure of ports and services, criticality analysis, and developer security training |
| Identity | Any credential, token, or PIV product | PIV products only from the FIPS 201 approved products list |
| Personnel | Any contract whose staff hold KESTREL accounts or work on its components | FAR 52.204-9, personnel screening, personnel and data handling terms, sponsorship and identity proofing through the Trusted Associate Sponsorship System before an account is enabled, and a signed daily personnel extract by 05:00 with a termination event within 4 hours of a separation |
| Specific | One contract each | Payload vendor data rights, path diversity and priority restoration for circuits, onboard trusted execution support, rules of engagement and AI red team scope, the CSSP containment role, and FIPS 140-3 validation for HSMs and tokens |

**CMMC follows CUI, not tier.** DFARS 252.204-7021 is carried by every supplier that will hold KESTREL's CUI, whatever its tier. A Tier 1 supplier selling a commercial product that holds no KESTREL CUI does not carry it, because the CMMC requirement does not reach commercial products bought as such. The personnel set also carries the sponsorship, proofing, and personnel feed terms the identity outcomes rely on.

**Post-quantum readiness.** Every supplier of a product that uses public-key cryptography answers the post-quantum readiness questions that ASD's ACSC, CISA, and NSA published in 2026, which NSA advisory PP-26-4956 points to. The answers show which CNSA 2.0 algorithms the product supports today, which arrive in an update and when, and whether the product can run only the approved profile once upgraded. A product with no path to CNSA 2.0 is weighed at award, and the PMO ISSE records its answers against its entry in the cryptographic inventory, under KMP Section 1.

**Acquisition requirements.** Each acquisition also states the security functions the product must provide and the design information the supplier must deliver. It also states the supplier's configuration and supply chain duties. The PMO ISSE writes these from the SADD.

**Checking contracts.** The supply chain lead verifies, before award and at each modification, that the contract carries every set its kinds require. The same check confirms that each subcontract holding KESTREL components or information carries the clauses marked for flow-down. A clause written after a contract was executed is added by a bilateral modification, and the verification is repeated once the supplier accepts it. A check in the Validate infrastructure workflow compares each contract's sets with the clauses the Security Implementation Plan's contracting table names.

**Compliance monitoring.** The supply chain lead reviews every executed contract each year, in one sweep, so no contract's anniversary falls between reviews. The review collects the SPRS and CMMC affirmations, the SBOMs and disclosure notices, and any compromise notices each contract requires. A supplier that does not perform is recorded as a finding against it in the [Supplier Register](Supplier-Register). A compromise notice is handled at once as an incident under the IRP, not held for the yearly review.

**SBOM intake.** Each SBOM a supplier delivers is validated at intake rather than held for the yearly review. The [vendor SBOM register](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/sboms.yaml) (`tools/suppliers/sboms.yaml`) records each one against its product and version, under ASP Section 3. A requested SBOM that passes its due date becomes a finding in the Supplier Register. A finding still open at its own due date goes to the steering committee, which decides whether the product stays in use under tightened monitoring.

**CUI on supplier systems.** A supplier that holds KESTREL's CUI on its own systems must meet DFARS 252.204-7012 and NIST SP 800-171. KESTREL holds them to Revision 2, because DFARS Class Deviation 2024-O0013 directs the alternate clause that names it. The supply chain lead rechecks the deviation's status at each award and each yearly review, and Revision 3 is adopted only when the deviation is rescinded or the contracting officer authorizes it. Before any CUI is shared, the supply chain lead confirms the party's NIST SP 800-171 assessment in SPRS, no more than three years old, and its current CMMC Level 2 certificate. Today the performer, the aircraft manufacturer, both payload vendors, the penetration testing provider, and four of their subcontractors hold KESTREL's CUI.

---

## 4. Supply Chain Risk Assessment and Dependency Mapping

*Traces to GV-3.3.1, GV-3.3.2, and GV-3.3.3. From Phase 2.*

**The assessment.** Each year the supply chain lead assesses every Tier 1 supplier and the products KESTREL depends on most. Each source is examined for:

- Its origin, and where its key parts are made
- Its ownership and control
- Its development and delivery practice
- Its support commitments, and how long they run

The ownership factor counts as answered only by the supplier's written answers, and a supplier yet to answer is itself a finding. Each finding is scored on the risk charter's scale, from likelihood and impact, and not on a separate scale. The assessment is also updated within 30 days of a material change. Examples are a supplier acquisition, a public compromise, or a new Tier 1 supplier.

**The dependency map.** The map traces which suppliers and components each essential function rests on. It takes each function's criticality from the business impact analysis tags in Jira Service Management Assets, rather than rating it again.

**Concentration criteria.** The map flags any of these:

- One supplier behind more than one Tier 1 service
- A component with a single source and no qualified alternative
- A key part made in a country the SCRM team names as a concern
- Any of the above one tier below a direct supplier, found from its questionnaire and SBOMs

**Known concentrations.** Microsoft provides the cloud, the Microsoft 365 tenant, Windows, and the foundation model. The aircraft manufacturer is the single source for the aircraft, stations, and launch equipment. Entrust is the single source for the HSMs. Each is recorded in the map with its treatment.

**Countries of concern.** The SCRM team names the foreign adversaries that 15 CFR 791.4 lists: China, Cuba, Iran, North Korea, Russia, and Venezuela. A key part made in one of them is a concentration at whatever tier the map finds it.

**Finding tracking.** *Traces to GV-3.3.3.* Each finding from the assessment or the map is recorded with its owner, its score, the CCSD rows it touches, its treatment path, and its target date. A treatment path is a concrete step, such as qualifying a second source, holding spares, or renegotiating at renewal. A finding closes in one of six ways:

- A supplier fix
- A qualified second source
- A compensating control
- A decision to stop using the supplier
- A risk carried within its tolerance tier under Section 7
- An acceptance granted under Risk Acceptance Process (`RK-1.4`)

A finding whose only honest treatment is acceptance goes to that process, and the SCRM team never accepts it alone. A finding rated Moderate or above is also entered in the risk register. A vendor assessment finding stays in the Supplier Register, and the map names it rather than copying it.

**The record.** The assessment, the map, and the finding register are held in [`supply-chain-risk.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/supply-chain-risk.yaml), which stands in for their restricted Confluence pages and Jira queue. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/check_supply_chain_risk.py) in the Validate infrastructure workflow fails on four conditions. First, a Tier 1 or mapped supplier goes unassessed. Second, a dependency the business impact analysis names is missing from the map. Third, a concentration the criteria find has no finding. Fourth, a finding passes its target, or is carried outside its tolerance tier.

---

## 5. Sourcing, Inspection, and Firmware Provenance

*Traces to GV-3.4.1, GV-3.4.2, GV-3.4.3, and GV-3.4.4.*

**Sourcing.** KESTREL buys aircraft, stations, and payloads only from their manufacturers, with spares and repairs through the aircraft manufacturer's depot exchange. Data center hardware, HSMs, and security keys come only from the manufacturer or an authorized reseller. A reseller proves its status with the manufacturer's current authorization, and the authorization's end date is recorded. Each manufacturer delivers three items of evidence. These are its authorization statement naming its channels, its signed firmware or published hashes, and, for anything that reaches the fleet, a component bill of materials.

**Exceptions.** A sole-source or obsolete part bought outside these channels needs the SCRM team's approval, a risk acceptance under Risk Acceptance Process (`RK-1.4`), and heightened inspection at receipt. Each exception has an end date, and none is open today.

**The sourcing record.** Each manufacturer's channels, evidence, and the component classes it supplies are kept in [`sources.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/sources.yaml). A check in the Validate infrastructure workflow ties every hardware contract and every supported component class to a source. It fails on a lapsed reseller authorization or on missing evidence. The KVM hosts and the Veeam repository servers have no hardware supplier in the register, which is open as finding SCRM-17.

**Inspection.** Every hardware item is inspected when it arrives, and again when it returns from vendor service, repair, or travel. Inspection comes before the item enters service and before its packaging is discarded. It checks four indicators:

- Packaging and tamper seals are intact and match the manufacturer's
- Markings and labels match the manufacturer's reference images
- Serial and lot numbers match the order and the manufacturer's records
- Weight, finish, and connectors match a known-good unit

The Platform Team inspects data center hardware from Phase 1, and its receiving staff are trained on the indicators. Fleet Operations inspects fleet equipment from Phase 3, after the same training. Hardware already in service when this section took effect received a baseline inspection against the same indicators.

**Rescans.** Under CCSD tailoring action 4, fielded hardware is rescanned against the same four indicators each year, whether or not it changed custody. Every class in service is rescanned within a year of its baseline or its last rescan. The rescan starts at the operating sites, then the alternate site, then the data center, since the less-controlled sites carry more risk. Parts that entered through vendor service, repair, or the depot exchange since the last scan get the closest look. Each rescan also reads every device's running firmware and compares it with the device's verified record. Data center hardware is rescanned from Phase 2, at a maintenance window, and stations and aircraft avionics join in Phase 3, when the fleet arrives. Each result is recorded as an inspection on the device's record in Jira Service Management Assets.

**Suspect parts.** A suspect part is quarantined at once and is never installed. The supply chain lead reports it to its source, to GIDEP, to the contracting officer, and to the ISSM.

**Firmware.** Firmware comes only from the manufacturer or its authorized channel. Its signature is verified before it is installed. If it is unsigned, its hash is checked against the manufacturer's signed release list instead, with [`verify_firmware.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/verify_firmware.py). An image that fails either check is quarantined and reported as a suspect part, and never installed. Each verified version is recorded against its device in Jira Service Management Assets, with its source channel, its method, and who verified it. Fleet models are verified on the spares bench in Phase 2, against the approved firmware CMP Section 4 records for each model. The [firmware record](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/firmware.yaml) stands in for those Assets attributes.

**Checks.** The [provenance check](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/check.py) in the Validate infrastructure workflow fails on four conditions. First, a class in service has no baseline or rescan within the year. Second, firmware was obtained through a channel its source does not offer. Third, firmware was verified by a method its source's evidence does not call for. Fourth, a fleet model was verified at a version other than its approved one.

---

## 6. Component Disposal and Sanitization

*Traces to GV-3.4.5.*

Some components are retired from service, or replaced for a supply chain reason. Each is disposed of so nobody can recover it for resale or study it. Every KESTREL component is CUI.

| Component | Method |
|---|---|
| Drives and storage modules | Purged on site with Blancco to NIST SP 800-88, verified, then shredded |
| HSMs and datalink crypto modules | Zeroized on site, then destroyed through the manufacturer's process |
| Aircraft avionics and station boards | Keys zeroized and storage wiped, then physically destroyed |
| A suspect counterfeit part | Kept as evidence until GIDEP and the source close the report, then destroyed. It is never returned for credit. |

A component is never resold, returned to a vendor for credit, donated, or recycled before it is destroyed. Its storage is sanitized first, by the media methods in the Media Protection Procedures, through the secure decommissioning record (`DI-2.3`). The rest of the component is then destroyed on site, so its design and configuration cannot be studied and its parts cannot re-enter the supply chain. A performer and a different verifier sign each certificate.

Each disposal is recorded in Jira Service Management Assets with its method and a certificate of destruction. The [sourcing record](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/sources.yaml) holds the technique for every component class, and its check fails on a class with no technique or a disposal verified by its own performer. It also fails on a suspect part destroyed before GIDEP closes its report.

---

## 7. Supply Chain Risk Strategy

*Traces to GV-3.5.1.*

**NIST Control Mapping:** PM-30 (partial). The parent organization's supply chain strategy sits above this section, which applies it to KESTREL.

**Appetite.** KESTREL scores supply chain risk on the Risk Management Program Charter's scale and holds it to the same tolerance tiers. A supplier risk that reaches CCSD rows 6, 8, 10, or 13, namely command and control, certified models, signed releases, or key material, falls in the flight safety and keys tier. KESTREL carries only Very Low risk there without treatment, so a Tier 1 supplier that touches those rows gives up schedule before KESTREL carries its risk. Every other supplier risk falls in the mission data tier, where Low is carried.

**Accepted mitigations.** When a supplier cannot meet a requirement, these are the mitigations KESTREL accepts in its place, each for a stated term:

| Shortfall | Accepted mitigation | Decided by |
|---|---|---|
| No SBOM for firmware | The image's hash is checked against the manufacturer's signed release list at receipt, until the SBOM arrives | The steering committee, for the aircraft manufacturer |
| An SBOM without component hashes | Each release is installed only after its hash matches the supplier's signed list, and the supply chain lead matches the SBOM to the installed packages by hand | The steering committee, for Infoblox |
| A foreign parent not yet reviewed | The product stays passive, with no outbound connection, and takes updates only through Artifactory | The steering committee, for Nozomi Networks |
| A sole-source or obsolete part outside authorized channels | Heightened inspection at receipt and a risk acceptance, under Section 5's exceptions | The SCRM team, with the acceptance authority |

A new kind of mitigation joins this table only through a revision of this plan. A supplier that will not close a finding goes to the steering committee, whose decision log tracks it.

**Owning roles.** The supply chain lead owns this strategy and the plan. The contracting officer enforces it in contracts, the PSO decides ownership and FOCI questions with DCSA, and the PMO ISSE carries each supplier risk scored Moderate or above into the risk register.

---

## Appendix: Reference Data and Live Registers

Each item below is living data kept where the team works with it.

**Standard Security Clause Library, full text** *(GV-3.2.1)*: Held in Confluence with the contracting officer and program counsel, organized by the clause sets in Section 3. Its index, each contract's sets, and every verification and review are in the [Contract Security Register](Contract-Security-Register).

**Critical Component/Vendor Dependency Map** *(GV-3.3.2, from Phase 2)*: Held in Confluence, with each concentration finding and its treatment. [`supply-chain-risk.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/supply-chain-risk.yaml) stands in for it.

**Vendor Assessment Findings Register and Supply Chain Risk Finding Register** *(GV-3.1.3, GV-3.3.3)*: Held in Jira, and each vendor finding is listed in the [Supplier Register](Supplier-Register). A vendor finding the supplier will not close goes to the steering committee.

**Software/Hardware Supply Chain Risk Assessment, completed report** *(GV-3.3.1, from Phase 2)*: Held in Confluence, updated each year and within 30 days of a material change. The same file stands in for it.

**Third-Party Application Registry** *(GV-3.1.4)*: Each self-hosted third-party product's record in Jira Service Management Assets, added once its assessment passes and listed in the [Supplier Register](Supplier-Register). It links to the supplier's tier and contract rather than restating them.

---

## Approval

*Traces to GV-3.5.2.*

**Reviewed By:** The ISSM and the PMO ISSE, against the SADD's supply chain outcomes, the Supplier Register, and the Contract Security Register.

**Approved By:** The Configuration Control Board, chaired by the chief engineer, in [CCB-2027-146](Configuration-Control-Board-Decision-Log). It approved version 1.3 at the first annual review, in [CCB-2027-195](Configuration-Control-Board-Decision-Log).

**Circulated To:** the SCRM team, the Security Team, and the contracting officer receive the full plan. Procurement staff, the Platform Team's receiving staff, Fleet Operations' logistics and receiving staff, and the ML Team receive the procedural extract. It holds the sourcing rules, the inspection indicators, the suspect part steps, the disposal methods, and the clause sets a contract must carry, with no supplier findings or concentrations.

**Approval Date:** 2028-10-18, and 2029-10-16 for version 1.3.

---

## Periodic Review and Revision

*Traces to GV-3.5.3.*

**Review Cadence:** Annually, as a floor, within a year of the last approval. Each review reads the open findings in the Supplier Register and the supply chain risk finding register, the latest dependency map refresh, and every trigger event since the last review. The supply chain lead decides each trigger event within 30 days of learning of it, as a revision or as no change with the reason, and the plan's record keeps every decision.

**Revision Triggers:**
- A supplier acquisition, ownership change, or public compromise
- A change to a Tier 1 supplier
- A component reaching end of support
- A change in KESTREL's supplier base or dependency map
- A change in contracting rules or the clause library
- A register finding, or a dependency map refresh, that can only close by changing this plan
- A product substitution recorded in the Security Implementation Plan, for any product this document names
