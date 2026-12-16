> **Notional system.** KESTREL is fictional. This page stands in for a governing plan in KESTREL's self-hosted Confluence. Its names, thresholds, and decisions are invented to show a completed Key Management Plan.

# KESTREL Key Management Plan (KMP)

This plan governs the algorithms, keys, certificates, and vaults that protect KESTREL's data. The Data Management Plan (DMP) says what each class of data needs, and this plan says how the cryptography delivers it. It carries out the design decisions in the [Data section of the SADD](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/07-data.md) and names the products that enforce them. The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/07-data.md) is the record of each product selection, and a substitution there revises this plan.

**NIST Control Mapping:** SC-1 (partial), held through DA-3.13.

> **CNSA 2.0 transition.** This plan is approved in Phase 1. NSA's advisory PP-26-4956 moved the cryptographic inventory into Phase 1, and it now exists. The PMO ISSE adds the full dated transition sequence to Section 1 in Phase 2. Until then, Section 1 records the order, the deadlines already known, and the advisory's immediate actions.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| KMP Version | 0.15 |
| Date | DATE-PENDING |
| Prepared By | The Platform Team's Tier 0 administrators, with Fleet Operations for the datalink key procedures, reviewed by the Security Team |
| Approved By | Configuration Control Board, chaired by the chief engineer |
| Source SADD Version | 0.5 |
| Source SIP Version | 0.3 |
| Classification / Handling | CUI |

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
| 0.15 | DATE-PENDING | KESTREL Tier 0 administrators, with the Platform Team | Added the backup key manager to Section 2, and gave each Veeam job its own key pair in Section 3, rotated yearly and kept as long as its copies (RC-2.2.1 and RC-2.2.2) |

---

## Purpose and Scope

This KMP covers every key, certificate, and secret KESTREL generates, holds, or trusts. That includes the cloud's Key Vaults, the nShield HSMs, the program PKI, and the datalink crypto modules in the aircraft and stations. It also covers the trust KESTREL places in DoD PKI and External Certificate Authorities. CCSD row 13, the command link and root signing key material, is KESTREL's only High confidentiality information type. Most of this plan's strictest rules exist to protect it.

KESTREL protects no classified information. NSA-approved Type 1 cryptography sits on the IL6 side, owned by the enclave and the cross domain service provider. This plan therefore names no Type 1 or CSfC use.

---

## 1. TLS and Algorithm Baselines

*Traces to DA-2.2.1 to DA-2.2.3, DA-3.1.1, DA-3.1.2, and DA-3.2.1 to DA-3.2.3.*

