> **Notional system.** KESTREL is fictional. This page stands in for a governing plan in KESTREL's self-hosted Confluence. Its names, thresholds, and decisions are invented to show a completed Key Management Plan.

# KESTREL Key Management Plan (KMP)

This plan governs the algorithms, keys, certificates, and vaults that protect KESTREL's data. The Data Management Plan (DMP) says what each class of data needs, and this plan says how the cryptography delivers it. It carries out the design decisions in the [Data section of the SADD](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/07-data.md) and names the products that enforce them. The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/07-data.md) is the record of each product selection, and a substitution there revises this plan.

**NIST Control Mapping:** SC-1 (partial), held through DA-3.13.

> **CNSA 2.0 transition.** This plan is approved in Phase 1. NSA's advisory PP-26-4956 moved the cryptographic inventory into Phase 1, and Section 1 now carries the dated transition plan built from it in Phase 2.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| KMP Version | 1.12.3 |
| Date | 2030-08-12 |
| Prepared By | The Platform Team's Tier 0 administrators, with Fleet Operations for the datalink key procedures, reviewed by the Security Team |
| Approved By | Configuration Control Board, chaired by the chief engineer |
| Source SADD Version | 1.0 |
| Source SIP Version | 1.2 |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-25 | KESTREL Tier 0 administrators | Initial draft for Configuration Control Board review |
| 0.2 | 2027-02-15 | KESTREL Tier 0 administrators | Linked the module inventory and stated how the algorithm baseline is enforced |
| 0.3 | 2027-04-14 | KESTREL Tier 0 administrators | Added the vault infrastructure built in every spoke, and the yearly review of the tier selection |
| 0.4 | 2027-05-05 | KESTREL Tier 0 administrators | Added the HSM security world, key attestation, and HSM audit forwarding to Section 3 |
| 0.5 | 2027-06-09 | KESTREL Tier 0 administrators | Added the authorities by purpose and the profiles held as code to Section 4 |
| 0.6 | 2027-09-15 | KESTREL Tier 0 administrators | Added the recovery vaults to Section 2, and the daily key job, key exchange keys, and key register to Section 3 |
| 0.7 | 2027-09-29 | KESTREL Tier 0 administrators | Added encryption at rest to Section 2, and extended customer-managed keys to dev/test data |
| 0.8 | 2027-11-03 | KESTREL Tier 0 administrators, with the PMO ISSE | Added the cryptographic inventory, NSA advisory PP-26-4956's immediate actions, and the crypto-agility requirements to Section 1 |
| 0.9 | 2027-11-08 | KESTREL Tier 0 administrators, with the Platform Team | Added image signing, its trust at admission, and signing key compromise to Section 3 |
| 0.10 | 2027-12-03 | KESTREL Tier 0 administrators, with the Platform Team | Added automated renewal and binding, and the daily check of presented certificates, to Section 4 |
| 0.11 | 2027-12-06 | KESTREL Tier 0 administrators, with the Platform Team | Added mesh mutual TLS, plain HTTP denial, the plaintext detection, the TLS baseline check, and a review trigger to Section 1 |
| 0.12 | 2028-01-14 | KESTREL Tier 0 administrators, with the Platform Team | Added the evidence repository's key, and recorded the security workspace's Microsoft-managed keys as an open item, in Section 2 |
| 0.13 | 2028-01-30 | KESTREL Tier 0 administrators, with the Platform Team | Linked each cryptographic inventory entry to its module in Section 1, for SABER v2.0's change to DA-3.1.1 and DA-3.2.1 |
| 0.14 | 2028-02-01 | KESTREL Tier 0 administrators, with the Platform Team | Fixed each vault's endpoint address and limited it to the vault's own users in Section 2, added the daily network verification, and corrected Section 5's administrative path to the PAWs, for DA-3.11 |
| 1.0 | 2028-03-01 | KESTREL Tier 0 administrators, with Fleet Operations and the Security Team | Approved by the Configuration Control Board. Added deletion recovery to Section 2, and certificate monitoring, the revocation runbook, and SHA-384 signing to Section 4. Added the separation register, key access monitoring, and vault threat monitoring to Section 5. Added the backup key manager to Section 2, and a key pair per Veeam job to Section 3, rotated yearly and kept as long as its copies. For DA-3.6, DA-3.9, DA-3.12, DA-3.13, RC-2.2.1, and RC-2.2.2 |
| 1.1 | 2028-03-27 | KESTREL Tier 0 administrators, with the PMO ISSE | Published the key ownership mapping as data and added each tier's availability, rotation, recovery, and separation requirements and the services where a customer-managed key does not fit, to Section 2. Recorded SSH's CNSA 1.0 crypto policy in Section 1. For DA-2.3.2, DA-2.5.1, and DA-2.5.2 |
| 1.2 | 2028-05-12 | KESTREL Tier 0 administrators, with the PMO ISSE | Added the service account authentication profile to Section 4 |
| 1.3 | 2028-06-30 | KESTREL Tier 0 administrators, with the PMO ISSE | Added Section 6, Remote Access Credentials |
| 1.4 | 2028-07-18 | KESTREL Tier 0 administrators, with the PMO ISSE | The first annual review. Added the non-compliant cryptography scan to Section 1, pointed Section 3 to the escrow register and runbook, and added the certificate inventory and dashboard to Section 4. Corrected stale counts and traces |
| 1.5 | 2028-08-05 | KESTREL Tier 0 administrators, with the PMO ISSE | Added Always Encrypted and the confidential computing evaluation to Section 2, and the hub decryption authorities to Section 4 |
| 1.6 | 2028-08-24 | KESTREL Tier 0 administrators, with the PMO ISSE | Added model artifact signing to Section 3 |
| 1.7 | 2028-11-06 | KESTREL Tier 0 administrators, with the PMO ISSE | Dated the CNSA 2.0 transition with waves and milestones in Section 1, and added weak cryptography detection |
| 1.8 | 2028-11-24 | KESTREL Tier 0 administrators, with the PMO ISSE | Added the zone keys and the rights management key limit to Section 2, and datalink keys to Section 3 |
| 1.9 | 2028-11-24 | KESTREL Tier 0 administrators, with the PMO ISSE | Re-dated the open module findings in Section 1 to 2028-12-08, with POAM-2028-003's rebaseline under GOV-2028-013 |
| 1.10 | 2028-12-13 | KESTREL Tier 0 administrators, with the PMO ISSE | Added the onboard model keys to Section 3. Recorded in Section 1 that five uses still name no module and are replaced or reconfigured by 2028-12-22, with POAM-2028-003, after Splunk and Entrust named theirs |
| 1.11 | 2028-12-31 | KESTREL Tier 0 administrators, with the PMO ISSE | Re-dated the replacement of the five uses with no named module in Section 1 to 2029-02-15, with POAM-2028-003's rebaseline under GOV-2028-018 |
| 1.12 | 2029-10-31 | KESTREL Tier 0 administrators, with the PMO ISSE | Updated the CNSA 2.0 transition milestones in Section 1 |
| 1.12.1 | 2030-06-11 | KESTREL Tier 0 administrators, with the PMO ISSE | Correction under CCB-2027-204. The board approved version 1.12 of 2029-10-31 after the fact, with its CNSA 2.0 transition milestones and no change to the text |
| 1.12.2 | 2030-07-28 | KESTREL Tier 0 administrators, with the PMO ISSE | Section 1 states that the SSH client keeps the FIPS policy's lists, and PQC-2 moves to 2030-12-31 after the missed-milestone review of 2030-07-02, under CCB-2027-208 |
| 1.12.3 | 2030-08-12 | KESTREL Tier 0 administrators, with the ISSM | Recorded the board's choice of a dedicated cluster under a `security-workspace` key in Section 2, answering ASR-2030-03-F03, under CCB-2027-211 |

