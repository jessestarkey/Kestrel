> **Notional system.** KESTREL is fictional. This page stands in for a governing plan in KESTREL's self-hosted Confluence. Its names, retention periods, and decisions are invented to show a completed Data Management Plan.

# KESTREL Data Management Plan (DMP)

This plan sets what data KESTREL holds, how each kind is labeled and protected, who may reach it, and how long it is kept. It governs the data itself. The cryptography that protects it belongs to the [Key Management Plan](Key-Management-Plan) (KMP). This plan names which protection each label needs, and the KMP says how it is built. It carries out the design decisions in the [Data](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/07-data.md) section of the SADD. The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/07-data.md) is the record of each product selection, and a substitution there revises this plan.

**NIST Control Mapping:** SI-12 (partial), SI-12(1) (partial), SI-12(2) (partial), and SA-8(33) (full), held through DA-1.9.

> **Phasing.** This plan was approved in late Phase 1, before prior collection arrived over F28. The attribute schema, retention schedule, minimization rules, labels, source register, and provenance ledger apply now. Provenance checks at use, threat detection, DLP, insider risk analytics, rights protection, and encryption by label take effect during Phase 2, each as its component is built. Partner rights protection is set up as each partner onboards in Phase 3.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| DMP Version | 1.9.2 |
| Date | 2030-07-28 |
| Prepared By | Data Team lead, with the intelligence mission leads for retention and the privacy officer for personal information |
| Approved By | Configuration Control Board, chaired by the chief engineer |
| Source SADD Version | 1.0 |
| Source SIP Version | 1.4 |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-26 | Data Team lead | Initial draft for Configuration Control Board review |
| 1.0 | 2028-05-12 | Data Team lead, with the intelligence mission leads and the privacy officer | Approved by the Configuration Control Board in decision CCB-2027-104. Made the retention schedule and minimization rules a checked file, with a governing schedule for every record class. Lengthened identity records to 6 years after the account ends and code and configuration to 5 years after retirement, as GRS 3.2 item 031 and GRS 3.1 item 030 require. Named a disposition method for every class (DA-1.9.1 to DA-1.9.4) |
| 1.1 | 2028-06-03 | Data Team lead | Added Labels and discovery to Section 1, with the label set, the store register, and the classification sweep |
| 1.2 | 2028-06-30 | Data Team lead | Added the attribute schema, its mapping from labels, and its policy tests to Section 1, and the source register, ingest gate, and provenance ledger to Section 2. Corrected six information class names the source had cut short |
| 1.3 | 2028-07-18 | Data Team lead | The first annual review. Rewrote the phasing note for Phase 2, aligned the purge and destroy methods with the media procedures, and added a trigger for new feeds |
| 1.4 | 2028-08-05 | Data Team lead | Added column-level classification to Section 1 |
| 1.5 | 2028-08-24 | Data Team lead | Added data service threat detection, its thresholds, and its investigation to Section 2 |
| 1.6 | 2028-09-11 | Data Team lead | Added provenance verification at each point of use to Section 2 |
| 1.7 | 2028-09-29 | Data Team lead | Added release tiers, dataset release, and publicly accessible content to Section 4 |
| 1.8 | 2028-11-06 | Data Team lead | Added the decision service, enforcement paths, attribute feeds, and movement rules to Section 1, and test data and live data use to Section 5 |
| 1.9 | 2028-11-24 | Data Team lead | Rewrote insider risk in Section 3, added partner rights protection to Section 4 and encryption by label to Section 5, and the DLP rule set to the Appendix |
| 1.9.1 | 2030-06-11 | Data Team lead | Correction under CCB-2027-204. The no-change review of 2029-11-20 has no record made at the time, so it is not counted. The Data Team lead redoes the review by 2030-07-31 |
| 1.9.2 | 2030-07-28 | Data Team lead, with the privacy officer | The annual review of 2030-07-24, redone with its own record under POAM-2030-020. No rule changed. The Source SIP Version now reads 1.4. Approved in CCB-2027-208 |

---

## Purpose and Scope

*Traces to DA-1.9.1.*

This DMP covers every kind of data inside KESTREL's boundary, as the CCSD's 18 information types list it. Data Discovery, Labeling, and Classification (`DA-1.1`) checks that list against what is actually stored. The privacy program governs who is accountable for personal information. This plan sets only the technical rules for it. The media marking, handling, and sanitization procedures sit in the [Media Protection Procedures](Media-Protection-Procedures), and this plan names which method each disposition uses.

---

## 1. Data Classification and Access Attributes

*Traces to DA-1.2.1.*

