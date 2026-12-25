> **Notional system.** KESTREL is fictional. This page stands in for the interconnection agreement register in KESTREL's self-hosted Confluence. Its counterpart signatories, dates, and agreement numbers are invented to show what a live register holds.

# KESTREL Interconnection Agreement Register

This register records every exchange that crosses KESTREL's authorization boundary, the agreement that governs it, and when that agreement is next reviewed. A party with no agreement is listed with the reason it needs none.

**NIST Control Mapping:** CA-3 (full), CA-3(7) (partial), held through GV-5.6.

*Traces to GV-5.6.1, GV-5.6.2, and GV-5.6.3.*

**How it is kept.** The register is generated from [`agreements.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/interconnections/agreements.yaml). A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/interconnections/check.py) in the Validate infrastructure workflow confirms that every flow crossing the boundary in the system description has an agreement or a recorded exclusion. It also confirms that each agreement names the [firewall rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml) that carry its flows, and that an expired agreement cannot leave its rule open. Signed copies are kept in Confluence and recorded in eMASS. The Program Office reviews every agreement each year, through a recurring issue on the board, and whenever either side changes.

---

## Agreements

| Party | Instrument | Number | Flows | Firewall rules | Status | Next review or needed by |
|---|---|---|---|---|---|---|
| The cyber defense service provider | Service agreement with an interconnection security annex | KESTREL-ISA-2027-01 | F11, F17, F31 | `f11-f31-cssp`, `f11-cssp-telemetry-forwarding`, `inbound-to-the-edge` | Signed 2027-12-30 | 2030-12-28 |
| The enterprise cross domain service provider, with the IL6 enclave's AO | Interconnection security agreement | KESTREL-ISA-2027-02 | F12, F13 | `f12-f13-cds-provider`, `f13-cds-to-feedback-endpoints` | Signed 2027-12-30 | 2030-12-28 |
| Partner Nation A (Notional) | Memorandum of agreement | KESTREL-MOA-2028-01 | F7 | `inbound-to-the-edge`, `f7-edge-to-mission-prod` | Drafted | Needed by 2030-06-30, Program Office, with the foreign disclosure officer |
| Partner Nation B (Notional) | Memorandum of agreement | KESTREL-MOA-2028-02 | F7 | `inbound-to-the-edge`, `f7-edge-to-mission-prod` | Drafted | Needed by 2030-06-30, Program Office, with the foreign disclosure officer |
| The performer | Interconnection security agreement | KESTREL-ISA-2027-03 | F14, F15, F40, F44 | `inbound-to-the-edge`, `f14-f38-f40-edge-to-platform` | Signed 2027-12-30 | 2030-12-28 |
| The parent organization's enterprise network and managed devices | Interconnection security agreement | KESTREL-ISA-2027-04 | F38, F40, F44 | `inbound-to-the-edge`, `f14-f38-f40-edge-to-platform` | Signed 2027-12-30 | 2030-12-28 |
| DoD PKI and the External Certificate Authorities | Relying party agreement | KESTREL-RPA-2027-01 | F29 | `f29-revocation` | Signed 2027-12-30 | 2030-12-28 |
| The DNS threat feed vendor | Interconnection security agreement | KESTREL-ISA-2027-05 | F29 | `f29-dns-threat-feed` | Signed 2027-12-30 | 2030-12-28 |
| The paging service | Service contract with interconnection terms | KESTREL-SVC-2027-01 | F29 | `f29-paging` | Signed 2027-12-30 | 2030-12-28 |

## Terms of Each Agreement

### The cyber defense service provider

- **Information:** Security telemetry, incident reports, threat indicators and directives, and analysts' remote desktop sessions.
- **Impact level:** High confidentiality, High integrity, Moderate availability, IL5.
- **Interfaces:** TLS from the security monitoring segment to the CSSP's published addresses, and CAC sign-in through the VDI brokers to the CSSP host pool.
- **KESTREL's controls:** Data center hub egress inspection, recorded VDI sessions, read-only monitoring roles, and Security Team vetting of indicators before use.
- **The other party's controls:** CSSP certification under DoDI 8530.01, its own monitoring of the feed, and handling of KESTREL's telemetry under its CUI program.
- **Responsibilities:** The CSSP detects and directs response, and KESTREL operates and contains. The containment playbooks name who acts.
- **Onward exchanges:** The CSSP reports incidents to JFHQ-DODIN and USCYBERCOM, carrying only what the report needs.
- **Compromise notification:** Each side tells the other of a compromise affecting the exchange within one hour.
- **Signatories:** Dana Whitfield, Col. Adrienne Kovac (Notional), CSSP director.

### The enterprise cross domain service provider, with the IL6 enclave's AO

- **Information:** Baselines of applications, models, and reference data going up, and released analyst reports and model corrections coming down.
- **Impact level:** High confidentiality, High integrity, Moderate availability, IL5 on KESTREL's side and IL6 on the high side.
- **Interfaces:** TLS sessions the cross domain transfer gateway opens to the enterprise cross domain solution, in both directions.
- **KESTREL's controls:** Cloud hub egress inspection, signed baselines, and delivery of released items only to each team's feedback endpoint.
- **The other party's controls:** The cross domain solution's accreditation and its NCDSMO Baseline List entry, its filters, and release review on the high side.
- **Responsibilities:** KESTREL signs what it sends up. The provider and the IL6 enclave's reviewers decide what comes down.
- **Onward exchanges:** Baselines reach the IL6 enclave's analysts. Nothing KESTREL sends leaves the enclave without the enclave AO's release.
- **Compromise notification:** Each party tells the others of a compromise or a filter failure within one hour, and transfers stop until the AOs agree to resume.
- **Signatories:** Dana Whitfield, Harlan Voss (Notional), cross domain service manager, the IL6 enclave's AO.

### Partner Nation A (Notional)

- **Information:** Releasable mission reports and imagery through the partner API.
- **Impact level:** High confidentiality, High integrity, Moderate availability, released at the level each release marks.
- **Interfaces:** The partner API in Mission Team 2 Prod, reached through the edge with a partner PKI certificate.
- **KESTREL's controls:** Foreign disclosure review of each release, person-detection sanitizing, rights protection on files, and certificate sign-in through the edge.
- **The other party's controls:** The partner's national PKI, its accredited receiving system, and handling under its national release rules.
- **Responsibilities:** KESTREL decides what is released. The partner protects what it receives and keeps it within the release's terms.
- **Onward exchanges:** The partner may share releases only within its own national systems, as each release's markings allow.
- **Compromise notification:** Each side tells the other of a compromise affecting released data within 24 hours.
- **Signatories:** Dana Whitfield, Partner Nation A's designated official (Notional).
- **Until it is signed:** The partner's root certificate stays out of the edge's trust store, so no one from Partner Nation A can sign in, until the MOA is signed.

### Partner Nation B (Notional)

- **Information:** Releasable mission reports and imagery through the partner API.
- **Impact level:** High confidentiality, High integrity, Moderate availability, released at the level each release marks.
- **Interfaces:** The partner API in Mission Team 2 Prod, reached through the edge with a partner PKI certificate.
- **KESTREL's controls:** Foreign disclosure review of each release, person-detection sanitizing, rights protection on files, and certificate sign-in through the edge.
- **The other party's controls:** The partner's national PKI, its accredited receiving system, and handling under its national release rules.
- **Responsibilities:** KESTREL decides what is released. The partner protects what it receives and keeps it within the release's terms.
- **Onward exchanges:** The partner may share releases only within its own national systems, as each release's markings allow.
- **Compromise notification:** Each side tells the other of a compromise affecting released data within 24 hours.
- **Signatories:** Dana Whitfield, Partner Nation B's designated official (Notional).
- **Until it is signed:** The partner's root certificate stays out of the edge's trust store, so no one from Partner Nation B can sign in, until the MOA is signed.

### The performer

- **Information:** Source code, CI results, remote desktop sessions, tickets, and documentation.
- **Impact level:** High confidentiality, High integrity, Moderate availability, IL5.
- **Interfaces:** The identity-aware access proxy and the VDI brokers in the DMZ, reached from the performer's laptops.
- **KESTREL's controls:** CAC sign-in with device posture, protected branches with second-person review, display-only VDI with smart card redirection, and recorded administrative sessions.
- **The other party's controls:** CMMC Level 2 on the laptops, the performer's endpoint protection, and its rules for source code held on them.
- **Responsibilities:** The performer keeps its laptops compliant and reports loss. KESTREL decides what each session may reach.
- **Onward exchanges:** Source code may stay on the performer's laptops under the agreement's terms, and goes nowhere else.
- **Compromise notification:** The performer reports a lost laptop or a compromise within one hour, and KESTREL revokes the device at once.
- **Signatories:** Dana Whitfield, Elaine Brandt (Notional), performer program manager.

### The parent organization's enterprise network and managed devices

- **Information:** Pipeline and release approvals, Certification to Field evidence, backlogs, tickets, and documentation.
- **Impact level:** High confidentiality, High integrity, Moderate availability, IL5.
- **Interfaces:** The identity-aware access proxy in the DMZ, reached from the parent organization's managed devices.
- **KESTREL's controls:** CAC sign-in with device posture, and per-application access through the proxy.
- **The other party's controls:** The parent organization's device management, endpoint protection, and its attestation of device compliance.
- **Responsibilities:** The parent organization keeps its devices compliant and attests to it. KESTREL decides what each session may reach.
- **Onward exchanges:** Nothing KESTREL serves is stored on the managed devices beyond what the browser caches.
- **Compromise notification:** Each side tells the other of a compromise affecting the devices or the proxy within one hour.
- **Signatories:** Dana Whitfield, Graham Osei (Notional), parent organization CIO.

### DoD PKI and the External Certificate Authorities

- **Information:** Certificate status checks and revocation lists.
- **Impact level:** Low confidentiality, High integrity, Moderate availability.
- **Interfaces:** OCSP and CRL downloads from DISA's published endpoints.
- **KESTREL's controls:** Revocation checking on every certificate sign-in, and trust anchors limited to those named in the agreement.
- **The other party's controls:** DoD PKI's authorization to operate, and the External Certificate Authorities' cross-certification.
- **Responsibilities:** The PKI issues and revokes. KESTREL checks status on every use and fails closed.
- **Onward exchanges:** None. KESTREL only queries status.
- **Compromise notification:** DoD PKI announces a compromised authority through its normal notices, and KESTREL removes the anchor the same day.
- **Signatories:** Dana Whitfield, DoD PKI program office (Notional).

### The DNS threat feed vendor

- **Information:** Lists of malicious domains.
- **Impact level:** Low confidentiality, Moderate integrity, Low availability.
- **Interfaces:** TLS downloads by the resolvers on both sides from the vendor's published addresses.
- **KESTREL's controls:** Egress limited to the vendor's addresses, and integrity checking of each feed before the resolvers load it.
- **The other party's controls:** The vendor's signing of each feed and its own service security.
- **Responsibilities:** The vendor publishes the feed. KESTREL decides what to block.
- **Onward exchanges:** None. Nothing leaves KESTREL but the download request.
- **Compromise notification:** The vendor tells KESTREL of a compromised or bad feed within four hours.
- **Signatories:** Dana Whitfield, the vendor's contracts officer (Notional).

### The paging service

- **Information:** Pages carrying only an incident ID and severity.
- **Impact level:** Low confidentiality, Moderate integrity, Moderate availability.
- **Interfaces:** TLS calls from the security monitoring platform to the service's published API addresses.
- **KESTREL's controls:** Pages limited to an incident ID and severity, and egress limited to the service's addresses.
- **The other party's controls:** The service's own security program and delivery to registered on-call devices.
- **Responsibilities:** KESTREL decides what is paged. The service delivers it.
- **Onward exchanges:** The service delivers each page only to KESTREL's registered on-call staff.
- **Compromise notification:** The service tells KESTREL of a compromise or an outage within four hours.
- **Signatories:** Dana Whitfield, the service's account manager (Notional).

## Parties With No Interconnection Agreement

| Party | Flows | Why |
|---|---|---|
| The IL5 cloud provider, Microsoft 365 DoD, and the Boundary Cloud Access Point | F7, F14, F15, F17, F29, F37, F38, F40, F44 | Provider authorizations, held in the provider authorization register under GV-5.12. Their part of these flows is carriage or a service KESTREL inherits. |
| Public package indexes, image sources, and advisory feeds | F30 | The mirror and Dependency-Track only pull from them, and nothing leaves KESTREL but the request. |
| The DoD time service | F29 | A DoD enterprise service relied on by issuance, in the provider authorization register. |
| Equipment and payload vendors | F37 | Support agreements under Access Process for Third-Party Support, ID-4.7. |
| The government source of prior collection | F28 | A media transfer the AO admits, with a provenance record. There is no system connection. |
| The penetration testing provider | None | A contract and rules of engagement for each test. |
| The parent organization's facility | None | A facility agreement for the alternate site. It carries no exchange of information. |