**Modules.** KESTREL uses only FIPS 140-3 validated modules. The nShield HSMs, Key Vault Premium's HSM-backed keys, and the datalink crypto modules must be validated at Level 3. The module inventory, in the repository's [`infra/crypto/fips-modules.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/fips-modules.yaml), lists every module KESTREL relies on, with its required level, the systems that depend on it, and the operating state that keeps it inside its validation. Each module's CMVP certificate number and validated version are recorded there when it is procured, and rechecked whenever its validation status changes. Each entry in the cryptographic inventory names the module it runs on, so the two files together record which algorithms each system uses through which module. Six uses run on a module not yet identified, and DA-3.1.3's estate scan names them in Phase 2.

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

**Enforcement.** The cryptographic baseline initiative in Azure Policy denies storage that accepts plain HTTP, storage and SQL below TLS 1.2, and Key Vault keys below RSA-3072 or on any curve but P-384. Conftest checks each OpenTofu plan against the same rules before it applies. Scanning for anything that slips past both starts in Phase 2.

**Checking the baseline.** A check in the Validate infrastructure workflow compares every TLS setting in the repository with the tables above. It covers the edge, Splunk, the Istio gateways, the storage, SQL, and Event Hub minimums, and the mesh baseline. A Splunk detection flags any connection Corelight sees to a KESTREL service over HTTP, LDAP without TLS, or another plaintext protocol. This section is reviewed whenever the approved algorithm baseline changes, as well as each year, and the check and detection change with it.

**Provider endpoints.** A provider-managed endpoint presents the provider's certificates under its own minimum TLS setting. Azure Policy enforces TLS 1.2 as that minimum. Where a provider's suites fall outside the table, the cryptographic inventory records them, and the ISSM tracks them as a known exception.

**Exceptions.** A service that cannot meet this baseline needs an exception under the exception process (`GV-2.2`). The exception names the service, the gap, the compensating measure, and an end date. Scans of code, configuration, and traffic with Keyfactor and ACAS flag any use outside the baseline.

**CNSA 2.0 transition.** The cryptographic inventory records every use of quantum-vulnerable public-key cryptography. The transition follows this order:

1. Code signing and firmware signing, which must use CNSA 2.0 exclusively by 2030. That covers the Key Vault release signing keys and the fleet signing key.
2. The program PKI's roots and issuing authorities.
3. The datalinks, gated by the datalink crypto modules' manufacturer.
4. Network equipment, such as the Palo Alto firewalls and the IPsec tunnels, as vendors ship support.
5. TLS on KESTREL's own services, then provider endpoints as the provider supports them.

Every contract signed from 2027-01-01 requires CNSA 2.0 support, or an NSA-approved exception or AO waiver. The PMO ISSE adds the dated sequence and each step's vendor dependency in Phase 2.

**Cryptographic inventory.** The [cryptographic inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/inventory.yaml) records each place KESTREL uses public-key cryptography. For each one it gives the protocol, product, owner, and algorithms, and where it stands against CNSA 1.0 and 2.0. It also flags what is long-lived, mission critical, internet facing, or widely depended on, and names the path to CNSA 2.0. A use that cannot yet meet CNSA 1.0, or whose algorithms are not yet recorded, has a mitigation with its criticality, path, and review date. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/check_inventory.py) confirms the inventory matches what the repository builds. The Platform Team reviews the whole inventory each year.

**Immediate actions.** NSA's advisory PP-26-4956, of December 2026, sets six interim actions ahead of the full transition. KESTREL has taken each one:

| Advisory action | What KESTREL does |
|---|---|
| 1. Inventory where cryptography is used | The cryptographic inventory above |
| 2. Move TLS services to TLS 1.3 with approved profiles | The edge takes TLS 1.3 except the partner API, and Splunk's listeners take only CNSA suites on P-384 |
| 3. Stand up PQC certificate authorities and roots of trust | The root is RSA-4096 and the issuing authorities RSA-3072, within the advisory's base sizes. A post-quantum root waits on AD CS and the nShield HSMs supporting ML-DSA-87 |
| 4. Replace or reconfigure certificates, PKI, and code signing | Each certificate and signing key has an owner, and each signing key's move to ML-DSA-87 or LMS is recorded with the 2030 deadline |
| 5. Update software and firmware to enable post-quantum algorithms | Each entry names its update path, and vendors answer the post-quantum readiness questions in the SCRM Plan |
| 6. Triage what cannot be upgraded, and detect weak cryptography live | The inventory's mitigations, and Splunk detections that flag TLS and SSH sessions below the CNSA baseline |

**Crypto-agility requirements.** Every design keeps its algorithms changeable without redesign:

1. Each algorithm choice is a setting held in one place in the repository, such as the certificate profiles, the key register, the circuit profile, or the Splunk platform file. A change is one merge request.
2. Keys and certificates are rotated by automation, so a new algorithm reaches every holder on its next rotation.
3. Each new design and contract states how it will support ML-KEM-1024 and ML-DSA-87 or LMS, using the vendor readiness questions.
4. A new cryptographic use enters the inventory before it ships, and the inventory's check rejects one claimed as CNSA that the repository's settings contradict.
5. Hybrid key exchange, where a product offers it before pure ML-KEM, follows IETF RFC 10024, as the advisory references.

---

## 2. Key Ownership and Vault Infrastructure

*Traces to DA-2.4.1, DA-2.4.3, DA-2.5.1, DA-3.1.4, DA-3.3.1, DA-3.3.2, DA-3.11.1, DA-3.11.2, and RC-2.2.1.*

**Key ownership.** KESTREL owns and controls the keys for every store holding mission data, models, or backups.

| Data | Key ownership |
|---|---|
| Mission data, models, and lineage (CCSD rows 1 to 8) | Customer-managed, imported from the nShield HSMs |
| Code, releases, and configuration (rows 9 to 11) | Customer-managed, imported from the nShield HSMs |
| Credentials and security configuration (row 12) | Customer-managed, in each spoke's Key Vault |
| Command link and root signing key material (row 13) | Held only in the nShield HSMs and the datalink crypto modules, never in the cloud |
| Telemetry, identity, maintenance, and service desk records (rows 14 to 16 and 18) | Customer-managed, imported from the nShield HSMs |
| Backup and archive copies (row 17) | Customer-managed, with each backup set's key escrowed under Section 3 |
| Synthetic or sanitized dev/test data | Customer-managed, imported from the nShield HSMs, since the encryption at rest initiative applies in every spoke |

A customer-managed key must be available in the second IL5 region, so recovery never waits on it. Each spoke therefore has a recovery vault in US Gov Arizona holding the same keys, reached only through the recovery key network there. Key Vault's own replication goes only to its paired region, on a best-effort basis and read-only after failover, so KESTREL does not rely on it. Key administration is separate from key use, as Section 5 sets out.

**Encryption at rest.** Every store encrypts by default, under the key the table above assigns.

- In the cloud, the [encryption at rest initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-encryption-at-rest.json) at the KESTREL management group denies a virtual machine or node pool without encryption at the host. It also denies any disk, storage account, SQL server, AI Search service, AI services account, or container group without a customer-managed key. Machine Learning workspaces without one are reported. [Conftest rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/encryption.rego) stop the same gaps in each OpenTofu plan.
- Policy cannot tell whether a key is the right one. A [Resource Graph query](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/queries/encryption-at-rest.kql) reports each resource's key, and a [comparison](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/encryption_compliance.py) with the key register finds any resource under another spoke's key or another purpose's key. A wrong key is a finding just as missing encryption is.
- On premises, each KVM host keeps its guests' disks on one LUKS2 volume, AES-XTS with a 512-bit key, bound through Clevis to the host's TPM 2.0. The [`kvm_storage_encryption`](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/kvm_storage_encryption) role checks it. Guests therefore do not encrypt their own partitions, under the deviation from RHEL-09-231190 that decision CCB-2027-018 approved.
- Veeam encrypts each backup job under its own key pair in the backup key manager, rooted in the HSMs, as [`infra/backup/security.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/security.yaml) sets out. StorageGRID encrypts under a key from the HSMs when it is built.