One policy, in the OPA policy decision service, decides data access from these attributes. No access policy may reference an attribute that is not listed here. The schema is kept in [`infra/catalog/attributes.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/attributes.yaml), at version 1.1.0, with each attribute's permitted values and its one authoritative source. The tables below follow it, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/check_attributes.py) in the Validate infrastructure workflow fails when they differ, or when the policy reads an attribute the schema does not define.

**Subject attributes.**

| Attribute | Values | Source |
|---|---|---|
| Team | Each KESTREL team, such as Mission Team 1, Mission Team 2, or the Data Team | Entra ID, from Active Directory groups |
| Role | Analyst, operator, engineer, administrator, or auditor | Entra ID, from Active Directory groups |
| Payload vendor rights | Vendor A, Vendor B, both, or none | The Data Team's catalog, from each person's signed vendor agreements |
| Affiliation | Government, performer, CSSP, penetration tester, vendor, or partner | The personnel feeds, carried as the account's affiliation mark |
| Citizenship | An ISO 3166-1 alpha-3 country code | The personnel feeds, carried as the account's citizenship mark |
| Access eligibility | Eligible, suspended, or withdrawn | The PSO's access record, from the person's adjudicated investigation and current KESTREL access briefing |
| Partner nation | One partner nation, for a partner client only | The partner sponsorship record |

**Resource attributes.**

| Attribute | Values | Source |
|---|---|---|
| Information type | CCSD rows 1 to 18 | The label written at ingest |
| CUI category | The National CUI Registry categories each row lists | The label written at ingest |
| Owning team | The team whose zone holds the record | The label written at ingest |
| Payload vendor | Vendor A, Vendor B, or none | The label written at ingest |
| Releasability | Not releasable, or releasable to named nations | The foreign disclosure officer's approval |
| Provenance | Verified or unverified | The provenance ledger |
| Source feed | A feed in the source register | The ingest gate, from the source register |

**Action attributes.** Read, write, export, release, train, and backup. KESTREL holds no classified information, so no clearance level or compartment attribute exists. Access eligibility stands in for clearance, payload vendor rights for compartments, and team for need-to-know.

**Environment attributes.** The origin segment, meaning the spoke or segment the request comes from, named by the network telemetry register (`infra/splunk/network.yaml`). The second is whether the request arrives from a KESTREL VDI pool.

**Classification to attributes.** *Traces to DA-1.2.4.* Each resource attribute is read from one label in the label set, so the policy decides on the same value the record is marked with. Each dissemination control becomes a rule no grant can override. NOFORN admits only United States citizens, by the citizenship attribute. FEDCON admits only government staff and the performer, by affiliation. REL TO admits United States citizens and the partner nations it names. A record under a payload vendor's terms reaches only a subject holding that vendor's rights, and a record without verified provenance never trains a model, leaves KESTREL, or reaches a partner. A missing label or a value the schema does not admit is refused.

**Testing the policy.** The policy and its fixed access cases live in [`infra/policy/abac`](https://github.com/jessestarkey/Kestrel/tree/main/infra/policy/abac). The cases deny before they allow, with at least one deny case for every dissemination control, each payload vendor, and unverified provenance. They run on every change to the policy, the schema, or the label set, in the same OPA release the decision service will run.

**The decision service.** *Traces to DA-1.2.2.* The policy runs as a signed bundle on OPA replicas, two in each production cluster and one on each data center application host. A replica answers only callers on its own side of the circuit, inside its cluster or on its host's loopback, so a circuit outage stops neither side. The bundle ships with each signed release, over F5 in the cloud and F35 on premises, and each replica verifies its ES384 signature before it loads it. Enforcement points call the replica through a [client](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/pep.py) that fails closed: a timeout, an error, or an answer without an allow is a deny. Every decision is logged to Splunk through each side's existing log path. Before a bundle is promoted, the promotion job sends the fixed probe cases to the deployed replicas, denials first, and stops the release on any mismatch.

**Enforcement on every path.** *Traces to DA-1.2.3.* The [enforcement register](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/enforcement.yaml) lists every path to a store holding rows 1 to 5 or 7, and the point that enforces the policy on it. Jobs, the training workspace, and the applications ask the decision service. Principals with direct S3 credentials meet StorageGRID bucket policies instead. A conformance test asks the policy whether it would grant each bucket grant for every representative record in the zone, so a bucket policy cannot grant more than the policy would. Paths whose applications arrive in later phases are listed with their phase, so none is added without a point.

**Attribute feeds.** *Traces to DA-1.2.5.* Each subject attribute arrives from its one source by a [feed](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/attribute-feeds.yaml) that applies a withdrawal within four hours and reconciles daily. A suspension, a withdrawal, a debriefing, or the end of a vendor agreement withdraws the attribute, and an attribute missing from the source counts as withdrawn. A feed that would withdraw more than a tenth of its holders at once halts for a person to review it, since that is more often a broken source than a real event. The PSO's access feed is the PSO's delivery, recorded under the activity's evidence.

**Movement and aggregation.** *Traces to DA-1.2.6.* Data moves between zones only along a named flow in the [separation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/separation.yaml), and the policy denies any other movement. Each flow names the rows it may carry, the provenance it needs, and where it lands. The policy also refuses a movement that would join Vendor A and Vendor B data. Three aggregation rules send a combination to a person before it is made: both vendors' data, collection with mission plans, and mission plans with released intelligence. The OPSEC officer owns the aggregation rules, which are Notional until confirmed.

**The payload vendor split.** Vendor A and Vendor B data are kept apart like compartments. A person, a workload, or a training run reaches vendor data only with matching vendor rights.

**Changing the schema.** A new attribute or value is a GitLab merge request to the policy repository, and it raises the schema's minor version. A removed or redefined attribute raises the major version. The Data Team lead and the Security Team approve it. The change must pass the fixed access cases (`DA-1.2.4`) before it deploys. A new attribute also goes to the Configuration Control Board.

**Labels and discovery.** *Traces to DA-1.1.1.* Every record carries the resource attributes above as labels, plus its CUI category and dissemination control. The Data Team writes them at ingest, as object metadata on a data lake object and as catalog tags on a table or file. Prior collection is labeled at the media intake station, before it reaches a zone over F28. The label set and each information type's CUI categories and default control are kept in [`infra/catalog/labels.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/labels.yaml). A record may carry a narrower control than its type's default, but only the foreign disclosure officer's approval widens one to REL TO.

