> **Notional system.** KESTREL is fictional. This page stands in for the clause library and contract records in KESTREL's self-hosted Confluence and Jira. The regulatory clauses are real. The KESTREL clause numbers, modifications, subcontractors, and certificates are invented.

# KESTREL Contract Security Register

This register lists every security clause KESTREL's contracts can carry, the clause sets each contract must carry, and the record of checking them. It also records each party that holds KESTREL's CUI on its own systems and the verification made before any was shared.

**NIST Control Mapping:** SA-4 (partial), SA-9 (partial), SR-3(3) (full), SR-5 (partial), SR-8 (full), and PM-17 (full), with the SA-4 and SA-9 enhancements the library carries, held through GV-3.2.

*Traces to GV-3.2.1, GV-3.2.2, GV-3.2.3, and GV-3.2.4.*

**How it is kept.** The page is generated from [`clauses.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/clauses.yaml) and [`contracts.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/contracts.yaml). A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/check.py) in the Validate infrastructure workflow confirms that every contract in the Security Implementation Plan carries the clause sets its kinds require, and that every clause the contracting table names is in the library. It also confirms each executed contract was verified after award and reviewed within the year, and that every CUI holder was verified before CUI was shared. The rules are set in the [Supply Chain Risk Management Plan](Supply-Chain-Risk-Management-Plan), Section 3.

---

## Clause Sets

| Set | Applies to |
|---|---|
| base | Every contract, except a DoD service agreement relied on through its own authorization |
| software | Any software, firmware, or software service |
| hardware | Any hardware or firmware delivered as a physical component |
| cloud | Any cloud computing service |
| service | Any service the provider runs on its own systems for KESTREL |
| cui | Any supplier that will process, store, or transmit KESTREL's CUI on its own systems |
| development | Any contract under which the supplier develops, integrates, or modifies components for KESTREL |
| identity | Any credential, token, or PIV product |
| personnel | Any contract whose staff will hold KESTREL accounts or work on KESTREL components |
| specific | One contract each, named in that contract's record |

## Clause Library

A clause marked for flow-down goes into every subcontract that touches KESTREL components or information. The full text of each KESTREL clause is held in Confluence with the contracting officer and program counsel.