**Open item: the security workspace.** The Log Analytics workspace holds every cloud security log, encrypted under Microsoft-managed keys. A customer-managed key needs a dedicated cluster, which bills a commitment tier of at least 100 GB a day, held for 31 days before it can drop. The 2028-Q1 internal connection review found the gap. The Configuration Control Board decides between a dedicated cluster under a `security-workspace` key and a recorded exemption with its reasoning. Until then, the key register exempts only the private link scope in front of the workspace, which holds no data.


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
- It authorizes through Entra ID roles rather than access policies, so the identity platform decides who may use it.
- It sends every operation to the security logging workspace, which forwards to Splunk.
- It has purge protection and 90-day soft delete on.
- Its key administrator role is a custom role that manages keys and secrets but cannot read a secret's value or use a key. Tier 0 holds it only as an eligible assignment in PIM.
- Workloads are granted one key or one secret each, by name, and only key user roles.

The module is [`modules/key-vault`](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/modules/key-vault). Its tests, run in the Validate infrastructure workflow, check each of these properties and reject a weak or software key, an administrative role for a workload, and a grant to a whole vault.

**Network verification.** A [daily job](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-vault-network.yml) on the key import host checks every vault from inside KESTREL. Each vault's name must resolve through KESTREL's resolvers to its endpoint's fixed address. Its settings must still keep public access off, deny by default with no exemptions, and hold one approved private endpoint. Splunk raises a high finding for a failed result and a medium one when no result arrives for 26 hours. A [flow check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_flows.py) in the Validate infrastructure workflow keeps the NSG rules and the rule base to the same limits.