Self-hosted OpenMetadata reads every store in the discovery scope, [`infra/catalog/stores.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/stores.yaml), over F36 with a read-only identity per store. Databases and structured files are classified by their content. Imagery and recordings are checked by their labels, since no classifier reads them. A store that holds one kind of record, such as the secrets vaults, carries that type as a whole. Each content store starts in report-only mode, where the classifier only proposes tags. It moves to labeling once the Data Team lead records that its first pass was tuned.

Each sweep's results are checked against CCSD Section 2, the discovery scope, and the label set. Six kinds of result are findings. Three are a store outside the scope, a type with no CCSD row, and a type the store may not hold. The others are a missing or unknown label, a label the classifier disputes, and another vendor's data in a vendor's zone. A REL TO marking outside released intelligence is a finding too. The Data Team works each finding in the catalog. A type with no CCSD row also goes to the PMO ISSE as a finding against the CCSD.

**Column labels in the databases.** *Traces to DA-1.1.2.* Each database store's columns are labeled in the [column register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/columns.yaml), each with the CCSD row it holds. An engine with a native classification feature carries the same labels inside the database. Azure SQL's Data Discovery and Classification is one, so the analyst portal's first migration labels every column with its row's marking and information type. The catalog's identity reads those labels back on each sweep. PostgreSQL has no such feature on the managed service, so Dependency-Track's and Confluence's columns are labeled as catalog tags alone. Each sweep's export is compared with the register and the catalog's column tags. A column with no label, a different label, a label the register lacks, or a catalog tag naming another row is a finding the Data Team works in the catalog. A column the register encrypts but the database holds in plaintext is a finding for the Platform Team, under the KMP's Section 2.

---

## 2. Provenance and Anomaly Detection

*Traces to DA-1.3.1, DA-1.3.2, DA-1.3.3, and DA-1.4.1 to DA-1.4.3.*

**The source register.** *Traces to DA-1.3.1.* Every feed KESTREL ingests is registered in [`infra/catalog/feeds.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/feeds.yaml). Each entry names the feed's owner, the flow that carries it, its transfer, the basis that authorizes it, the stores it may land in, and the CCSD rows it may carry. Two feeds are active as Phase 2 opens. The first is `prior-collection`, the government's prior collection over F28. The second is `training-release`, the records each zone's owner releases to the ML training zone over F18. Aircraft recordings, federated updates, analyst reports and corrections, and IL6 releases are registered as planned, with the phase each starts in. A planned feed becomes active only through a merge request the Data Team lead approves.

**The ingest gate.** Every ingest job, the media intake station's included, asks the [ingest gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/ingest_gate.py) before it writes an object. The job writes the feed's id as the object's `kestrel-source` label. The gate refuses an object from an unregistered or planned feed, one bound for a store its feed may not reach, or one whose row the feed or the store may not carry. It also refuses an object missing a required label. Each refusal is logged and goes to the Data Team, and the object stays in staging.