---

## Purpose and Scope

This KMP covers every key, certificate, and secret KESTREL generates, holds, or trusts. That includes the cloud's Key Vaults, the nShield HSMs, the program PKI, and the datalink crypto modules in the aircraft and stations. It also covers the trust KESTREL places in DoD PKI and External Certificate Authorities. CCSD row 13, the command link and root signing key material, is KESTREL's only High confidentiality information type. Most of this plan's strictest rules exist to protect it.

KESTREL protects no classified information. NSA-approved Type 1 cryptography sits on the IL6 side, owned by the enclave and the cross domain service provider. This plan therefore names no Type 1 or CSfC use.

---

## 1. TLS and Algorithm Baselines

*Traces to DA-2.2.1 to DA-2.2.3, DA-3.1.1, DA-3.1.2, and DA-3.2.1 to DA-3.2.3.*

**Modules.** KESTREL uses only FIPS 140-3 validated modules. The nShield HSMs, Key Vault Premium's HSM-backed keys, and the datalink crypto modules must be validated at Level 3. The module inventory, in the repository's [`infra/crypto/fips-modules.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/fips-modules.yaml), lists every module KESTREL relies on, with its required level, the systems that depend on it, and the operating state that keeps it inside its validation. Each module's CMVP certificate number and validated version are recorded there when it is procured, and rechecked whenever its validation status changes. Each entry in the cryptographic inventory names the module it runs on, so the two files together record which algorithms each system uses through which module. Five uses run on a module the repository does not yet record, and each is an open finding of the estate scan below. Under GOV-2028-013, each is treated as having no validated module, and under GOV-2028-018 each is replaced or reconfigured by 2029-02-15.

**Algorithms.** KESTREL is a national security system, so it uses the CNSA algorithms CNSSP 15 requires.

| Use | Approved | Notes |
|---|---|---|
| Data at rest | AES-256 | GCM or XTS mode, as the storage service supports |
| Data in transit | TLS, with the suites below | Inside IPsec tunnels in FIPS-CC mode on the circuits |
| Key establishment | ECDH on P-384, or RSA-3072 or larger | ML-KEM-1024 as products support it |
| Digital signatures | ECDSA on P-384, or RSA-3072 or larger | ML-DSA-87, LMS, or XMSS as products support them |
| Hashing | SHA-384 or SHA-512 | |
| Customer-managed and imported keys | RSA-3072 or larger, or P-384 | Generated in the nShield HSMs |

**TLS.** Every service KESTREL terminates accepts only TLS 1.2 or later, and prefers TLS 1.3. That covers Application Gateway, the Istio mesh, and the Palo Alto firewalls.

| Version | Permitted suites |
|---|---|
| TLS 1.3 | TLS_AES_256_GCM_SHA384 |
| TLS 1.2 | TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384 and TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384 |

Key exchange uses P-384, and certificates sign with ECDSA on P-384 or RSA-3072 or larger. Service-to-service connections use mutual TLS with program PKI certificates. User-facing edge services present DoD PKI server certificates. Corelight flags plaintext attempts on premises, and the firewalls block and log them.

**Mesh and gateways.** Each AKS cluster runs the Istio add-on, and every workload namespace joins the mesh with a policy that requires STRICT mutual TLS on every port. Platform Prod's mesh signs workload certificates under an intermediate from the program PKI, held in Key Vault. The other clusters use the add-on's own authority until each has its own intermediate. Each internal Istio gateway takes TLS 1.2 or later with the two TLS 1.2 suites above. Application Gateway checks each backend's certificate against the program root, which it reads from Key Vault.

Two services fall short of this table, and the cryptographic inventory records both. Application Gateway always offers TLS_AES_128_GCM_SHA256 under TLS 1.3, and the provider does not let KESTREL remove it or choose the key exchange groups. The partner API stays at TLS 1.2 with the CNSA suites until each partner confirms TLS 1.3. Every other edge application takes TLS 1.3 only. Splunk's listeners accept only the two TLS 1.2 suites above, on P-384.

**SSH and RDP.** Every RHEL 9 server runs the STIG's FIPS crypto policy narrowed by a KESTREL module, as `FIPS:KESTREL-CNSA`. The SSH server therefore offers only AES-256 in GCM or CTR mode, SHA-512 MACs, ECDH on P-384 or the 4096-bit and 8192-bit Diffie-Hellman groups, and a P-384 host key. The SSH client keeps the FIPS policy's own cipher and MAC lists, which RHEL-09-255064 and RHEL-09-255070 require, so a session between KESTREL hosts still negotiates the server's narrower lists. Those lists are narrower than the ones RHEL-09-255065 and RHEL-09-255075 compare against, so the STIG tailoring records three deviations, and the [`remote_access_hardening`](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/remote_access_hardening) role verifies the generated lists on every run. SSH takes keys only, never passwords. Windows servers accept RDP only with Network Level Authentication over TLS, under a certificate from the `KESTRELWorkloadTLS` profile. Schannel's default suites still include AES-128 and P-256, which the cryptographic inventory records as mitigation M12 until the suite and curve order policies are set.

**Enforcement.** The cryptographic baseline initiative in Azure Policy denies storage that accepts plain HTTP, storage and SQL below TLS 1.2, and Key Vault keys below RSA-3072 or on any curve but P-384. Conftest checks each OpenTofu plan against the same rules before it applies.

**Checking the baseline.** A check in the Validate infrastructure workflow compares every TLS setting in the repository with the tables above. It covers the edge, Splunk, the Istio gateways, the storage, SQL, and Event Hub minimums, and the mesh baseline. A Splunk detection flags any connection Corelight sees to a KESTREL service over HTTP, LDAP without TLS, or another plaintext protocol. This section is reviewed whenever the approved algorithm baseline changes, as well as each year, and the check and detection change with it.

**Provider endpoints.** A provider-managed endpoint presents the provider's certificates under its own minimum TLS setting. Azure Policy enforces TLS 1.2 as that minimum. Where a provider's suites fall outside the table, the cryptographic inventory records them, and the ISSM tracks them as a known exception.

**Finding what slips past.** *Traces to DA-3.1.3.* An estate scan compares what each service, endpoint, certificate, key store, and module actually uses with the tables above. Five sources feed it. ACAS's TLS, SSH, and certificate plugins cover every host it reaches, alongside Keyfactor's weekly discovery and the key job's daily read of every vault. The weak-cryptography detections on the wire and each inventory entry's module survey complete it. A [scan script](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/noncompliance.py) reads the baseline from this section's tables, so the scan and the plan cannot differ, and names the rule each use breaks. Every use outside the baseline becomes a finding in [`infra/crypto/noncompliance.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/noncompliance.yaml), with one of two dispositions:

1. **Remediate.** The owner brings the use into the baseline within 30 days for a High finding, 90 days for a Moderate one, and 180 days for a Low one. High means internet-facing or mission-critical and below CNSA 1.0.
2. **Mitigation.** A use that cannot be fixed yet, because a provider or supplier controls it, joins the cryptographic inventory's mitigations below, each with its own review date.

A check in the Validate infrastructure workflow fails on an open remediation past its due date, a mitigation that names another entry, and an unidentified module with no finding. The first scan, in July 2028, raised twelve findings. Seven ask an owner to record the module and FIPS mode a product runs, and one extends the KESTREL-CNSA crypto policy from SSH to TLS on RHEL. The other four are uses the inventory already carries as mitigations M1, M10, M11, and M12.