---

## 3. Key Lifecycle Management

*Traces to DA-3.5.1 to DA-3.5.4, AP-2.13.1, and RC-2.2.2.*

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

**Key hierarchy.** The nShield security world protects every key the HSMs hold. Root keys sign the issuing authorities. Key-encryption keys, generated in the HSMs, are imported into each spoke's Key Vault. Those keys wrap the data-encryption keys each storage service uses. A data-encryption key never wraps another key, and no key-encryption key ever leaves an HSM-backed tier in the clear.

**Bring your own key.** The nShield HSMs are KESTREL's only source of externally generated key material. Each vault holds a key exchange key, an RSA-HSM key that Key Vault generates with only the import operation. Entrust's BYOK tool wraps the HSM key under it, and Key Vault unwraps it only inside its own HSMs, as Azure's bring-your-own-key process requires. Keys meant for import carry the one permission that process needs, export under a wrapping key, and row 13 keys never carry it. KESTREL accepts no key generated by a vendor or by software.

**Key register.** The [register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/cmk-register.yaml) names every customer-managed key, its spoke, what it protects, and its owner, and these become the key's tags in Key Vault. Keys are separate by spoke and purpose. Each spoke's clusters have an etcd key and a disk key, and its data services share one data key. A key's loss or compromise therefore stays inside one spoke and one use. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/check.py) in the Validate infrastructure workflow ties the register to the clusters and managed services, and to the recovery vaults and the import path.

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

**Escrow and recovery.** Keys whose loss would destroy data are escrowed in the alternate site's HSM under split knowledge. Backup keys are the main case: the alternate site's KeyControl node holds every one, and KeyControl's own backup, sealed under the security world, is kept at the alternate site and never written to Veeam. Each year a restore at the alternate site decrypts one copy of each job with the data center's node switched off. Recovering an escrowed key needs a quorum of two of the four administrator cards. The ISSM and a Tier 0 administrator must both approve it first, on a Jira Service Management record. A recovery is allowed only when the operational key is lost, destroyed, or unusable, and the Security Team is told at once. Destroying a backup job's key pair at both KeyControl nodes sanitizes that job's copies, as the IRP's spill procedure uses.

---

## 4. Certificate Management

*Traces to DA-3.7.1, DA-3.7.2, DA-3.8.1, DA-3.8.2, and DA-3.9.3.*

**Issuers.** Active Directory Certificate Services issues KESTREL's device, workload, and code-signing certificates under the HSM-held root. Keyfactor Command distributes them and keeps the inventory. The PMO ISSE confirms the root's approval under DoDI 8520.02. User, partner, and edge server certificates come from DoD PKI and External Certificate Authorities, whose trust anchors the identity provider holds.

**Authorities by purpose.** Each purpose has one issuer, and each external anchor is trusted only for named purposes:

| Authority | Kind | Issues or is trusted for |
|---|---|---|
| KESTREL root CA | Root, offline in the HSMs | Only KESTREL's own authorities |
| Issuing CA 1 | Online, in AD CS | Workload and service TLS, and code signing |
| Issuing CA 2 | Online, in AD CS | Device certificates for 802.1X, and aircraft and station certificates |
| Break-glass CA | Offline, in AD CS | Break-glass smart card certificates only |
| Mesh CA | Intermediate, key in Key Vault | Mesh workload identities, through istiod |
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
| Code signing | 1 year | Digital signature, code signing | None | Manual, with a second Tier 0 approver |
| Break-glass | 1 year, under the dedicated break-glass CA | Digital signature, smart card logon | The break-glass account only | Manual, under the AMP |