**The provenance ledger.** *Traces to DA-1.3.2.* Every object the gate admits, and every processing step that changes a record, adds an entry to the ledger that [`infra/catalog/ledger.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/ledger.yaml) defines. An entry names the record, its feed and flow, the step, the SHA-384 hashes of its inputs and its output, and the identity that ran it. Each entry carries the hash of the entry before it, and the provenance-ledger key in the nShield HSMs signs it. An edit, a deletion, or a reordering therefore breaks the chain or a signature, whoever makes it. The ledger sits in its own StorageGRID bucket under compliance-mode Object Lock, and the writers may only add objects. A record's `kestrel-provenance` label reads verified only once its entries verify.

**Keeping the ledger.** Each entry is locked for 10 years, the longest fixed period in the retention schedule. Entries for rows 3 and 4 describe records kept for the life of the system, so the Data Team extends their locks before they lapse. An entry is disposed of only after every record it describes has been.

**Provenance at each point of use, from Phase 2.** *Traces to DA-1.3.3.* Every record's origin is in the provenance ledger from ingest. Each point of use in [`consumers.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/consumers.yaml) asks [`verify_use.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/verify_use.py) before it reads a record. A record verifies only when all four of the following conditions hold at the moment it is read. First, the ledger chain verifies, including every signature. Second, the record's first entry is its ingest from a registered feed that may land in its store. Third, each later step takes the previous step's output as an input. Fourth, the object's current hash is the last entry's output. Where a record fails any of them, the point of use blocks it or flags it as the table sets, and logs the decision for the Data Team. Federated updates are checked from Phase 3, when that feed starts.

| Point of use | Unverified provenance | Why |
|---|---|---|
| Training snapshots | Blocks | Data of unknown origin must never train a model |
| Partner releases, through the partner API | Blocks | An unverified record must never reach a partner |
| The cross domain transfer to the IL6 enclave | Blocks | The enclave trusts what KESTREL sends |
| Federated updates from aircraft | Blocks | An unverified update could poison the aggregate |
| Analyst workbenches | Flags, and shows the record as unverified | Blocking live mission data would cost more than the risk |
| The report index for the LLM analyst assistant | Flags, and marks the content untrusted in the prompt | The assistant still needs recent reports |

**Anomalous access, from Phase 2.** *Traces to DA-1.4.1 and DA-1.4.2.* Defender for Storage, Defender for SQL, and Defender for open-source relational databases watch the cloud data services in every spoke subscription. Splunk Enterprise Security watches StorageGRID's audit logs and the report index's logs. The [data service threat detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/threat-detection.yaml) names what watches each store in the discovery scope. The analytics alert on each of these:

- One identity reading more than ten times its usual daily volume from any zone
- An export from a zone outside the named release paths
- A role assignment, database grant, or bucket policy change on a data store, outside the pipeline
- Access from a spoke, host, or identity that has not reached that zone in the last 30 days
- Any request that crosses the payload vendor split, even if it is denied

**Thresholds.** An identity's usual daily volume is its average over the last 30 days, which a daily Splunk report rebuilds. The first 30 days of a zone's records are its baseline period. During it, an identity with fewer than 30 days of history is held to the zone's average rather than its own, so a new analytics workload does not flood the queue. The register, the detections, and this section hold the same numbers, and a check in the Validate infrastructure workflow fails when they differ. A change to a threshold is a merge request the Security Team and the Data Team lead approve.

**Investigating a finding.** *Traces to DA-1.4.3.* The CSSP triages each alert, and the store's data owner joins the investigation. The IRP, Section 2, lists the evidence collected before a finding closes and sets when an alert becomes an incident.

---

## 3. Insider Risk Monitoring

*Traces to DA-1.5.2.*

**Scope.** The PSO and program counsel set this scope with the Data Team. Monitoring covers only what users do on KESTREL systems.

- Data access and exports
- DLP events
- Privileged actions
- Sign-ins at unusual times or from unusual places

It never covers personal accounts, devices KESTREL does not own, or the content of a person's communications. All users are told of it in their access agreement.

**The score.** Each identity's data access is scored each day against its own 30-day history and against its peers, the other identities reading the same zone. The [scoring register](https://github.com/jessestarkey/Kestrel/blob/main/infra/dlp/insider-risk.yaml) holds five indicators, each a staging pattern that tends to precede exfiltration:

| Indicator | Weight |
|---|---|
| Reads above ten times the identity's own daily average | 30 |
| Reads above five times the average of its peers in the same zone | 20 |
| Any zone read between 2200 and 0500 UTC | 10 |
| A request a zone refused, which means a read outside the identity's scope | 25 |
| A DLP warning or block on any release path | 15 |

**Threshold.** 60. A score at or above it is a lead for the Security Team lead, who refers it to the PSO. A score is never a finding on its own, so it raises no Enterprise Security finding that every analyst would see.

**The record.** Splunk keeps each user's score and the events behind it for one year. A record referred to the PSO is kept as the PSO's case requires.

**Who may see a score.** The Security Team lead, the ISSM, and the PSO. The insider risk view opens only to their role, and no manager sees a score unless the PSO decides to share it in a case.

---

## 4. Rights Management and Release Review

*Traces to DA-1.6.1 to DA-1.6.3, DA-1.7.1, and DA-1.7.3.*

**Rights by document type.** Purview Information Protection, in KESTREL's Microsoft 365 DoD tenant, wraps documents that leave KESTREL. The record's own releasability decides it, never the author, under the [rights register](https://github.com/jessestarkey/Kestrel/blob/main/infra/dlp/rights.yaml).

| Document | Wrapped | Rights granted |
|---|---|---|
| Report released to a partner nation | Yes, limited to that nation | View, and print with a watermark. No copy, forward, or edit. Offline access for 7 days. Expires on the foreign disclosure officer's terms, at most 365 days after release. |
| Machine-readable detections released to a partner | No. The partner's systems consume them under the release review and the memorandum of agreement. | Not applicable |
| Any document inside KESTREL | No. The access policy in Section 1 protects it. | Not applicable |

**Binding the rights.** Each nation has its own sensitivity label, made from one template when its memorandum of agreement is signed. A row 4 record released REL TO a nation takes that nation's label when the partner API's release job wraps it. Any other record, or a nation with no label, is refused rather than released unwrapped. Partner reports go out as Word documents only, because Microsoft's track and revoke covers Office files only and encrypted PDFs do not open across clouds. The tenant key stays Microsoft-managed, inherited with the tenant, as the KMP records.

**Withdrawing a release.** The foreign disclosure officer may withdraw any release, and the Security Team revokes it with the AIPService cmdlets under the release job's issuer. A revoked file stays readable offline until its 7-day window lapses, so the window is also the revocation gap. Expiry needs no one to act. Each quarter, the Security Team wraps two test reports with a test label, revokes one, lets the other expire, and confirms a test recipient can open neither. The results go into the [exercise record](https://github.com/jessestarkey/Kestrel/blob/main/infra/dlp/rights-exercises.yaml).

**Release datasets.** *Traces to DA-1.7.1.* KESTREL releases no datasets outside the program today. Partner products and IL6 baselines are released under their own reviews. Every CCSD row nonetheless has its release decision in advance, held in [`release.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/release.yaml) and [generated](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/plans.py) into the table below. A row with no technique on record cannot be released, so a new row needs its decision here first. Where a row holds imagery or text of people, it uses the technique the privacy officer approved for dev/test data in the AISP, rather than a second one. Free text, imagery, and geospatial detail are the likeliest paths to re-identification, so each releasable row treats all three.