**Exceptions.** A service that cannot meet this baseline and is not a mitigation needs an exception under the exception process (`GV-2.2`). The exception names the service, the gap, the compensating measure, and an end date.

**CNSA 2.0 transition.** *Traces to DA-3.2.2.* The cryptographic inventory records every use of quantum-vulnerable public-key cryptography, and the [transition plan](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/transition.yaml) in `infra/crypto/transition.yaml` dates each one. The plan gives every use its CNSA 2.0 equipment category, a target date no later than that category's deadline, and the provider item or supplier that gates it. The transition runs in five waves, each starting no earlier than the one before:

| Wave | Covers | Starts | Category deadlines that bind it |
|---|---|---|---|
| 1 | Code signing and firmware signing: the Key Vault release and dev/test keys, the fleet key, and the pipeline template key | 2029-01-01 | Signing, exclusively CNSA 2.0 by 2030 |
| 2 | The program PKI's root and issuing authorities, then the certificates and wrapping keys under them, and the CAC as DoD PKI allows | 2029-04-01 | Niche equipment and custom applications, by 2033 |
| 3 | The datalinks, gated by the datalink crypto modules' manufacturer | 2029-07-01 | Niche equipment, by 2033 |
| 4 | Network equipment: the IPsec tunnels, TLS inspection, the syslog senders, and DNSSEC | 2029-07-01 | Networking equipment, by 2030 |
| 5 | TLS on KESTREL's own services and SSH and RDP, then provider endpoints as the provider supports them | 2029-10-01 | Web and cloud services and operating systems, by 2033 |

The category deadlines are NSA's CNSA 2.0 timeline, which the PMO ISSE confirms against NSA's October 2026 FAQ at the plan's first review. Within a wave, a use that protects data needing years of confidentiality moves before one that does not, since recorded traffic can be decrypted later. Most steps wait on a supplier, so each supplier that gates a step answers the post-quantum readiness questions in the SCRM Plan first. Where a product offers hybrid key exchange before pure ML-KEM-1024, the step uses it as a bridge, and plans for the larger certificates and handshakes it brings. Symmetric and hashing upgrades run on a separate track, so the move from AES-128 and SHA-1 to AES-256 and SHA-384 does not wait for any public-key step. The plan has four milestones:

| Milestone | By | What it means |
|---|---|---|
| PQC-1 | 2029-03-31 | Every supplier gating a step has answered the readiness questions |
| PQC-2 | 2030-12-31 | Every software and firmware signing key has moved, by the 2030 deadline |
| PQC-3 | 2030-12-31 | The ML-DSA-87 root and issuing authorities are in service, and the network equipment uses CNSA 2.0 exclusively |
| PQC-4 | 2033-12-31 | Every use uses CNSA 2.0 exclusively, or is isolated and carried as a mitigation with an AO waiver |

A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/check_transition.py) in the Validate infrastructure workflow fails when an inventory entry has no step, or a target falls after its deadline. It also fails when a gate names no known provider item or supplier, or a milestone or mitigation review passes on the clock. A missed milestone revises this section. The 2029 review moved PQC-2 from 2029-12-31 to 2030-06-30, since Key Vault offers no CNSA 2.0 signing key and the aircraft's LMS verifiers have not arrived. The missed-milestone review on 2030-07-02 moved it again to 2030-12-31, the deadline itself, for the same two reasons. The PMO ISSE reviews the plan each year with the inventory, next by 2030-11-03.

Every contract signed from 2027-01-01 requires CNSA 2.0 support, or an NSA-approved exception or AO waiver.

**Cryptographic inventory.** The [cryptographic inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/inventory.yaml) records each place KESTREL uses public-key cryptography. For each one it gives the protocol, product, owner, and algorithms, and where it stands against CNSA 1.0 and 2.0. It also flags what is long-lived, mission critical, internet facing, or widely depended on, and names the path to CNSA 2.0. A use that cannot yet meet CNSA 1.0, or whose algorithms are not yet recorded, has a mitigation with its criticality, path, and review date. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/check_inventory.py) confirms the inventory matches what the repository builds. The Platform Team reviews the whole inventory each year.

**Immediate actions.** NSA's advisory PP-26-4956, of December 2026, sets six interim actions ahead of the full transition. KESTREL has taken each one:

| Advisory action | What KESTREL does |
|---|---|
| 1. Inventory where cryptography is used | The cryptographic inventory above |
| 2. Move TLS services to TLS 1.3 with approved profiles | The edge takes TLS 1.3 except the partner API, and Splunk's listeners take only CNSA suites on P-384 |
| 3. Stand up PQC certificate authorities and roots of trust | The root is RSA-4096 and the issuing authorities RSA-3072, within the advisory's base sizes. A post-quantum root waits on AD CS and the nShield HSMs supporting ML-DSA-87 |
| 4. Replace or reconfigure certificates, PKI, and code signing | Each certificate and signing key has an owner, and each signing key's move to ML-DSA-87 or LMS is recorded with the 2030 deadline |
| 5. Update software and firmware to enable post-quantum algorithms | Each entry names its update path, and vendors answer the post-quantum readiness questions in the SCRM Plan |
| 6. Triage what cannot be upgraded, and detect weak cryptography live | The inventory's mitigations, and Splunk detections that flag TLS and SSH sessions below the CNSA baseline on the wire and at the edge, fed back weekly as below |

**Weak cryptography detection.** *Traces to DA-3.2.4.* Four Splunk detections flag sessions below the baseline in this section's tables. Three read the Corelight sensors' TLS, SSH, and connection records, and one reads Application Gateway's access log, which records the version and suite each edge client negotiated. Each week the Security Team exports the hits and runs a [triage script](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/weak_crypto.py), which turns each hit into an estate scan observation. A hit sorts into one of three results:

1. **Check.** An open finding names the host, and its mitigation still describes what the wire shows, which confirms the mitigation.
2. **Drift.** A finding names the host, but its mitigation no longer describes the algorithm seen, so the owner reviews the mitigation.
3. **New.** No finding covers the hit, so it becomes a finding in the non-compliance register, and a new inventory entry where no entry holds the system.

The detections also watch systems the inventory has not yet reached, which is where a new entry most often comes from.

**Crypto-agility requirements.** Every design keeps its algorithms changeable without redesign:

1. Each algorithm choice is a setting held in one place in the repository, such as the certificate profiles, the key register, the circuit profile, or the Splunk platform file. A change is one merge request.
2. Keys and certificates are rotated by automation, so a new algorithm reaches every holder on its next rotation.
3. Each new design and contract states how it will support ML-KEM-1024 and ML-DSA-87 or LMS, using the vendor readiness questions.
4. A new cryptographic use enters the inventory before it ships, and the inventory's check rejects one claimed as CNSA that the repository's settings contradict.
5. Hybrid key exchange, where a product offers it before pure ML-KEM, follows IETF RFC 10024, as the advisory references.

---

## 2. Key Ownership and Vault Infrastructure

*Traces to DA-2.4.1 to DA-2.4.3, DA-2.5.1, DA-2.5.2, DA-3.3.1, DA-3.3.2, DA-3.11.1, DA-3.11.2, DA-3.12.1, and RC-2.2.1.*