| Clause | Title | Set | Flows down |
|---|---|---|---|
| DFARS 252.204-7012 | Safeguarding Covered Defense Information and Cyber Incident Reporting (MAY 2024) | base | Yes |
| FAR 52.204-21 | Basic Safeguarding of Covered Contractor Information Systems (NOV 2021) | base | Yes |
| FAR 52.204-23 | Prohibition on Contracting for Hardware, Software, and Services Developed or Provided by Kaspersky Lab Covered Entities (DEC 2023) | base | Yes |
| FAR 52.204-25 | Prohibition on Contracting for Certain Telecommunications and Video Surveillance Services or Equipment (NOV 2021) | base | Yes |
| FAR 52.204-27 | Prohibition on a ByteDance Covered Application (JUN 2023) | base | Yes |
| FAR 52.204-30 | Federal Acquisition Supply Chain Security Act Orders, Prohibition (DEC 2023) | base | Yes |
| KC-01 | CNSA 2.0 support, or an NSA-approved exception or AO waiver | base | Yes |
| KC-02 | Right to audit and to assess the supplier's security, including on-site assessment by the SCA or a government team | base | Yes |
| KC-03 | Allocation of responsibility for security, privacy, and supply chain risk management between KESTREL and the supplier, and acceptance criteria for each deliverable | base | No |
| KC-10 | SBOM delivery, in CycloneDX or SPDX with component hashes, with every release | software | Yes |
| KC-11 | Vulnerability disclosure, with a published intake and a notice to KESTREL of each fixed vulnerability in a delivered product | software | No |
| KC-12 | Notice within 72 hours of a compromise of the supplier's development or delivery systems, or of a failed security audit | software | Yes |
| DFARS 252.246-7007 | Contractor Counterfeit Electronic Part Detection and Avoidance System (JAN 2023) | hardware | Yes |
| DFARS 252.246-7008 | Sources of Electronic Parts (JAN 2023) | hardware | Yes |
| KC-20 | Firmware signing, with each image signed by the manufacturer and its hash published on a signed release list | hardware | Yes |
| KC-21 | Sourcing only through the manufacturer or its authorized resellers, with the manufacturer's current authorization delivered on request | hardware | Yes |
| KC-22 | Tamper-evident packaging and seals, and serial and lot records the program can check at receipt | hardware | Yes |
| DFARS 252.239-7010 | Cloud Computing Services (JAN 2023) | cloud | Yes |
| KC-30 | Disclosure of the functions, ports, protocols, and services the provider uses to deliver its service | service | No |
| KC-31 | Provider compliance with the security requirements of its contract, with the oversight roles and the monitoring evidence each year | service | No |
| DFARS 252.204-7019 | Notice of NIST SP 800-171 DoD Assessment Requirements (NOV 2023) | cui | No |
| DFARS 252.204-7020 | NIST SP 800-171 DoD Assessment Requirements (NOV 2023) | cui | Yes |
| DFARS 252.204-7021 | Contractor Compliance With the Cybersecurity Maturity Model Certification Level Requirements (NOV 2025) | cui | Yes |
| DFARS 252.204-7025 | Notice of Cybersecurity Maturity Model Certification Level Requirements (NOV 2025) | cui | No |
| KC-40 | CUI on external systems, requiring protection to NIST SP 800-171 at the revision the library names, verification before any CUI is shared, and the same terms in any subcontract that will hold it | cui | Yes |
| KC-50 | Functional properties of the security controls the supplier delivers | development | Yes |
| KC-51 | Design and implementation information for those controls | development | Yes |
| KC-52 | Delivery in a secure, documented configuration | development | Yes |
| KC-53 | Identification of the functions, ports, protocols, and services the delivered product uses, early in development | development | Yes |
| KC-54 | Criticality analysis of the delivered components, to the depth the program specifies | development | Yes |
| KC-55 | Developer training on the security functions the supplier delivers | development | No |
| KC-56 | Flow-down of every clause marked for flow-down into each subcontract that touches KESTREL components or information | base | Yes |
| KC-60 | PIV products only from the FIPS 201 approved products list | identity | Yes |
| FAR 52.204-9 | Personal Identity Verification of Contractor Personnel (JAN 2011) | personnel | Yes |
| KC-70 | Screening of the developer's personnel who work on KESTREL components, to the position designation the program sets | personnel | Yes |
| KC-71 | Personnel and data handling terms, including return of KESTREL information and credentials at the end of work | personnel | Yes |
| KC-72 | Sponsorship and identity proofing of each contractor person through the Trusted Associate Sponsorship System before a KESTREL account is enabled | personnel | Yes |
| KC-73 | A signed daily full personnel extract delivered by 05:00, and a termination event within 4 hours of each separation | personnel | Yes |
| KC-80 | Path diversity, with each circuit on a separate physical path and meet-me point | specific | Yes |
| KC-81 | Priority restoration of each circuit | specific | Yes |
| KC-82 | Onboard trusted execution environment support in the aircraft's mission computer | specific | Yes |
| KC-83 | Payload vendor data rights, keeping each vendor's own data in its own training sets | specific | No |
| KC-84 | Rules of engagement for penetration testing | specific | Yes |
| KC-85 | AI red team scope, naming the models, agents, and attack classes in scope | specific | Yes |
| KC-86 | CSSP containment role and the terms for running pre-approved containment playbooks | specific | No |
| KC-87 | FIPS 140-3 Level 3 validation of the delivered HSMs | specific | No |
| KC-88 | FIPS 140-3 validation of the delivered tokens | specific | No |
| KC-89 | Support for the legacy workstation's operating system for the option's term | specific | No |
| KC-90 | Page content limited to an incident ID and severity | specific | No |
| KC-91 | Written confirmation, within 30 days of KESTREL's notice, that a retired model deployment, any fine-tuned weights, and any stored data are deleted | specific | Yes |

**NIST SP 800-171 revision.** Contracts carrying DFARS 252.204-7012 hold suppliers to Revision 2. The basis is DFARS Class Deviation 2024-O0013, issued 2024-05-02, which directs contracting officers to use an alternate 252.204-7012 requiring NIST SP 800-171 Revision 2 until the deviation is rescinded. NIST published Revision 3 on 2024-05-14. KESTREL adopts it for a contract only when the deviation is rescinded or the contracting officer authorizes it, and the supply chain lead rechecks the deviation's status at each award and each annual review.

---

## Contracts