<!-- release-tiers:start -->
| CCSD row | Released as a dataset | Data | Technique | Parameters | Utility floor |
|---|---|---|---|---|---|
| 1 | Yes | Imagery | Blurring or cropping people, as the AISP sets for imagery copied into dev/test data or a partner release | Every person the person-detection model finds at a confidence of 0.30 or above is blurred with a kernel no face survives, or cropped out. A Data Team reviewer does this until the model is certified in Phase 3 | Vehicles, equipment, and terrain stay clear, and the cloud detection model's mean average precision on the blurred test set stays within 2 points of the unblurred set |
| 1 | Yes | Collection metadata | Generalization | Sensor position and target coordinates rounded to 0.01 degree, and times to the hour | Region and time of day stay usable for training a partner's detector |
| 2 | Yes | Detections | Removal and masking | Every detection of the person class is removed, with its image chip | Every vehicle, equipment, and structure detection is kept with its class and confidence |
| 2 | Yes | Detection coordinates | Generalization | Rounded to 0.01 degree, and times to the hour | Detections can still be grouped by region and day |
| 3 | Yes | Report text | Removal and masking, as the AISP sets for free-text fields in training records, such as analyst corrections and annotations | Presidio replaces PERSON, EMAIL_ADDRESS, PHONE_NUMBER, US_SSN, and the DoD ID number with the entity type, at a score of 0.5 or above | Labels, timestamps, and object classes are kept, and no more than 1 in 100 sampled records loses a label to a false positive |
| 3 | Yes | Places named in reports | Generalization | Coordinates and grid references rounded to 0.01 degree, and street addresses removed | Labels, times, and places at district level are kept |
| 4 | No | All | Not released. Partner releases are products under the foreign disclosure officer's own review, not datasets | Not applicable | Not applicable |
| 5 | No | All | Not released. Collection requests and mission plans would reveal where and when KESTREL collects | Not applicable | Not applicable |
| 6 | No | All | Not released. Command and control data is never released, since it protects the command link | Not applicable | Not applicable |
| 7 | Yes | Training imagery | Blurring or cropping people, as the AISP sets for imagery copied into dev/test data or a partner release | Every person the person-detection model finds at a confidence of 0.30 or above is blurred with a kernel no face survives, or cropped out. A Data Team reviewer does this until the model is certified in Phase 3 | Vehicles, equipment, and terrain stay clear, and the cloud detection model's mean average precision on the blurred test set stays within 2 points of the unblurred set |
| 7 | Yes | Annotations and corrections | Removal and masking, as the AISP sets for free-text fields in training records, such as analyst corrections and annotations | Presidio replaces PERSON, EMAIL_ADDRESS, PHONE_NUMBER, US_SSN, and the DoD ID number with the entity type, at a score of 0.5 or above | Labels, timestamps, and object classes are kept, and no more than 1 in 100 sampled records loses a label to a false positive |
| 8 | No | All | Not released. Trained models leave only through Certification to Field and the IL6 baseline review, not as datasets | Not applicable | Not applicable |
| 9 | No | All | Not released. Source code is released only under the program's own software release process | Not applicable | Not applicable |
| 10 | No | All | Not released. Signed releases go to the fleet and the IL6 enclave under their own reviews | Not applicable | Not applicable |
| 11 | No | All | Not released. Configuration baselines would map the boundary for an attacker | Not applicable | Not applicable |
| 12 | No | All | Not released. Credentials and security configuration are never released | Not applicable | Not applicable |
| 13 | No | All | Not released. Key material is never released | Not applicable | Not applicable |
| 14 | No | All | Not released. Security telemetry goes only to the cyber defense service provider, under its agreement | Not applicable | Not applicable |
| 15 | No | All | Not released. Account records are released only as the Privacy Act and the system of records notice allow, never as a dataset | Not applicable | Not applicable |
| 16 | Yes | Maintainer names and notes | Removal and masking, as the AISP sets for free-text fields in training records, such as analyst corrections and annotations | Presidio replaces PERSON, EMAIL_ADDRESS, PHONE_NUMBER, US_SSN, and the DoD ID number with the entity type, at a score of 0.5 or above | Labels, timestamps, and object classes are kept, and no more than 1 in 100 sampled records loses a label to a false positive |
| 16 | Yes | Airframe and part identifiers | Generalization | Tail numbers replaced with a release-specific index, and dates to the month | Failure modes, part types, and flight hours are kept for reliability analysis |
| 17 | No | All | Not released. A backup copy is released only as its source row allows, never as a copy | Not applicable | Not applicable |
| 18 | No | All | Not released. Service desk records are not released, since their free text cannot be de-identified with confidence | Not applicable | Not applicable |
<!-- release-tiers:end -->

**Releasing a dataset.** A [release gate](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/release.py) decides each release manifest, and it refuses a release unless six conditions hold. First, every row in the dataset is releasable. Second, the techniques applied are the ones its row sets. Third, the basis for disclosure is recorded, stating why the technique and parameters suffice for this recipient. Fourth, a motivated-intruder re-identification test is filed. Fifth, every record's provenance is verified at the partner-release point. Sixth, the privacy officer and the foreign disclosure officer each approved before release. Text is de-identified with Presidio, using the program's own recognizer for the DoD ID number alongside Presidio's own.

**Publicly accessible content.** *Traces to DA-1.7.3.* KESTREL's only public content is its scope listing on the DoD Vulnerability Disclosure Program. The program manager designates the PMO ISSE as the only poster, after the public release, OPSEC, and foreign disclosure briefing. Every item passes the OPSEC program manager's review and the foreign disclosure officer's review before it is posted or changed. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/check_public.py) scans each item for CUI markings, private addresses, internal host names, cloud identifiers, aircraft or payload detail, and the names of program staff. The PMO ISSE rechecks every posted item each year, and removes anything nonpublic found, recording what was removed in the [register](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/public-content.yaml).


---

## 5. Retention, Minimization, and Encryption Requirements

*Traces to DA-1.9.2, DA-1.9.3, and DA-2.1.1.*