**Key ownership.** KESTREL owns and controls the keys for every store holding mission data, models, or backups. Each class of data is assigned a key ownership tier by its label, the CCSD row Data Discovery, Labeling, and Classification (`DA-1.1`) writes, never by the system that holds it. The mapping is published once, as data, in [`infra/crypto/keys/ownership.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/ownership.yaml). The key register, the encryption at rest initiative, and the encryption compliance comparison all read it, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/check_ownership.py) in the Validate infrastructure workflow holds this table to it.

| Data | CCSD rows | Tier | Key ownership |
|---|---|---|---|
| Mission data, models, and lineage | 1 to 8 | `customer-managed` | Customer-managed, imported from the nShield HSMs |
| Code, releases, and configuration | 9 to 11 | `customer-managed` | Customer-managed, imported from the nShield HSMs |
| Credentials and security configuration | 12 | `customer-managed` | Customer-managed, in each spoke's Key Vault |
| Command link and root signing key material | 13 | `hsm-only` | Held only in the nShield HSMs and the datalink crypto modules, never in the cloud |
| Telemetry, identity, maintenance, and service desk records | 14 to 16 and 18 | `customer-managed` | Customer-managed, imported from the nShield HSMs |
| Backup and archive copies | 17 | `backup-escrowed` | Customer-managed, with each backup set's key escrowed under Section 3 |
| Synthetic or sanitized dev/test data | synthetic | `customer-managed` | Customer-managed, imported from the nShield HSMs, since the encryption at rest initiative applies in every spoke |

**What each tier requires.** Each tier carries four requirements, set when KESTREL chose customer-managed keys (`DA-2.5.1`). Specifically, a key must stay available for recovery, rotate on a fixed cadence, survive a deletion, and keep its administration apart from its use.

| Tier | Availability | Rotation | Recovery | Separation of duties |
|---|---|---|---|---|
| `customer-managed` | The same key in the spoke's vault and its recovery vault in US Gov Arizona | Every 365 days, with 30 days' notice | 90-day soft delete with purge protection, and the original in the security world | The Key Vault roles in Section 5 |
| `hsm-only` | The HSM pair, with the standby HSM at the alternate site | As Section 3 sets for each key | Security world backups to the standby HSM as wrapped blobs over F19 | The nShield card quorums in Section 5 |
| `backup-escrowed` | A KeyControl node at each site, either of which decrypts every copy | Every 365 days | Each retired key decrypts for 400 days, and KeyControl's sealed backup sits at the alternate site | The nShield card quorums in Section 5 |
| `platform-managed` | The provider's | The provider's | The provider's | Inherited |

The SADD allows the `platform-managed` tier only for synthetic or sanitized dev/test data, and never in ML Dev/Test. KESTREL assigns it to no class and no spoke today, so the encryption compliance comparison reports every platform-keyed resource. On one hand, customer-managed keys remove the provider's ability to decrypt KESTREL's data. On the other hand, they add an availability dependency on the vaults, which the recovery vaults and the daily key job carry. KESTREL accepts that dependency everywhere, because a second key regime for dev/test would cost more to run than it saves.

**Where a customer-managed key does not fit.** Before writing the requirement, the Platform Team identified each service where a customer-managed key is unavailable, costly, or unnecessary, so the requirement creates no standing exception. The ownership file records each one, and every exemption in the key register must appear there.

| Service | Constraint | Decision |
|---|---|---|
| Security workspace | A customer-managed key needs a dedicated cluster, billed at 100 GB a day or more | A dedicated cluster under a `security-workspace` key, decided in CCB-2027-211, to be linked by 2030-10-31 |
| Application Gateway, API Management | Hold only configuration, the edge certificate, and API definitions | No key needed |
| Spoke vaults | Are the key store itself | No key needed |
| Entra ID and Defender for Cloud | The provider holds identity and posture data under its own keys | Inherited. Their logs reach KESTREL's own stores, which take customer-managed keys |
| Azure OpenAI abuse monitoring | Microsoft stores prompts for review under its own keys unless it approves modified abuse monitoring | KESTREL applies for the approval, and DI-3.4.1 files it as the deployment baseline's evidence |
| Rights Management behind the partner release labels | Double Key Encryption stops cross-cloud partners from opening a wrapped report, and BYOK availability in the DoD environment is unconfirmed | Inherited. The tenant key stays Microsoft-managed, and a wrapped report rests on its rights and expiry |
| The feedback endpoints' queues, from Phase 3 | Service Bus offers a customer-managed key only on its Premium tier | Designed on Premium, so the queues take a customer-managed key |

The Tier 0 administrators and the PMO ISSE review the mapping, the tier requirements, and these limits each year, and whenever a new class of data or a new managed service arrives. A change is a merge request to the ownership file, which the check holds to this section before it merges.

A customer-managed key must be available in the second IL5 region, so recovery never waits on it. Each spoke therefore has a recovery vault in US Gov Arizona holding the same keys, reached only through the recovery key network there. Key Vault's own replication goes only to its paired region, on a best-effort basis and read-only after failover, so KESTREL does not rely on it. Key administration is separate from key use, as Section 5 sets out.

**Encryption at rest.** Every store encrypts by default, under the key the table above assigns.

- In the cloud, the [encryption at rest initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-encryption-at-rest.json) at the KESTREL management group denies a virtual machine or node pool without encryption at the host. It also denies any disk, storage account, SQL server, AI Search service, AI services account, or container group without a customer-managed key. Machine Learning workspaces without one are reported. [Conftest rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/encryption.rego) stop the same gaps in each OpenTofu plan.
- Policy cannot tell whether a key is the right one. A [Resource Graph query](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/queries/encryption-at-rest.kql) reports each resource's key, and a [comparison](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/encryption_compliance.py) with the key register finds any resource under another spoke's key or another purpose's key. A wrong key is a finding just as missing encryption is.
- On premises, each KVM host keeps its guests' disks on one LUKS2 volume, AES-XTS with a 512-bit key, bound through Clevis to the host's TPM 2.0. The [`kvm_storage_encryption`](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/kvm_storage_encryption) role checks it. Guests therefore do not encrypt their own partitions, under the deviation from RHEL-09-231190 that decision CCB-2027-018 approved.
- Veeam encrypts each backup job under its own key pair in the backup key manager, rooted in the HSMs, as [`infra/backup/security.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/security.yaml) sets out. StorageGRID encrypts each data lake zone, and each team's prefix in the shared reports bucket, under its own AES-256 zone key, which the record's labels select (`DA-2.1.2`). Each zone key is generated in the nShield security world and escrowed with its backups. It is delivered once, at a key ceremony, sealed to each holding pipeline host's TPM 2.0 through Clevis, since those hosts hold no HSM client. Zone keys rotate every 365 days, and SSE-C has no rewrap, so rotation copies each object in place under the new key. The [label-to-encryption mapping](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/label-encryption.yaml) lists each key, its place, and its holders.

**Keeping data from administrators and the platform operator.** *Traces to DA-2.4.2.* Encryption at rest does not stop a database administrator, who reads every column through the engine. The analyst portal's database is administered by the Platform Team but owned by Mission Team 1, so its mission content columns are held under Always Encrypted. These are detection locations, analyst notes, and saved queries, which the [column register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/columns.yaml) names. Each uses randomized encryption under a column encryption key, wrapped by the `ae-portal` key in the Mission Team 1 Prod vault. Only the portal's workload identity may unwrap with that key, so the server's administrators manage it without reading those columns. The key rotates with every customer-managed key under Section 3.