| Contract | Party | Clause sets | Specific clauses | Executed | Verified | Modification | Last review | Next review |
|---|---|---|---|---|---|---|---|---|
| Prime contract | The performer | base, software, service, cui, development, personnel |  | 2026-10-30 | 2028-05-12 | P00007, adds KC-40, KC-70, KC-71, KC-72, KC-73, DFARS 252.204-7021, accepted 2028-05-12 | 2030-05-08, met | 2031-05-08 |
| C01 | Microsoft Azure Government (IL5) | base, cloud, service, software |  | 2027-01-11 | 2027-01-11 |  | 2030-05-08, met | 2031-05-08 |
| C02 | Microsoft | base, cloud, service, software |  | 2027-03-15 | 2027-03-15 |  | 2030-05-08, met | 2031-05-08 |
| C03 | Atlassian | base, software |  | 2027-09-06 | 2027-09-06 |  | 2030-05-08, met | 2031-05-08 |
| C04 | GitLab | base, software |  | 2027-10-25 | 2027-10-25 |  | 2030-05-08, met | 2031-05-08 |
| C05 | JFrog | base, software |  | 2027-10-25 | 2027-10-25 |  | 2030-05-08, met | 2031-05-08 |
| C06 | Splunk | base, software |  | 2027-05-10 | 2027-05-10 |  | 2030-05-08, met | 2031-05-08 |
| C07 | CyberArk | base, software |  | 2027-06-14 | 2027-06-14 |  | 2030-05-08, met | 2031-05-08 |
| C08 | Palo Alto Networks | base, hardware, software |  | 2027-05-24 | 2027-05-24 |  | 2030-05-08, met | 2031-05-08 |
| C09 | Cisco | base, hardware, software |  | 2027-05-10 | 2027-05-10 |  | 2030-05-08, met | 2031-05-08 |
| C10 | Entrust | base, hardware, software | KC-87 | 2027-07-12 | 2027-07-12 |  | 2030-05-08, met | 2031-05-08 |
| C11 | Keyfactor | base, software |  | 2027-07-12 | 2027-07-12 |  | 2030-05-08, met | 2031-05-08 |
| C12 | Infoblox | base, software |  | 2027-07-19 | 2027-07-19 |  | 2030-05-08, met | 2031-05-08 |
| C13 | Nozomi Networks | base, software |  | 2027-08-16 | 2027-08-16 |  | 2030-05-08, met | 2031-05-08 |
| C14 | Corelight | base, software |  | 2027-08-16 | 2027-08-16 |  | 2030-05-08, met | 2031-05-08 |
| C15 | Veeam | base, software |  | Not yet | Before award |  |  |  |
| C16 | NetApp | base, hardware, software |  | Not yet | Before award |  |  |  |
| C17 | Acalvio | base, software |  | 2029-07-16 | 2029-07-23 |  | 2030-05-08, met | 2031-05-08 |
| C18 | AttackIQ | base, software |  | 2029-12-03 | 2029-12-17 |  | 2030-05-08, met | 2031-05-08 |
| C19 | Contrast Security | base, software |  | 2029-06-08 | 2029-06-12 |  | 2030-05-08, finding SCRM-26 | 2031-05-08 |
| C20 | Microchip Technology | base, hardware |  | 2027-06-21 | 2027-06-21 |  | 2030-05-08, met | 2031-05-08 |
| C21 | Red Hat | base, software |  | 2027-04-12 | 2027-04-12 |  | 2030-05-08, met | 2031-05-08 |
| C22 | Pomerium | base, software |  | 2027-09-20 | 2027-09-20 |  | 2030-05-08, met | 2031-05-08 |
| C23 | Bastille | base, hardware, software |  | 2027-10-18 | 2027-10-18 |  | 2030-05-08, finding SCRM-25 | 2031-05-08 |
| C24 | Yubico | base, hardware, identity | KC-88 | 2027-06-07 | 2027-06-07 |  | 2030-05-08, met | 2031-05-08 |
| C25 | The circuit carriers | base, service | KC-80, KC-81 | 2027-04-26 | 2028-05-12 | P00002, adds KC-80, KC-81, accepted 2028-05-12 | 2030-05-08, met | 2031-05-08 |
| C26 | The aircraft, ground control station, and launch equipment manufacturer | base, hardware, software, cui, development, personnel | KC-82 | 2027-02-22 | 2028-05-12 | P00004, adds KC-82, KC-40, KC-54, accepted 2028-05-12 | 2030-05-08, met | 2031-05-08 |
| C27 | Payload Vendor A and Payload Vendor B | base, hardware, software, cui, development, personnel | KC-83 | 2027-03-08 | 2028-05-12 | P00003, adds KC-40, KC-54, accepted 2028-05-12 | 2030-05-08, met | 2031-05-08 |
| C28 | The penetration testing provider | base, service, cui, personnel | KC-84, KC-85 | 2027-11-08 | 2028-05-12 | P00001, adds KC-85, accepted 2028-05-12 | 2030-05-08, met | 2031-05-08 |
| C29 | Tenable and GitGuardian | base, service |  | 2027-09-27 | 2027-09-27 |  | 2030-05-08, met | 2031-05-08 |
| C30 | Blancco | base, software |  | 2027-11-15 | 2027-11-15 |  | 2030-05-08, met | 2031-05-08 |
| C31 | The CSSP service agreement amendment | None | KC-86 | 2028-05-19 | 2028-05-19 | KESTREL annex, adds KC-86, accepted 2028-05-19 | 2030-05-08, met | 2031-05-08 |
| C32 | Trellix | base, software | KC-89 | Not yet | Before award |  |  |  |
| C33 | The paging service | base, service | KC-90 | 2027-12-20 | 2027-12-20 |  | 2030-05-08, met | 2031-05-08 |