**How it is kept.** The retention schedule and the minimization rules are kept in [`tools/dmp/dmp.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/dmp/dmp.yaml), and the tables below are [generated](https://github.com/jessestarkey/Kestrel/blob/main/tools/dmp/wiki.py) from it. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/dmp/check.py) in the Validate infrastructure workflow holds the file to the CCSD and to the records schedules it cites. It fails when an information type has no entry, or when a GRS item carries the wrong disposition authority or a shorter period than NARA sets. It also fails when a type holding personal information lacks the privacy officer's approval.

**Retention and disposition.** Each of the CCSD's 18 information types has one or more record classes. Each class names how long it is kept, how it is disposed of, and the schedule that governs it. The intelligence mission leads approve the periods for mission data, the privacy officer approves every type that holds personal information, and the owner the CCSD names approves the rest. Object Lock holds each record until its period ends.

Four kinds of schedule govern the classes:

1. **A General Records Schedule item.** NARA's GRS covers KESTREL's security, access, and technology management records. The items cited here were checked against GRS 3.1 (Transmittal 30, November 2019) and GRS 3.2 (Transmittal 33, January 2023). GRS 3.2 item 036 sets 30 months for cybersecurity event logs under OMB M-21-31. That memo does not bind national security systems, but the item allows them to use it, so KESTREL adopts it.
2. **The parent component's schedule.** GRS 3.2 does not cover system data or content, so mission data falls under the component's own NARA-approved schedule. The item names here are Notional until the component records officer confirms each one. Until then, no class under them is disposed of.
3. **Another plan.** Where another governing plan sets the period, the table points to it, so the two cannot disagree.
4. **Not a record.** Credentials and key material are operational, and the records of each action on them are kept elsewhere.

<!-- retention:start -->
| Row | Data | Record class | Kept for | Disposition | Governing schedule | Approved by |
|---|---|---|---|---|---|---|
| 1 | Raw sensor collection | Raw collection in each mission team's zone | 5 years after collection | Deleted with every version purged | Notional component schedule (Notional, pending the records officer) | Intelligence mission leads, Privacy officer |
| 2 | Processed sensor products and detections | Processed products and detections | 10 years after creation | Deleted with every version purged | Notional component schedule (Notional, pending the records officer) | Intelligence mission leads |
| 3 | Analyst reports and corrections | Finished reports and their corrections | The life of the system | Transferred to the component | Notional component schedule (Notional, pending the records officer) | Intelligence mission leads |
| 4 | Released intelligence to partners | The release record and KESTREL's copy of each release | The life of the system | Transferred to the component | Notional component schedule (Notional, pending the records officer) | Intelligence mission leads |
| | | Wrapped copies held by partners | The foreign disclosure officer's terms | Expires under rights protection | Data Management Plan Section 4 |  |
| 5 | Collection requests and mission plans | Collection requests and approved mission plans | 3 years after the mission | Deleted with every version purged | Notional component schedule (Notional, pending the records officer) | Intelligence mission leads |
| 6 | UAS command and control | Command and control telemetry and flight logs | 3 years after the flight, or longer while a safety investigation holds them | Deleted with every version purged | Notional component schedule (Notional, pending the records officer) | Operations lead |
| 7 | Model training data | Training snapshots and curated corpora | While any certified model traces to it | Deleted with every version purged | AI/ML Security Plan | ML lead Ingrid Solberg, Privacy officer |
| 8 | Trained models and model lineage | Models, lineage, and model cards | As the AISP sets | Deleted with every version purged | AI/ML Security Plan | ML lead Ingrid Solberg |
| 9 | Source code, infrastructure as code, and pipeline definitions | Repositories and their history | 5 years after the system is superseded or retired | Archived with the repository | GRS 3.1 item 030, DAA-GRS-2013-0005-0005 | Chief engineer Ruth Castellanos |
| 10 | Signed releases and baselines | Release manifests and the release gate's decision records | 5 years after the system is superseded or retired | Archived with the repository | GRS 3.1 item 030, DAA-GRS-2013-0005-0005 | Chief engineer Ruth Castellanos |
| | | Release images in the registry | As the ASP's registry retention sets | Deleted with every version purged | Application Security Plan Section 5 |  |
| 11 | Configuration baselines and infrastructure state | Baselines, state, and change records | 5 years after the system is superseded or retired | Archived with the repository | GRS 3.1 item 030, DAA-GRS-2013-0005-0005 | Chief engineer Ruth Castellanos |
| 12 | Credentials and security configuration | Credentials, secrets, and certificates | Until replaced or revoked | Revoked and destroyed | Not a record: a credential is operational material | ISSM Marcus Oyelaran |
| | | Security configuration and its documentation | 1 year after the system is superseded or retired | Archived with the repository | GRS 3.2 item 010, DAA-GRS-2013-0006-0001 |  |
| 13 | Command link and root signing key material | Datalink keys and root signing keys | As the KMP sets | Zeroized | Not a record: key material is operational | ISSM Marcus Oyelaran |
| 14 | Security telemetry and audit records | Security event logs | 30 months, 12 searchable and 18 archived | Deleted with every version purged | GRS 3.2 item 036, DAA-GRS-2022-0005-0002 | ISSM Marcus Oyelaran |
| | | Alert and incident records | 3 years after all follow-up actions are complete | Deleted with every version purged | GRS 3.2 item 020, DAA-GRS-2013-0006-0002 |  |
| 15 | User identity and authentication records | Accounts, profiles, and group memberships | 6 years after the account is terminated | Deleted with every version purged | GRS 3.2 item 031, DAA-GRS-2013-0006-0004 | ISSM Marcus Oyelaran, Privacy officer |
| 16 | Fleet and ground equipment maintenance records | Aircraft and ground equipment maintenance histories | The life of the aircraft or equipment plus 3 years | Deleted with every version purged | Notional component schedule (Notional, pending the records officer) | Operations lead |
| | | Data center and IT maintenance records | 3 years after the activity is completed or superseded | Deleted with every version purged | GRS 3.1 item 020, DAA-GRS-2013-0005-0004 |  |
| 17 | Backup and archive copies | Backup sets | As the CP sets for each recovery objective | Cryptographic erase | Contingency Plan Section 4 | ISSM Marcus Oyelaran |
| 18 | Service desk records | Tickets and service requests | 3 years after the ticket closes | Deleted with every version purged | GRS 3.1 item 020, DAA-GRS-2013-0005-0004 | IT Operations lead, Privacy officer |
| | | Change records | 5 years after the system is superseded or retired | Archived with the repository | GRS 3.1 item 030, DAA-GRS-2013-0005-0005 |  |
| | | Access requests and approvals | 6 years after the account is terminated | Deleted with every version purged | GRS 3.2 item 031, DAA-GRS-2013-0006-0004 |  |
<!-- retention:end -->

**Disposition methods.** Each class names one of these methods. Media Protection carries out the ones that sanitize media, and the [Media Protection Procedures](Media-Protection-Procedures) name the same NIST SP 800-88 Rev. 2 method for each, so a disposition never names only "delete."

<!-- disposition:start -->
| Method | What it does | NIST SP 800-88 Rev. 2 method |
|---|---|---|
| Deleted with every version purged | Deleted when its lock ends, with every object version purged. Media leaving service later is sanitized under Media Protection Section 3. | None, no media is sanitized |
| Purged on site | Purged on site with Blancco, verified, and recorded on a signed certificate of sanitization before the media is reused inside KESTREL. Media leaving KESTREL is destroyed. | Purge |
| Destroyed | Purged, then shredded on site, with a signed certificate of destruction naming the media's serial number. | Destroy |
| Cryptographic erase | The backup set's key is destroyed, which leaves every copy unreadable, under the KMP. | Purge |
| Zeroized | Zeroized in the HSM or crypto module under the KMP, and the module destroyed at its end of life. | Purge |
| Revoked and destroyed | Revoked at its source and deleted from every vault, under the KMP and the AMP. | None, no media is sanitized |
| Transferred to the component | Transferred to the component records center or the National Archives as its schedule directs, then deleted from KESTREL. | None, no media is sanitized |
| Archived with the repository | Archived read-only with the repository when the system is retired, then deleted when its period ends. | None, no media is sanitized |
| Expires under rights protection | The wrapped partner copy expires on the foreign disclosure officer's terms, and KESTREL's record copy follows its own class. | None, no media is sanitized |
<!-- disposition:end -->

Incident evidence follows the IRP's retention terms. A litigation hold, an investigation, or a safety investigation suspends any disposition here until it is released. The evidence repository keeps its artifacts under GRS 3.2 items 010 and 020 as well, and the check confirms it cites them the same way.

**Minimization.** KESTREL collects and keeps only what a stated purpose needs. Each rule below states what may be collected and kept, rather than what must be deleted later. Test, training, and research copies are watched most closely, since production extracts land there with weaker controls. The privacy officer approves every rule that touches personal information. Incidental imagery of people is the only personal information in mission collection, and KESTREL collects no Social Security numbers.

<!-- minimization:start -->
| Purpose | CCSD rows | Collected | Kept | Approved by |
|---|---|---|---|---|
| Intelligence collection against approved collection requests | 1, 2 | Only what an approved collection request covers, over the requested area and time | Incidental imagery of people only where a detection task needs it, never indexed by person | Privacy officer |
| Model training, testing, and research | 7 | Snapshots drawn from verified collection, with no identifying text | No imagery of people unless the AISP's privacy requirements allow it, and then blurred or cropped | Privacy officer |
| Signing in and administering access | 15 | The DoD ID number, name, organization, role, and certificate from the CAC or ECA credential | No Social Security number, birth date, or home contact detail | Privacy officer |
| Service desk support | 18 | The requester's name, organization, and work contact, and what the request needs | No personal information in ticket text beyond the requester's work identity | Privacy officer |
| Security monitoring | 14 | Events with the user, action, object, result, and source, as Application/API Logging sets | No record content, secret, or token in an event | ISSM Marcus Oyelaran |
<!-- minimization:end -->

A new purpose, or a new kind of personal information, is a revision to this plan before any collection starts.

**Test data in lower environments.** *Traces to AP-3.1.1 and AP-3.1.2.* Dev, test, and stage clusters run on sanitized or synthetic data, under the [test data register](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/testdata.yaml). The Data Team builds each sanitized set inside the owning team's zone, so the vendor split holds, and it reaches that team's dev/test spoke only over F23. Each field is treated by its class, and the privacy officer approves each technique once:

| Field class | Treatment |
|---|---|
| Identifiers | Replaced by a keyed HMAC-SHA-384 token, so a value keeps one token in every table and joins still work |
| Free text | Run through the same Presidio settings that de-identify released datasets |
| Times and locations | Generated from the column's own distribution, since a shifted value is easy to undo |
| Frames that may show a person | Blurred or cropped first, as the privacy baseline requires, or refused |

A field the set does not classify never leaves the zone. Each set is rebuilt weekly, so it follows schema changes. The Platform dev/test spoke uses synthetic data only.

Live data enters a preproduction environment only under a recorded approval in the [live data register](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/live-data.yaml). A request arrives as a Live Data Use Request in the service desk. The ISSO confirms the receiving environment's controls, and the privacy officer and the owning zone's intelligence mission lead decide it. An approval names the data, the environment and the controls it relies on, the retention, and the disposal of the data and every derived copy. It expires within a year, and the ISSO verifies disposal before the record closes. Refusals are recorded too. ML Dev/Test is the one standing approval, LDA-2028-001, for the training data F18 releases. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/testdata.py) fails when a dev/test spoke has no entry, a set is built outside its team's zone, or an approval relies on a control its environment lacks or has expired.

**Encryption by label.** *Traces to DA-2.1.1 to DA-2.1.3.* Each label maps to one of four tiers, held in the [label-to-encryption mapping](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/label-encryption.yaml). Every algorithm is AES-256, which CNSA 2.0 allows, and each tier draws its keys from the customer-managed tier the KMP sets for its rows. Row 13 never sits in a store, since it is held only in the HSMs.

| Applies to | Granularity | Algorithm | Keys |
|---|---|---|---|
| Records in a data lake zone or the shared reports bucket | Object | AES-256 | One zone key per zone, and one per team's prefix in the shared reports bucket, from the nShield HSMs |
| Personal fields, and mission content another team administers, in KESTREL-built databases | Column | AEAD_AES_256_CBC_HMAC_SHA_256 | The owning spoke's column master key, under Always Encrypted |
| The service desk platform's database, whose queries column encryption would break | Database | AES-256 | Customer-managed, through transparent encryption |
| Every other store | Volume or service | AES-256 | Customer-managed, as the KMP's key ownership table sets |

**Applying it at write.** A record's labels select its zone key among the keys of the bucket it is written to. Every pipeline asks [`zone_encryption.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/zone_encryption.py) before it writes, and supplies the selected key on the request. A record that selects no key in its destination is refused, so a record labeled for one vendor cannot land in the other vendor's zone. A relabel copies the object in place under the key its new labels select, so protection does not wait for the scan. A column holding personal or mission content takes Always Encrypted in the database's migration, and a check fails a column register entry that leaves one out.