Confidential computing would also keep data from the cloud operator while a workload processes it. The [confidential computing evaluation](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/confidential-computing.yaml) finds no workload that needs it today. The provider's IL5 personnel are screened, every workload runs on dedicated hosts, and every store sits under a key from the HSMs. A vendor or partner agreement, a direction from the government AO, a move off dedicated hosts, or a new kind of data reopens the evaluation. Any confidential deployment must then verify guest attestation before the workload receives a key, release keys only to approved images, and measure its performance cost first.

**The security workspace's key.** The Log Analytics workspace holds every cloud security log. A customer-managed key needs a dedicated cluster, which bills a commitment tier of at least 100 GB a day, held for 31 days before it can drop. The workspace takes about 185 GB a day of planned cloud volume, so the cluster adds little cost. The Configuration Control Board therefore chose a dedicated cluster under a `security-workspace` key in CCB-2027-211, on 2030-08-12, after the item had waited since 2028-01-14. The Tier 0 administrators confirm the cluster and its key in Azure Government, then build and link it by 2030-10-31. Data ingested before the link stays under Microsoft-managed keys until its retention ends. Until the link, the key register exempts only the private link scope in front of the workspace, which holds no data.


**Vault tiers.**

| Tier | Product | Holds | Why this tier |
|---|---|---|---|
| Cloud keys | Azure Key Vault Premium, one per spoke | Customer-managed keys, the pipeline's release and dev/test signing keys, and each spoke's secrets | HSM-backed keys validated at FIPS 140-3 Level 3, inside each spoke's own boundary |
| Root keys | nShield HSMs in the data center | The root certificate authority, the issuing authorities, the fleet signing key, and the datalink key material | FIPS 140-3 Level 3, under KESTREL's own security world |
| Standby | nShield HSM at the alternate site | Backups of the root keys and escrowed keys | Survives the loss of the data center |
| Backup keys | Entrust KeyControl Vault for KMIP, a node in each site's Tier 0 segment, rooted in the nShield security world | One key pair per Veeam backup job | Veeam needs a KMIP key manager, which the HSMs alone do not provide, and the security world keeps the keys under the same root |

Key Vault Premium's throughput covers KESTREL's peak, which is training runs unwrapping data keys. The Platform Team checks throttling in Splunk each quarter. The HSMs run as a pair in the data center, so one can fail without stopping signing or issuance. The tier selection is reviewed each year against the required validation level, throughput, and availability.

**Vault infrastructure.** Every spoke's vault is built by the same OpenTofu module, so no spoke has a key store of its own design. Each vault has the following properties:

- It is reached only through its private endpoint, with public network access off and its firewall denying everything else, trusted Azure services included.
- Its endpoint takes a fixed address the [rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml) records. The NSG of the subnet holding it admits that address only from the spoke's own workloads, the key import host over F42, and the PAWs over F50, ahead of any rule that could admit more.
- It authorizes through Entra ID roles rather than access policies, so the identity platform decides who may use it. Azure Policy denies a vault on access policies.
- It sends every operation to the security logging workspace, which forwards to Splunk.
- It has purge protection and 90-day soft delete on. Azure Policy denies a vault without purge protection or with a shorter retention.
- Its key administrator role is a custom role that manages keys and secrets but cannot read a secret's value or use a key. Tier 0 holds it only as an eligible assignment in PIM.
- Workloads are granted one key or one secret each, by name, and only key user roles.

The module is [`modules/key-vault`](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/modules/key-vault). Its tests, run in the Validate infrastructure workflow, check each of these properties and reject a weak or software key, an administrative role for a workload, and a grant to a whole vault.

**Deletion and recovery.** A deleted vault, key, secret, or certificate stays recoverable for 90 days, and no one can purge it in that time, the vault's owner included. Purge protection cannot be turned off once on, and the retention cannot be changed after a vault is created, so the module sets both at creation. Splunk raises a high finding on any deletion and a critical one on any purge attempt, so a deletion is found while it can still be undone. A Tier 0 administrator recovers a key, secret, or certificate with the key administrator role, after the usual PIM approval. A whole vault is recovered by re-applying its spoke's OpenTofu root, since the provider recovers a soft-deleted vault of the same name by default. The same apply recreates the vault's role assignments and diagnostic setting, which a recovery does not restore. Vault recovery is tested on a dev/test spoke before any spoke goes live.

**Network verification.** A [daily job](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-vault-network.yml) on the key import host checks every vault from inside KESTREL. Each vault's name must resolve through KESTREL's resolvers to its endpoint's fixed address. Its settings must still keep public access off, deny by default with no exemptions, and hold one approved private endpoint. Splunk raises a high finding for a failed result and a medium one when no result arrives for 26 hours. A [flow check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_flows.py) in the Validate infrastructure workflow keeps the NSG rules and the rule base to the same limits.

---

## 3. Key Lifecycle Management

*Traces to DA-3.5.1 to DA-3.5.4, AP-2.13.1 to AP-2.13.3, and RC-2.2.2.*

**Rotation.** Key Vault rotates the keys it generates on this cadence. Imported keys cannot rotate in place, so a [daily job](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/rotate-cmk.yml) on the key import host reads each key from both of its vaults. A key within 30 days of expiry gets a new version, generated in the HSMs and imported into both vaults. A key missing from either vault is imported there. Two vaults holding different material stop the job and page the Security Team, and the job never overwrites either one. A new etcd key version also needs a merge request, since each cluster's KMS setting names the version.

| Key | Rotates every | Notes |
|---|---|---|
| Customer-managed keys for rows 1 to 12 and 14 to 18 | 1 year | Re-imported from the HSMs |
| Pipeline release signing key | 1 year | The new version's public key joins the admission trust files before its first signature, and the old one stays until no running image depends on it |
| Pipeline dev/test signing key | 1 year | As the release signing key |
| Fleet signing key | 2 years | Aircraft take the new key's certificate in a maintenance window first |
| Datalink traffic keys | 30 days, on Fleet Operations' schedule | Superseded fleet-wide at once when an aircraft is lost |
| Datalink key-encryption keys | 1 year | Loaded by key loader in a maintenance window |
| Veeam backup job keys | 1 year, in KeyControl | A retired key stays able to decrypt for 400 days, longer than any copy's retention or lock, and is then destroyed |
| Root certificate authority | 20-year certificate, rekeyed at 10 years | Only in the nShield HSMs |
| Issuing authorities | 5-year certificate, rekeyed at 2.5 years | Only in the nShield HSMs |

**Backup keys.** Each Veeam backup job has its own key pair in KeyControl, named for the job, so one job's copies form one backup set wherever they are copied. Veeam encrypts each session's data with AES-256 under a new storage key and wraps that key with the job's public key. Only KeyControl holds the private key. A yearly rotation gives new restore points a new key pair. The retired key stays able to decrypt for 400 days, since the longest copy lives 372 days, so no rotation strands a copy. Cloud copies sit under the customer-managed keys in the key register, which Azure Storage rewraps on each new version, so an older version is never needed. The keys and their cadence are recorded in [`infra/backup/security.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/security.yaml), and a check in the Validate infrastructure workflow holds them to the backup policies and the key register.

**Image signing.** The pipeline's two signing keys are EC P-384 keys generated non-exportable in Key Vault's HSMs, release-signing in Platform Prod and devtest-signing in Platform Dev/Test. Cosign signs each image by digest through Key Vault, as the [signing template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/image-signing.gitlab-ci.yml) sets out, using the runner's workload identity, so no job holds a key. Only the protected release runner's identity may use the release key. Signatures are stored beside each image in Artifactory and never sent to the public Sigstore transparency log, which KESTREL cannot reach. Each cluster's admission trusts only the public halves, kept in [the trust files](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission).