Every profile uses ECDSA on P-384 or RSA-3072 or larger. No profile allows wildcard names. Keyfactor and Splunk alert on approaching expiry or on any issuance nobody requested.

**Renewal and binding.** Every certificate KESTREL issues renews without an operator, except code-signing and break-glass certificates, which stay manual as the table sets. On the clusters, cert-manager renews each workload certificate through Keyfactor's issuer, which signs in with AKS workload identity and holds no password. Each renewal makes a new key, and an Istio gateway presents the renewed secret without a restart. On servers, a daily Keyfactor Command expiration alert renews each expiring certificate in its orchestrator-managed store, and the orchestrator then restarts the service.

A lead time must be at least a tenth of the certificate's life and cover three tries at the method's longest wait between tries. A renewed certificate a service never picked up still looks current in Keyfactor, so a daily probe checks what each service actually presents. It fails if a presented certificate is inside its renewal window or names another host. The register of methods, endpoints, and probe sites is [`renewal.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/renewal.yaml), and a check in the Validate infrastructure workflow tests it, with a test that proves nineteen broken settings are rejected.

**Revocation.** A certificate is revoked on compromise, decommissioning, or a change of role. The owning team, the Security Team, or the ISSM may request a revocation. A Tier 0 administrator authorizes each one. The updated revocation list and OCSP responses publish within one hour. The dedicated break-glass CA's revocation list has a seven-day validity, as the AMP sets out.

An aircraft declared lost has its device certificates revoked at once. Every datalink key it shared is superseded fleet-wide from the nShield HSMs by key loader. Stations refresh their cached revocation list daily and before each flight.

---

## 5. Secrets Vault Access

*Traces to DA-3.10.1.*

**Roles.** Key administrators, key users, and key auditors are separate roles, and no identity holds two of them.

| Role | Who holds it | May | May not |
|---|---|---|---|
| Key administrator | Tier 0 administrators, activated just in time through Entra PIM | Create, rotate, and set policy on keys and secrets | Read a secret's value, or use a key to encrypt, decrypt, or sign |
| Key user | Workload identities, and Fleet Operations' key loading staff | Read the specific secrets, or use the specific keys, their function needs | Change, export, or delete anything |
| Key auditor | The Security Team | Read vault configuration and every operation log | Read secrets, or use or change keys |

**Workloads.** Each spoke's Key Vault grants each workload identity only the secrets and keys it needs, named one by one. No workload holds access to a whole vault.

**People.** No person holds standing vault access. A Tier 0 administrator activates access just in time from a privileged access workstation, under Just in Time Access (`ID-4.3`). The PAWs at both sites reach each vault's endpoint over F50 and nothing else in the spokes. Break-glass administration of a vault takes the same path, so no vault ever needs a public one.

**Guarding the guards.** Keys are created non-exportable. Every vault has soft delete and purge protection on, so no one person can purge a vault or key. Changing a key service's access policy needs a second Tier 0 approver and alerts the Security Team. A key operation by any identity outside its role also alerts the Security Team, through Defender for Key Vault and Splunk.

---

## Approval

**Approved By:** Pending. The Configuration Control Board reviews version 0.1 in Phase 1.

**Circulated To:** the Platform Team, Fleet Operations, the Security Team, the Data Team, the ML Team, and every team lead whose services draw keys or certificates.

**Approval Date:** Pending.

---

## Periodic Review and Revision

**Review Cadence:** Annually, as a floor.

**Revision Triggers:**
- A change to the approved algorithm baseline
- A change to a key tier, the HSMs, or the program PKI
- A CNSA 2.0 transition milestone, including the cryptographic inventory's completion in Phase 2
- A lost aircraft or a key compromise that tested this plan
- A change to a governing requirement, such as CNSSP 15
- A product substitution recorded in the Security Implementation Plan, for any product this document names