**Scanning.** The [encryption scan](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/encryption_scan.py) heads every object with the key its place holds and reads its labels back, and compares each encrypted column with the column register. It reads heads only, never an object's body, as the read-only catalog identity, and its reads are logged like any privileged read of the zones. An object under another key, or under none, written before enforcement began is the remediation backlog. One written afterward is an enforcement failure, which goes to the Data Team as a finding.


---

## Appendix: Reference Data

**DLP Rule Set and Exception Process** *(DA-1.5.1 and DA-1.5.3)*: Data leaves KESTREL only by named paths, so the rules sit on each one. Label rules come first, since labels survive reformatting and copying, and pattern rules catch unlabeled residue, such as the program's own markings and terms. The rule set is held in [`infra/dlp/rules.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/dlp/rules.yaml), and each enforcing component asks [`decide.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/dlp/decide.py) for every item.

| Rule | Path | What a violation is | Mode |
|---|---|---|---|
| DLP-L01 | partner-api | A record whose releasability does not name the requesting nation | Block |
| DLP-L02 | partner-api | A record outside released intelligence to partners, CCSD row 4 | Block |
| DLP-L03 | cds-gateway | A baseline member with a missing label, or a row outside the baselines CDS-R01 and CDS-R02 carry | Block |
| DLP-L04 | zone-release | A released record missing a required label, which the receiving zone could not protect | Block |
| DLP-P01 | source-push | A CUI banner or portion marking with a dissemination control, such as CUI//NOFORN, in a pushed file outside the documentation paths | Monitor |
| DLP-P02 | source-push | A program codeword or source name from the dirty word list in a pushed file | Warn |
| DLP-P03 | source-push | A secret in a push | Block |
| DLP-P04 | cds-gateway | A dirty word, or a marking above the transfer's, in any member | Block |
| DLP-P05 | partner-api | A program codeword or source name in a released product's text | Block |
| DLP-P06 | cssp-feed | A CUI marking in a telemetry event, which means record content reached an event | Monitor |
| DLP-C01 | vdi-desktops | A download, drive mapping, or clipboard copy out of a desktop | Block |

