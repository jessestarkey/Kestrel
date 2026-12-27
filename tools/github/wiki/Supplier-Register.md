> **Notional system.** KESTREL is fictional. This page stands in for the supplier register in KESTREL's self-hosted Confluence and Jira. Its questionnaire dates, SPRS scores, findings, and keys are invented. The parent companies it records are real ownership changes.

# KESTREL Supplier Register

This register records every commercial supplier, the tier its reach puts it in, the assessment that came before its award, and when it is next reassessed. It also tracks every finding to closure and lists each self-hosted third-party product's record in the asset inventory.

**NIST Control Mapping:** PM-30(1) (partial), SR-6 (partial), CM-8 (partial), held through GV-3.1.

*Traces to GV-3.1.1, GV-3.1.2, GV-3.1.3, and GV-3.1.4.*

**How it is kept.** The register is generated from [`suppliers.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/suppliers.yaml). A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/check.py) in the Validate infrastructure workflow confirms that every contract in the Security Implementation Plan has a supplier or a recorded exclusion. It also confirms that each tier matches what the supplier can reach, that no supplier was awarded before its assessment, and that no reassessment or finding is overdue. The questionnaire and the tiering rules are set in the [Supply Chain Risk Management Plan](Supply-Chain-Risk-Management-Plan), Section 2. The supply chain lead reviews the whole register each year, through a recurring issue on the board.

---

## Suppliers

| Supplier | Contracts | Reach | Tier | Decision | Awarded | Next reassessment |
|---|---|---|---|---|---|---|
| The aircraft, ground control station, and launch equipment manufacturer | C26 | Fleet, builds | 1 | Proceed with conditions | 2027-02-22 | 2031-01-13 |
| Contrast Security | C19 | Mission data | 1 | Proceed with conditions | 2029-06-08 | 2030-12-03 |
| CyberArk (Palo Alto Networks, since February 2026) | C07 | Keys | 1 | Proceed | 2027-06-14 | 2031-05-07 |
| Entrust | C10 | Keys | 1 | Proceed | 2027-07-12 | 2031-05-28 |
| GitLab | C04 | Builds | 1 | Proceed | 2027-10-25 | 2030-09-18 |
| JFrog | C05 | Builds | 1 | Proceed with conditions | 2027-10-25 | 2030-09-20 |
| Keyfactor | C11 | Keys | 1 | Proceed | 2027-07-12 | 2031-05-30 |
| Microsoft | C02 | Mission data, builds | 1 | Proceed | 2027-03-15 | 2031-02-06 |
| Palo Alto Networks | C08 | Mission data, security configuration | 1 | Proceed | 2027-05-24 | 2031-04-16 |
| Payload Vendor A | C27 | Fleet, mission data | 1 | Proceed | 2027-03-08 | 2031-01-22 |
| Payload Vendor B | C27 | Fleet, mission data | 1 | Proceed with conditions | 2027-03-08 | 2031-01-22 |
| The penetration testing provider | C28 | Mission data, keys | 1 | Proceed | 2027-11-08 | 2030-10-02 |
| The performer | Prime contract | Fleet, mission data, keys, builds | 1 | Proceed | 2026-10-30 | 2030-10-03 |
| Pomerium | C22 | Mission data | 1 | Proceed with conditions | 2027-09-20 | 2031-08-13 |
| Red Hat | C21 | Mission data, builds | 1 | Proceed | 2027-04-12 | 2031-03-04 |
| Trellix | C32 | Mission data | 1 | Not yet assessed | Not yet | Before award, Supply chain lead |
| Yubico | C24 | Keys | 1 | Proceed | 2027-06-07 | 2031-04-29 |
| Acalvio | C17 | Security configuration | 2 | Proceed | 2029-07-16 | 2032-06-30 |
| Atlassian | C03 | Security configuration | 2 | Proceed | 2027-09-06 | 2033-07-29 |
| AttackIQ | C18 | Security configuration | 2 | Proceed | 2029-12-03 | 2032-11-30 |
| Bastille | C23 | Telemetry | 2 | Proceed | 2027-10-18 | 2030-09-12 |
| The circuit carriers | C25 | Encrypted traffic | 2 | Proceed | 2027-04-26 | 2033-03-19 |
| Cisco | C09 | Security configuration | 2 | Proceed | 2027-05-10 | 2033-04-03 |
| Corelight | C14 | Telemetry | 2 | Proceed | 2027-08-16 | 2033-07-06 |
| Infoblox | C12 | Security configuration, telemetry | 2 | Proceed | 2027-07-19 | 2033-06-11 |
| NetApp | C16 | Backups | 2 | Proceed | Not yet | 2030-11-02 |
| Nozomi Networks (Mitsubishi Electric, since January 2026) | C13 | Telemetry | 2 | Proceed | 2027-08-16 | 2033-07-02 |
| Splunk (Cisco, since March 2024) | C06 | Telemetry | 2 | Proceed | 2027-05-10 | 2033-04-02 |
| Veeam | C15 | Backups | 2 | Proceed | Not yet | 2030-10-31 |
| Blancco | C30 | None | 3 | Proceed | 2027-11-15 | 2030-10-10 |
| GitGuardian | C29 | None | 3 | Proceed | 2027-09-27 | 2033-08-19 |
| Microchip Technology | C20 | None | 3 | Proceed | 2027-06-21 | 2033-05-14 |
| The paging service | C33 | None | 3 | Proceed | 2027-12-20 | 2030-11-28 |
| Tenable | C29 | None | 3 | Proceed | 2027-09-27 | 2033-08-19 |

## Ownership and Foreign Influence

The register records what each supplier reports about its ownership as a tiering input. The PSO and DCSA make any FOCI determination.

| Supplier | What it reports |
|---|---|
| JFrog | Headquartered in the United States with its main engineering in Israel. Recorded as a tiering input and referred to the PSO. |
| Yubico | Headquartered in Sweden, with its United States operations in California. Recorded as a tiering input and referred to the PSO. |
| Atlassian | Headquartered in the United States since 2022, with engineering in Australia. Recorded as a tiering input and referred to the PSO. |
| Nozomi Networks | Wholly owned by Mitsubishi Electric of Japan since January 2026. Recorded as a tiering input and referred to the PSO, who decides with DCSA whether mitigation is needed. |
| GitGuardian | Headquartered in France. Recorded as a tiering input and referred to the PSO. |
| Blancco | Headquartered in Finland. Recorded as a tiering input and referred to the PSO. |

## Conditions and Findings

| Supplier | Item | Owner | Due | State |
|---|---|---|---|---|
| JFrog | Condition: Name the engineering sites that can push signed Artifactory and Xray releases | Supply chain lead | 2027-12-15 | Met |
| CyberArk | SCRM-16 (Moderate): CyberArk now shares a parent with Palo Alto Networks, so one company is behind both the firewalls and privileged access. Its roadmap may change the self-hosted product's interfaces. Escalated 2028-03-31: The steering committee kept the award, since nothing yet shows a change to the self-hosted product. CyberArk's roadmap, recorded at its 2028-05-12 reassessment, keeps the self-hosted product supported with no interface change announced. The finding stays open as a concentration of firewalls and privileged access under one parent. The Phase 2 dependency map records it as a shared-supplier concentration, treated by requiring notice of any change to the self-hosted product at the C07 renewal, under GOV-2028-004. | Supply chain lead | 2028-03-31 | Open |
| Pomerium | Condition: Deliver a CycloneDX SBOM with each release, as the contract requires | Supply chain lead | 2027-11-30 | Met |
| Contrast Security | Condition: Confirm the on-premises agents send no telemetry to Contrast's cloud | Supply chain lead | 2028-01-31 | Met |
| Contrast Security | SCRM-26 (Low): Contrast sent no SBOM for the TeamServer, its agents, or the agent operator by the 2029-11-30 date KC-10 set, and says its 2030 release is the first to carry one. Escalated 2030-04-01: The supply chain lead recorded the shortfall on 2029-12-01. Nothing from C19 is fielded yet, so the contracting officer asks for the SBOM before the agents enter the inventory, and the tightened monitoring in sboms.yaml applies until it arrives. At SC-2030-04 the steering committee kept every Contrast agent out of the inventory and off fielded systems until the SBOM arrives, and the contracting officer asks Contrast to deliver it with its 2030 release. | Supply chain lead | 2030-03-31 | Open |
| The aircraft, ground control station, and launch equipment manufacturer | Condition: Name every subtier supplier of flight control and datalink firmware | Supply chain lead | 2027-06-30 | Met |
| The aircraft, ground control station, and launch equipment manufacturer | SCRM-4 (High): The manufacturer would not deliver an SBOM for the flight control firmware before the 2028 production block. Escalated 2027-08-19: The steering committee kept the award and required each firmware image's hash to be checked against the manufacturer's signed release list at receipt, until the SBOM arrives with the 2028 block. | Supply chain lead | 2027-09-30 | Closed, compensating control |
| Payload Vendor B | Condition: Complete the subtier supplier list, which omitted the sensor firmware house | Supply chain lead | 2027-09-30 | Met |
| Payload Vendor B | SCRM-7 (High): The subtier supplier list omitted the company that writes the sensor firmware. | Supply chain lead | 2027-09-30 | Closed, vendor fix |
| The penetration testing provider | SCRM-28 (Moderate): The provider's SPRS assessment and CMMC Level 2 certificate both ended on 2030-06-20 with no renewal on record, so the ISSM stopped new CUI to it under contract C28 from that date. The provider holds the EMU-2030-01 log and report, due 2030-06-05 and still outstanding. Escalated 2030-07-31: The supply chain lead took SCRM-28 to the steering committee on 2030-07-31. At its out-of-cycle meeting SC-2030-08 on 2030-08-02, under GOV-2030-032, the committee kept it open to 2030-12-21, the provider's closeout date, with the stop on new CUI in place. It places no new task order under C28 until a final certificate, every certification, and the PT-2029-01 answers are on file. | Supply chain lead | 2030-07-31 | Open |
| Infoblox | SCRM-11 (Moderate): The NIOS SBOM arrived as SPDX 2.2 with no component hashes, so Dependency-Track cannot match it to what was installed. Escalated 2028-03-31: The steering committee kept the award while Infoblox's answer on a hashed SBOM is outstanding. The answer passed its 2028-06-30 date, and the committee's first meeting re-dated it to 2029-02-28 under GOV-2028-003. Until then, each NIOS release is installed only after its image hash matches Infoblox's signed release list, and the supply chain lead matches its SBOM to the installed packages by hand. | Supply chain lead | 2028-03-31 | Closed, vendor fix |
| Nozomi Networks | SCRM-15 (Moderate): The foreign parent has not yet been reviewed by the PSO, and the sensors see OT traffic at the launch and recovery sites. Escalated 2028-02-29: The steering committee kept the award while the PSO finishes the review with DCSA. The review passed its 2028-05-31 date, and the committee's first meeting re-dated it to 2029-03-31 under GOV-2028-002. Until then the sensors stay passive, with no outbound connection, and take updates only through Artifactory. | PSO | 2028-02-29 | Closed, compensating control |
| Acalvio | SCRM-27 (Low): Acalvio sent no SBOM for the ShadowPlex Deception Center or its projection appliances by the 2030-05-31 date KC-10 set. The supply chain lead recorded the shortfall on 2030-06-01 and asked the contracting officer to request the SBOM under C17. Nothing from C17 is fielded yet, so the tightened monitoring in sboms.yaml applies until it arrives, and an SBOM still missing on 2030-09-30 goes to the steering committee. | Supply chain lead | 2030-09-30 | Open |
| AttackIQ | SCRM-29 (Low): AttackIQ sent no SBOM for AttackIQ Enterprise or its test point agent by the 2030-06-30 date KC-10 set. The supply chain lead recorded the shortfall on 2030-07-01 and asked the contracting officer to request the SBOM under C18. The platform and one test point are fielded, so the tightened monitoring in sboms.yaml applies until it arrives. An SBOM still missing on 2030-10-31 goes to the steering committee. | Supply chain lead | 2030-10-31 | Open |
| Bastille | SCRM-25 (Low): Bastille sent no SBOM for its sensor software by the 2029-03-31 date KC-10 set, and says its next major release is the first to carry one. Escalated 2029-10-01: The supply chain lead recorded the shortfall on 2029-04-01. The sensors are passive and reach only telemetry, so the contracting officer asks for the SBOM with the next release, and the tightened monitoring in sboms.yaml applies until it arrives. At SC-2029-11 the steering committee kept the sensors in use under that monitoring and asked the contracting officer to make the SBOM a condition of C23's next option. | Supply chain lead | 2029-09-30 | Open |

## Third-Party Applications

Each self-hosted third-party product is registered in the Jira Service Management Assets inventory once its supplier passes, beside the first-party applications. The records live in infra/inventory/applications.yaml and link to each supplier tier and contract here rather than restating them.

| Assets key | Product | Version | Supplier | Where it runs | Owner | Mission criticality | Intake record |
|---|---|---|---|---|---|---|---|
| KAPP-101 | Confluence Data Center | 10.2.22 | Atlassian | Platform Prod, through the internal edge | Platform Team lead | Mission essential | confluence.yaml |
| KAPP-102 | Jira Software and Jira Service Management Data Center | 10.3 | Atlassian | Platform Prod, through the internal edge | Platform Team lead | Mission essential | jira.yaml |
| KAPP-103 | GitLab Ultimate, self-managed | 17.11 | GitLab | Platform Prod, through the internal edge | Platform Team lead | Mission critical | gitlab.yaml |
| KAPP-104 | Artifactory Enterprise+ with Xray | 7.117 | JFrog | Platform Prod, through the internal edge | Platform Team lead | Mission critical | artifactory.yaml |
| KAPP-105 | Splunk Enterprise, Enterprise Security, and SOAR | 9.4 | Splunk | The data center's security monitoring segment | Security Team lead | Mission support | splunk.yaml |
| KAPP-106 | Privileged Access Manager | 14.6 | CyberArk | The data center's management segment | Identity Team lead | Mission critical | cyberark.yaml |
| KAPP-107 | Keyfactor Command | 25.2 | Keyfactor | The data center's management segment | Data Team lead | Mission critical | keyfactor.yaml |
| KAPP-108 | Panorama | 11.2 | Palo Alto Networks | The data center's management segment | Network Team lead | Mission critical | panorama.yaml |
| KAPP-109 | Pomerium Enterprise | 0.30 | Pomerium | Platform Prod, at the internal edge | Identity Team lead | Mission essential | pomerium.yaml |
| KAPP-110 | Ansible Automation Platform | 2.5 | Red Hat | The data center's management segment | Platform Team lead | Mission support | aap.yaml |
| KAPP-111 | Dependency-Track | 5.2.2 | Open source, admitted through the Artifactory catalog | Platform Prod | Security Team lead | Mission essential | dependency-track.yaml |

## Contracts Relied On Another Way

| Contract | Party | Why |
|---|---|---|
| C01 | Microsoft Azure Government (IL5) | A provider service relied on through its DoD provisional authorization, checked under Inherited Control Validation (GV-5.12). |
| C31 | The CSSP service agreement amendment | A DoD service relied on through its CSSP certification under GV-5.12, and governed by interconnection agreement KESTREL-ISA-2027-01. |