**Signing key compromise.** A compromised signing key's public key is removed from the trust files first, so admission refuses every image it signed. Key Vault then creates a new key version, its public key joins the trust files, and the release pipeline re-signs every current release with it. Both keys move to ML-DSA-87 or LMS before 2030, as the cryptographic inventory in Section 1 records.

**Model artifact signing.** *Traces to AI-4.14.1.* KESTREL's trained models are signed with the devtest-signing key, the same key that signs dev/test images and training definitions, so no new key is created. The signing identity is runner-ml, the ML Team's pipeline identity on Platform Prod's runners, which holds Key Vault Crypto User on that one key and nothing broader. The sign job in the [training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) signs each model by digest as the training pipeline's last step, and binds the run ID, definition digest, environment hash, and snapshots in the signature's annotations. The key rotates with the image signing keys above. A new version's public key joins the trust files and the training register's public key before the old version is disabled. If the key or runner-ml is compromised, every model it signed is re-evaluated before use. The Security Team lists them from the registry by signature, and the ML Team re-signs only those whose run record, AI-BOM, and scan attestation still verify. Models that fail are withdrawn from serving through the IRP. Signed/Hashed Reference Models uses the same identity for experiment checkpoints, so one revocation covers both.

**Key hierarchy.** The nShield security world protects every key the HSMs hold. Root keys sign the issuing authorities. Key-encryption keys, generated in the HSMs, are imported into each spoke's Key Vault. Those keys wrap the data-encryption keys each storage service uses. A data-encryption key never wraps another key, and no key-encryption key ever leaves an HSM-backed tier in the clear.

**Bring your own key.** The nShield HSMs are KESTREL's only source of externally generated key material. Each vault holds a key exchange key, an RSA-HSM key that Key Vault generates with only the import operation. Entrust's BYOK tool wraps the HSM key under it, and Key Vault unwraps it only inside its own HSMs, as Azure's bring-your-own-key process requires. Keys meant for import carry the one permission that process needs, export under a wrapping key, and row 13 keys never carry it. KESTREL accepts no key generated by a vendor or by software.

**Key register.** The [register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/cmk-register.yaml) names every customer-managed key, its spoke, what it protects, and its owner, and these become the key's tags in Key Vault. Keys are separate by spoke and purpose. Each spoke's clusters have an etcd key and a disk key, and its data services share one data key. A key's loss or compromise therefore stays inside one spoke and one use. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/check.py) in the Validate infrastructure workflow ties the register to the clusters and managed services, and to the recovery vaults and the import path.

**Datalink keys.** *Traces to NE-2.8.1 and NE-2.8.2.* The datalinks use only symmetric keys, generated in the nShield HSMs under the datalink card set and filled into each crypto module by key loader. Each module's key-encryption key wraps its traffic keys with AES-256 key wrap. Every frame is protected with AES-256-GCM, and the [datalink register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/datalinks.yaml) records each link's replay rule. A new traffic key starts a new key epoch, and a module refuses any frame from an earlier one. Superseding a key therefore cuts off any station or aircraft still holding the old one. The links rely on no public-key algorithm, so the CNSA 2.0 transition does not reach their key establishment.

**Onboard model keys.** *Traces to AI-8.12.1.* Each aircraft's crypto module also holds a model key-encryption key, generated in the nShield HSMs under the datalink card set and filled by key loader under two-person integrity. Each certified model version gets its own content key, wrapped under that key-encryption key with AES-256 key wrap when the package is counter-signed. The module releases the content key only inside the aircraft's trusted execution environment, after the enclave's measurement matches the certification record. Tamper, a crash, or a zeroize command over the uplink destroys it, as the [onboard model register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/onboard-models.yaml) records.

**Row 13 keys.** Row 13 keys never exist in the clear outside an HSM, a datalink crypto module, or a key loader in transit. Loaders are accounted for in Assets and zeroized after each fill. Backups reach the alternate site's HSM over F19 only as security-world blobs, unusable outside an HSM. HSM administration needs two people, and every HSM operation is logged to Splunk.

*Traces to DA-3.4.1, DA-3.4.2, and DA-3.4.3.*

**HSM security world.** The nShield HSMs run one security world, declared in [`security-world.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/hsm/security-world.yaml) and created by the [HSM Security World Ceremony](HSM-Security-World-Ceremony) runbook. Its rules are:

- The world runs in FIPS 140-3 Level 3 mode, with audit logging on and remote administration off.
- The administrator card set needs two of its four cards, held by three Tier 0 administrators and the ISSM.
- Each row 13 key has its own operator card set, needing two of three cards and never left inserted. The issuing authorities are the one online exception, with a persistent set needing one of two cards.
- No one holds both an administrator card and an operator card, so administering keys stays apart from using them.

A check in the Validate infrastructure workflow tests the file against each rule, and a test proves that a world breaking any of them is rejected.

**Attestation.** Every key generated in the HSMs is checked with `nfkmverify` before first use. In its default mode, the check compares the key's original access rules with the key generation certificate the module issued when it made the key, and checks the soundness of the world. The result goes in the ceremony record. Key Vault keys must be HSM-backed types, and the vault module refuses any other.

**HSM audit.** Each client's hardserver sends the modules' audit records as UDP syslog, set in its `[auditlog_settings]`, and the [`hsm_audit`](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/hsm_audit) Ansible role forwards them to Splunk's `hsm` index. Splunk alerts when an HSM client host sends no audit records for an hour. UDP gives no delivery guarantee, so the nShield Audit Log Service also keeps each module's signed logs in a local database on the client. The Security Team exports from it with `nshieldaudit` during an investigation.

**Escrow and recovery.** *Traces to DA-3.5.4.* Keys whose loss would destroy data are escrowed at the alternate site under split knowledge. The [escrow register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/escrow.yaml) names three escrowed classes. First, the backup job keys: the alternate site's KeyControl node holds every one, and KeyControl's own backup, sealed under the security world, is kept there and never written to Veeam. Second, the security world itself, whose files the standby HSM holds. Third, the customer-managed keys, held in each recovery vault and as originals in the security world. Signing keys, datalink traffic keys, and certificates are not escrowed, since a new key replaces a lost one without losing data.

Recovering an escrowed key needs the quorum of the card set that guards it, two of four administrator cards or two of three kek-export cards. The ISSM and a Tier 0 administrator must both approve it first, on a Key Recovery request in Jira Service Management, and two other card holders perform it. A recovery is allowed only when the operational key is lost, destroyed, or unusable, and the Security Team is told at once. The [Key Escrow and Recovery](Key-Escrow-and-Recovery) runbook sets out each step. Recovery is rehearsed each year at the alternate site against one real key of each class, starting 2028-10-16. A check in the Validate infrastructure workflow holds the register to the security world, the separation register, and the backup key settings. Destroying a backup job's key pair at both KeyControl nodes sanitizes that job's copies, as the IRP's spill procedure uses.

---

## 4. Certificate Management

*Traces to DA-3.7.1, DA-3.7.2, DA-3.8.1, DA-3.8.2, and DA-3.9.1 to DA-3.9.3.*

**Issuers.** Active Directory Certificate Services issues KESTREL's device, workload, and code-signing certificates under the HSM-held root. Keyfactor Command distributes them and keeps the inventory. The PMO ISSE confirms the root's approval under DoDI 8520.02. Each online issuing authority signs with SHA-384, which the [`adcs_authority`](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/adcs_authority) Ansible role sets, since AD CS signs with SHA-256 unless told otherwise. A certificate signed before that setting keeps its hash until it renews. User, partner, and edge server certificates come from DoD PKI and External Certificate Authorities, whose trust anchors the identity provider holds.

**Authorities by purpose.** Each purpose has one issuer, and each external anchor is trusted only for named purposes:

| Authority | Kind | Issues or is trusted for |
|---|---|---|
| KESTREL root CA | Root, offline in the HSMs | Only KESTREL's own authorities |
| Issuing CA 1 | Online, in AD CS | Workload and service TLS, and code signing |
| Issuing CA 2 | Online, in AD CS | Device certificates for 802.1X, and aircraft and station certificates |
| Break-glass CA | Offline, in AD CS | Break-glass smart card certificates only |
| Mesh CA | Intermediate, key in Key Vault | Mesh workload identities, through istiod |
| Cloud hub and data center hub decryption CAs | Intermediates, one per hub pair, each key generated on its pair and never exported | Only the certificates its pair presents to KESTREL's clients for outside servers it inspects, under CMP Section 8 (NE-2.4.8) |
| DoD PKI | External | User authentication and edge server TLS |
| ECA | External | Vendor and partner authentication |
| Partner nation PKIs | External | Partner API mutual TLS, each under its memorandum of agreement |

**Held as code.** The authorities, anchors, and profiles are declared in [`certificate-profiles.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/certificate-profiles.yaml). A check in the Validate infrastructure workflow tests it against this section, and a test proves that nine broken settings are rejected. The [`adcs_templates`](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/adcs_templates) Ansible role builds the AD CS templates from the same file. AD CS templates set only a minimum key size, so they use RSA-3072, and P-384 keys stay with the HSMs, Key Vault, and the mesh.