A new rule starts in monitor mode and moves to block once its false positive rate over 30 days of decisions is 2 percent or less. Bulk reads across zones are raised by the data access analytics in Section 2.

An exception is requested in the service desk as a DLP Exception Request, naming the rule, the item, and the reason. The zone's data owner and the Security Team approve it, and it expires within 30 days.

---|---|---|
| The partner API | A record not releasable to the requesting nation | Blocked, and the foreign disclosure officer is told |
| The cross domain transfer gateway | A record outside the transfer's approved types | Blocked, and the Security Team is alerted |
| GitLab pushes | Mission data or a secret in a push | Blocked before it reaches a branch performer laptops can clone |
| VDI desktops | A download or clipboard copy out of the desktop | Blocked |
| Bulk reads across zones | Reads outside a team's usual pattern | Alerted in Splunk Enterprise Security |

An exception is requested in Jira with the reason. The zone's data owner and the Security Team approve it, and it expires after 30 days.

---

## Approval

*Traces to DA-1.9.4.*

**Approved By:** The Configuration Control Board, chaired by the chief engineer, approved version 1.0 in [CCB-2027-104](Configuration-Control-Board-Decision-Log). Before it did, the intelligence mission leads approved the retention periods for their data, and the privacy officer approved the handling of personal information and every minimization rule (Notional). The Security Team reviewed the plan against the SADD's Data design. Rules marked from Phase 2 or Phase 3 take effect when their components arrive.

**Circulated To:** the Data Team, the mission teams, the ML Team, the Platform Team, the Security Team, the privacy officer, the foreign disclosure officer, the PSO, and the component records officer.

**Approval Date:** 2028-05-12.

**Stored In:** KESTREL's Confluence, in the governance space, which only KESTREL's staff can read. The page's version history is the record of each revision.

**Distribution:** A live copy of the plan is CUI, since it shows where KESTREL's data sits and how it is protected, and this copy is notional and unclassified. A live copy goes to the roles above, the SCA, and the AO, and leaves Confluence only as an export marked CUI.

**Modification Rights:** Only the Data Team lead edits the page. A change to a retention period, a minimization rule, or a schedule citation goes through the same approvers as the first version. It takes effect once the Configuration Control Board approves it and its version history row is added.

---

## Periodic Review and Revision

*Traces to DA-1.9.5.*

**Review Cadence:** Annually, as a floor. Each review compares every section with what is built, checks the retention schedule and minimization rules against the CCSD and the data KESTREL actually holds, and records its findings beside DA-1.9.5's evidence. The first review was held in July 2028, early in Phase 2, and the next is due by 2029-05-12, a year after version 1.0's approval.

**Revision Triggers:**
- A new payload vendor, data source, or information type
- A first dataset release outside the program
- A change to the DLP, rights protection, or discovery tools
- A planned feed in the source register becoming active
- A change to a records schedule or other governing requirement, including the component records officer's confirmation of a schedule item
- A finding that a retention period, a technique, or a minimization rule no longer matches what KESTREL holds
- A product substitution recorded in the Security Implementation Plan, for any product this document names