## Flow-Down to Subcontracts

| Contract | Subcontractor | Holds CUI | Flow-down verified |
|---|---|---|---|
| Prime contract | The performer's test and evaluation subcontractor | Yes | 2028-05-12 |
| C26 | The flight control firmware house | Yes | 2028-05-12 |
| C26 | The datalink firmware house | Yes | 2028-05-12 |
| C27 | Payload Vendor B's sensor firmware house | Yes | 2028-05-12 |

## CUI on External Systems

Each party below holds KESTREL's CUI on its own systems. Before any CUI was shared, the supply chain lead confirmed its NIST SP 800-171 assessment in SPRS and its CMMC Level 2 certificate.

| Party | Contract | What it holds | SPRS assessment | CMMC Level 2 | Last affirmed | Verified | CUI first shared |
|---|---|---|---|---|---|---|---|
| The performer | Prime contract | Source code on the performer laptops, design documents, and the authorization package drafts | 2029-08-28 | 2029-08-28 to 2032-08-28 | 2030-04-16 | 2026-10-05 | 2026-10-30 |
| The performer's test and evaluation subcontractor | Prime contract | Test plans and results for KESTREL releases | 2027-11-02 | 2027-11-02 to 2030-11-02 | 2030-04-16 | 2028-05-12 | 2028-05-12 |
| The aircraft, ground control station, and launch equipment manufacturer | C26 | Interface control documents, the onboard model packaging format, and KESTREL's datalink key loading procedures | 2029-11-08 | 2029-11-08 to 2032-11-08 | 2030-01-09 | 2027-01-18 | 2027-02-22 |
| The flight control firmware house | C26 | The flight control interface control documents | 2030-04-23 | 2030-04-23 to 2033-04-23 | 2030-04-23 | 2028-05-12 | 2028-05-12 |
| The datalink firmware house | C26 | The datalink interface control documents | 2030-03-26 | 2030-03-26 to 2033-03-26 | 2030-03-26 | 2028-05-12 | 2028-05-12 |
| Payload Vendor A | C27 | Payload interface control documents and the processing pipeline's integration specifications | 2029-10-30 | 2029-10-30 to 2032-10-30 | 2030-01-20 | 2027-02-03 | 2027-03-08 |
| Payload Vendor B | C27 | Payload interface control documents and the processing pipeline's integration specifications | 2027-12-08 | 2027-12-08 to 2030-12-08 | 2030-01-20 | 2027-12-09 | 2027-12-10 |
| Payload Vendor B's sensor firmware house | C27 | The sensor interface control documents | 2027-08-30 | 2027-08-30 to 2030-08-30 | 2030-02-06 | 2028-05-12 | 2028-05-12 |
| The penetration testing provider | C28 | Test findings, rules of engagement, and the architecture extracts each test needs | 2027-06-20 | 2027-06-20 to 2030-06-20 | 2030-04-08 | 2027-10-04 | 2027-11-08 |