**Profiles.**

| Purpose | Validity | Key usage | Subject alternative names | Renewal |
|---|---|---|---|---|
| Workload and service TLS | 90 days | Digital signature, server and client authentication | DNS names in KESTREL's own zones only | cert-manager on the clusters, or Keyfactor's renewal handler on servers, 30 days ahead |
| Mesh workload identity | 24 hours | Digital signature, client and server authentication | The workload's SPIFFE ID only | istiod, automatic |
| Device, for 802.1X | 1 year | Digital signature, client authentication | The device's Assets record name | Automatic enrollment |
| Aircraft and station | 2 years | Digital signature, client authentication | The tail number or station ID | In a maintenance window |
| Service account authentication | 1 year | Digital signature, client authentication | The service account's user principal name only | Keyfactor's renewal handler, 42 days ahead |
| Code signing | 1 year | Digital signature, code signing | None | Manual, with a second Tier 0 approver |
| Break-glass | 1 year, under the dedicated break-glass CA | Digital signature, smart card logon | The break-glass account only | Manual, under the AMP |

Every profile uses ECDSA on P-384 or RSA-3072 or larger. No profile allows wildcard names. Keyfactor and Splunk alert on approaching expiry or on any issuance nobody requested.

**Renewal and binding.** Every certificate KESTREL issues renews without an operator, except code-signing and break-glass certificates, which stay manual as the table sets. On the clusters, cert-manager renews each workload certificate through Keyfactor's issuer, which signs in with AKS workload identity and holds no password. Each renewal makes a new key, and an Istio gateway presents the renewed secret without a restart. On servers, a daily Keyfactor Command expiration alert renews each expiring certificate in its orchestrator-managed store, and the orchestrator then restarts the service.

A lead time must be at least a tenth of the certificate's life and cover three tries at the method's longest wait between tries. A renewed certificate a service never picked up still looks current in Keyfactor, so a daily probe checks what each service actually presents. It fails if a presented certificate is inside its renewal window or names another host. The register of methods, endpoints, and probe sites is [`renewal.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/renewal.yaml), and a check in the Validate infrastructure workflow tests it, with a test that proves nineteen broken settings are rejected.

**Monitoring.** Four watches cover the certificate estate, as [`monitoring.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/monitoring.yaml) sets out:

1. Keyfactor's expiration alerts cover every profile. A profile renewed by automation alerts only once its renewal is overdue, at 21 days, so an alert means renewal failed. A manual or maintenance-window profile alerts before its renewal window opens. The authorities' own certificates alert a year or more ahead, and the external anchors 180 days ahead.
2. Each issuing authority's Certification Services audit events reach Splunk. An issuance requested by anyone but Keyfactor's service account, or a computer account enrolling automatically, raises a high finding, since someone reached the authority directly.
3. Keyfactor's discovery scans every site's networks weekly. A certificate with a key, curve, hash, or wildcard name outside Section 1's baseline goes to the Security Team, since KESTREL did not issue most such certificates.
4. The daily probe checks what each renewed endpoint presents: its chain, its name, its renewal window, and whether its own profile's authority issued it.

Keyfactor writes each alert to the issuing authority hosts' event log, which Splunk already collects, and an expiry finding goes to the team the certificate's Owner metadata names. A check in the Validate infrastructure workflow tests the watches and the revocation procedures against this section, with a test that proves 24 broken settings are rejected.

**Inventory and dashboard.** *Traces to DA-3.9.2.* Keyfactor Command holds the authoritative inventory of every certificate KESTREL issues or trusts. Each certificate carries its owner, purpose, issuing authority, expiry, and binding location. Keyfactor reads the authority and the expiry from the certificate, and the other three are required metadata, so the request workflow refuses an enrollment that leaves one empty. The Owner field takes the tagging framework's team values, and Purpose takes a profile or external anchor from the table above. The fields, what counts as managed, and the dashboard are declared in [`infra/crypto/pki/inventory.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/inventory.yaml).

The KESTREL Certificate Estate dashboard in Keyfactor has five panels, and the unmanaged count leads, since it measures the gap between what KESTREL manages and what it runs:

1. Unmanaged certificates that discovery found, by site and issuer
2. Coverage, the managed share of everything found, by profile and by site
3. Certificates inside their profile's alert lead time, by owner
4. Certificates outside Section 1's baseline, from the same collection the third watch alerts on
5. Managed certificates with missing or invalid metadata

The on-duty Tier 0 administrator reviews it each week and assigns an owner to each unmanaged certificate, which then renews under its profile or is removed. A check in the Validate infrastructure workflow holds the file to the profiles, the watches, and the tagging framework.

**Revocation.** A certificate is revoked on compromise, decommissioning, a change of role, or a manual replacement, under the cases in [`revocation.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/revocation.yaml) and the [Certificate Revocation](Certificate-Revocation) runbook. The owning team, the Security Team, or the ISSM may request a revocation. A Tier 0 administrator other than the requester authorizes each one in Keyfactor, which records both. A compromise is revoked within an hour, and a decommissioning or role change within a day. The dedicated break-glass CA's revocation list has a seven-day validity, as the AMP sets out.

The updated revocation list and OCSP responses publish within one hour. The runbook publishes a new list at once with `certutil -crl`, and the Online Responder reloads every 15 minutes. Base lists last seven days and delta lists one day, which bounds how long a relying party that caches a list can keep an old one. Splunk raises a high finding when an authority revokes a certificate and publishes no list within the hour.

An aircraft declared lost has its device certificates revoked at once. Every datalink key it shared is superseded fleet-wide from the nShield HSMs by key loader. Stations refresh their cached revocation list daily and before each flight. The Platform Team exercises the runbook once a year against a test certificate from each online issuing authority.

Even so, a relying party that checks only a cached revocation list sees a revocation when its copy expires, not when it is published. A delta list lasts up to a day, and Entra ID holds the break-glass authority's list for up to its seven-day validity. A compromise that cannot wait for that is also contained by disabling the account or workload the certificate identifies, under the IRP.

---

## 5. Secrets Vault Access

*Traces to DA-3.6.1, DA-3.6.2, DA-3.10.1, DA-3.10.2, DA-3.12.1, and DA-3.12.2.*

**Roles.** Key administrators, key users, and key auditors are separate roles, and no identity holds two of them. The [separation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/separation.yaml) names who holds each role for each key service, and who authorizes administration and use. A check in the Validate infrastructure workflow tests it against the vault module, the identity baseline, the security world, and Azure Policy, with a test that proves 18 broken settings are rejected.

| Role | Who holds it | May | May not |
|---|---|---|---|
| Key administrator | Tier 0 administrators, activated just in time through Entra PIM | Create, rotate, and set policy on keys and secrets | Read a secret's value, or use a key to encrypt, decrypt, or sign |
| Key user | Workload identities, and Fleet Operations' key loading staff | Read the specific secrets, or use the specific keys, their function needs | Change, export, or delete anything |
| Key auditor | The Security Team | Read vault configuration and every operation log | Read secrets, or use or change keys |

**Workloads.** Each spoke's Key Vault grants each workload identity only the secrets and keys it needs, named one by one. No workload holds access to a whole vault.

**People.** No person holds standing vault access. A Tier 0 administrator activates access just in time from a privileged access workstation, under Just in Time Access (`ID-4.3`). The PAWs at both sites reach each vault's endpoint over F50 and nothing else in the spokes. Break-glass administration of a vault takes the same path, so no vault ever needs a public one.

**Other key services.** The same three roles apply beyond Key Vault:

| Service | Administers | Uses | Audits |
|---|---|---|---|
| nShield HSMs | The administrator card set, at a quorum of two | The operator card sets, and Fleet Operations' key loading staff | The Security Team, from the modules' signed audit log |
| Issuing authorities | Tier 0 Key Custodians, as CA Administrator, from the KESTREL-PKI safe | Keyfactor Command's service account, as Certificate Manager, for requests Keyfactor's workflow approved | The Security Team, from the Certification Services audit events |

AD CS role separation is on, so the authorities refuse every action to an account holding two CA roles. The ISSM holds an administrator card, and two ISSOs hold operator cards, since the security world gave them those cards before this register existed. A card holder therefore never reviews the audit records of a card set they hold, and ISSO 3, who holds no card, reviews them. An escrow recovery is approved by the ISSM and a Tier 0 administrator, and performed with the cards of two other holders.

**Closing the escape hatches.** Azure Policy denies three ways around the roles. First, it denies Key Vault Administrator, Purge Operator, and Data Access Administrator to everyone. Second, it denies every Key Vault role that reads a secret or uses a key to anything but a service principal, so an Owner cannot grant a person key use. Third, it denies a vault on access policies, under which a Contributor could grant itself data access. Even so, a Tier 0 administrator holding Owner could create a service principal and grant it a key user role, which policy cannot tell from a real workload. Splunk raises every access change on a vault for the Security Team, and a person's change as a high finding, so that path is seen rather than prevented.

**Guarding the guards.** Keys are created non-exportable. Every vault has soft delete and purge protection on, so no one can purge a vault or key inside the 90-day retention. Changing a key service's access policy needs a second Tier 0 approver and alerts the Security Team. A key operation by any identity outside its role also alerts the Security Team, through Defender for Key Vault and Splunk.

**Key access monitoring.** Every Key Vault operation reaches Splunk with the calling identity, the object, the operation, and its result, and every HSM operation reaches it through the modules' audit log. The [key access detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/key-access.yaml) raise findings on patterns rather than counts:

- an operation Key Vault refused, since a workload asking for an object it was never granted is a sign of misuse
- an identity decrypting or unwrapping more than three times its busiest hour of the previous two weeks
- any key, secret, or certificate backup, restore, or release, which KESTREL never does
- any role change on a vault, high when a person made it
- an HSM key export, destruction, or access rule change, which the Security Team matches to its job run or ceremony

**Vault threat monitoring.** Defender for Key Vault runs in every subscription that holds a vault, and continuous export writes its alerts to the security workspace, where Splunk queries them. The export goes to the workspace rather than through Defender XDR, whose integration with a DoD tenant Microsoft does not confirm. The [vault detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/vault-threat.yaml) raise a finding when one identity reads five or more secrets in fifteen minutes, and when anything is deleted or a purge is tried. They also raise one when a person changes a vault's properties or logging, and when a vault's logs stop for 26 hours.

---

## 6. Remote Access Credentials

*Traces to NE-2.7.3.*

Every credential that authenticates a remote or management session is managed, and none is a static secret shared between people. The [remote access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/remote-access.yaml) lists each kind, and a check in the Validate infrastructure workflow holds this section to it. Each kind has its holder, its rotation, and what revokes it:

| Credential | Held in | Rotated by | Revoked on |
|---|---|---|---|
| SSH keys for brokered server sessions | CyberArk, in each class's safe | CyberArk's central policy manager, every 90 days | The account's end, or suspected compromise |
| SSH host keys | Each RHEL 9 server, as one ECDSA P-384 key | The remote_access_hardening role, at each rebuild | Rebuild, or suspected compromise |
| RDP server certificates | Each Windows server's machine store, from the KESTRELWorkloadTLS template | AD CS autoenrollment, before each certificate expires | Rebuild, or suspected compromise |
| Edge and proxy TLS certificates | The DMZ's Key Vault | Key Vault, before each certificate expires | Suspected compromise |
| User certificates | CACs and ECA tokens | The issuing PKI | The account's end, or the card's loss |

**No user key reaches a server.** Servers accept SSH keys only, and only the CyberArk accounts hold them, so an administrator never holds a server key of their own. A session reaches a server through the privileged access platform, which checks the key out for that session and records it. The algorithms are the ones in Section 1.

**Revocation.** A suspected compromise of a key or certificate is an incident under the IRP. The owning team rotates or revokes the credential at once, and the Security Team confirms no session used it afterward. An SSH host key that changes outside a rebuild is investigated in the same way.

---

## Approval

**Approved By:** The Configuration Control Board, chaired by the chief engineer, approved version 1.0 in [CCB-2027-092](Configuration-Control-Board-Decision-Log), after the Security Team's review. The security workspace's key in Section 2 stays an open item for the board's separate decision, and the CNSA 2.0 sequence in Section 1 comes in Phase 2.

**Circulated To:** the Platform Team, Fleet Operations, the Security Team, the Data Team, the ML Team, and every team lead whose services draw keys or certificates.

**Approval Date:** 2028-03-01.

---

## Periodic Review and Revision

**Review Cadence:** Annually, as a floor, under DA-3.13.3. Each review compares every section with what is built, checks each section's traced activities against the board, and records its findings beside the activity's evidence. The first review was held in July 2028, early in Phase 2, and the next is due by 2029-03-01, a year after version 1.0's approval.

**Revision Triggers:**
- A change to the approved algorithm baseline
- A change to a key tier, the HSMs, or the program PKI
- A new class of data, or a managed service that cannot take a customer-managed key
- A CNSA 2.0 transition milestone met or missed, or a change to a supplier's post-quantum roadmap that moves a step
- A finding of the estate scan that changes the baseline, or a mitigation that closes
- A lost aircraft or a key compromise that tested this plan
- A change to a governing requirement, such as CNSSP 15
- A product substitution recorded in the Security Implementation Plan, for any product this document names
