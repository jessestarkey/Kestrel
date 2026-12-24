> **Notional system.** KESTREL is fictional. This page stands in for a governing plan in KESTREL's self-hosted Confluence. Its names, thresholds, and decisions are invented to show a completed Application Security Plan.

# KESTREL Application Security Plan (ASP)

This plan sets how KESTREL's software is taken in, designed, written, reviewed, released, and protected once it runs. It gathers the Application focus area's standing decisions in one place. The teams that build software and the pipeline that gates it then read the same rules. It carries out the design decisions in the [Application](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/05-application.md) section of the SADD. It names the products that enforce them. The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/05-application.md) is the record of each product selection, and a substitution there revises this plan.

**NIST Control Mapping:** SA-15 (partial), held through AP-6.1, for the review of the whole secure development process as one package. Each outcome this plan draws from holds its own slice of SA-15.

> **Phasing.** This plan is approved in Phase 1, since its thresholds gate the first releases. Some of its rules govern work that starts later. Adversarial code review, the approved library set, registry cleanup, and vulnerability disclosure start in Phase 2. Runtime protection starts in Phase 4. A rule marked "from Phase 2" or "from Phase 4" takes effect then.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| ASP Version | 1.25 |
| Date | 2029-06-22 |
| Prepared By | PMO ISSE, with the Platform Team for the pipeline sections, reviewed by the Security Team |
| Approved By | Configuration Control Board, chaired by the chief engineer |
| Source SADD Version | 1.0 |
| Source SIP Version | 0.17 |
| Classification / Handling | CUI |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-25 | PMO ISSE | Initial draft for Configuration Control Board review |
| 0.2 | 2027-11-04 | PMO ISSE, with the Platform Team | Added Go to the package sources and the reserved internal package names to Section 3 |
| 1.0 | 2027-11-06 | PMO ISSE | Aligned the cryptography requirement and the transport baseline with KMP Section 1 after the Security Team's review, and approved by the Configuration Control Board |
| 1.1 | 2027-11-13 | PMO ISSE, with the Platform Team | Pointed the appendix's Runtime Configuration Baseline to its versioned file, with what enforces each setting |
| 1.2 | 2027-11-15 | PMO ISSE, with program counsel for the licenses | Stated the license and provenance criteria as thresholds the dependency review gate evaluates, with what checks each |
| 1.3 | 2027-11-26 | PMO ISSE | Moved intake to Jira Service Management, asked the threat modeling methodology's checklist items at intake, and added review, approval, and routing to Section 1 |
| 1.4 | 2027-12-08 | PMO ISSE, with the Platform Team | Added SBOM generation, storage, and distribution to Section 3 |
| 1.5 | 2027-12-23 | PMO ISSE | Brought the threat modeling methodology and its asset libraries into the program repository, and added rigor scoping, the threat model register, and the design gate check to Section 2 |
| 1.6 | 2027-12-23 | PMO ISSE | Generated one asset for each resource the infrastructure code declares, with a trace to its declaration, in Section 2 |
| 1.7 | 2028-01-02 | PMO ISSE | Asked at intake which APIs an application exposes and calls, required the schema of each exposed API, and routed APIs to testing, the runtime API inventory, and logging in Section 1 |
| 1.8 | 2028-01-10 | PMO ISSE | Opened each application record at intake, completed it at release, and set its values from the tagging framework, in Sections 1 and 5 |
| 1.9 | 2028-01-10 | PMO ISSE | Stated in Section 5 that an application's mission criticality can differ from where it runs, and that AI records take the AI/ML Security Plan's rating |
| 1.10 | 2028-01-30 | PMO ISSE | Took add-ons into intake in Section 1, with a field naming the product each extends, for SABER v2.0's change to AP-1.2.1 |
| 1.11 | 2028-03-01 | PMO ISSE, with the Platform Team | Added install script suppression, malware scanning and quarantine, base image lineage, IaC scanning with its misconfiguration baseline, and the network policy gate to Section 3, and the network policy setting to the appendix. Added pipeline credentials to Section 3, and the branch protection standard, the approval record, separation of duties, and release bundle integrity to Section 5 |
| 1.12 | 2028-03-27 | PMO ISSE, with the Platform Team | Recorded the secure coding standard as a checked file, added the unbounded C string functions to the prohibited list. Added error handling, build hardening with its binary check, container hardening, and the hardening waiver register to Section 3 |
| 1.13 | 2028-05-12 | PMO ISSE, with the Platform Team | Added the application security requirements baseline, its control trace, and a traceability appendix to Section 2, and secret scanning to Section 3. Added the release risk model, the go/no-go gate, and its override rule to Section 5 |
| 1.14 | 2028-07-18 | PMO ISSE, with the Platform Team | The first annual review. Added finding-to-backlog conversion and security champions to Section 2, and SBOM enrichment, exploitability statements, and signed templates to Section 3. Added the ASD STIG gate, branch protection reporting, and the runtime baseline check to Section 5 |
| 1.15 | 2028-08-05 | PMO ISSE, with the Platform Team | Added threat model staleness to Section 2 and the paved road to Section 3 |
| 1.16 | 2028-08-24 | PMO ISSE, with the Platform Team | Added the package quarantine window, base image staleness, and network policy changes to Section 3, STIG risk tracking, deployment inventory, and registry retention to Section 5, and runtime secrets to Section 6 |
| 1.17 | 2028-09-11 | PMO ISSE, with the Platform Team | Added evidence collection, freshness tracking, and export to Section 6 |
| 1.18 | 2028-09-29 | PMO ISSE, with the Platform Team | Added IDE security tools, external services and client-side code, adversarial code review, architecture risk tracking, and the runtime API inventory to Sections 2 to 5, and rewrote the vulnerability disclosure program in Section 6 |
| 1.19 | 2028-09-29 | PMO ISSE, with the Platform Team | Section 2 now enters design risks in the program risk register rather than a separate register, following SABER v2.0 |
| 1.20 | 2028-11-06 | PMO ISSE, with the Platform Team | Added dynamic scanning, API security testing, rollback, progressive delivery, feature flags, and the unified vulnerability dashboard to Section 5 |
| 1.21 | 2028-11-24 | PMO ISSE, with the Platform Team | Added vendor SBOM intake, correlation, and exploitability statements, and application logging, to Section 3 |
| 1.22 | 2028-12-13 | PMO ISSE, with the Platform Team | Added the capability gap assessment to Purpose and Scope |
| 1.23 | 2028-12-31 | PMO ISSE, with the Platform Team | Added Section 7, penetration testing |
| 1.24 | 2029-02-17 | PMO ISSE, with the Platform Team | Added agent tool-call records and the coding agent guardrails and credentials to Section 3, and fuzz testing to Section 5 |
| 1.25 | 2029-06-22 | PMO ISSE, with the Platform Team | Added rule-based threat model drafts, the code security assistant, AI adversarial analysis of high-risk merge requests, interactive application security testing in QA, and runtime application self-protection in monitor mode to Sections 2 to 6 |

---

## Purpose and Scope

This ASP covers every piece of software KESTREL builds or hosts inside its authorization boundary. That includes the mission teams' applications, the Data Team's ingest code, and the Platform Team's automation. It also covers the AI use cases and agents, and the COTS products KESTREL runs itself. It does not cover the provider services KESTREL inherits, though a new one still enters through Section 1. Remediation deadlines for flaws found after release belong to the Vulnerability and Patch Management Plan (VPMP). Model-specific testing belongs to the AI/ML Security Plan (AISP).

Certification to Field's Branch Protection Compliance Report (`AP-4.1`) and the Unified Vulnerability Dashboard (`AP-5.6`) check practice against this plan. The compliance report reaches the PMO ISSE each month, and the dashboard's findings reach the owning teams in Splunk.

**Capability gaps.** *Traces to AP-1.1.1 to AP-1.1.4.* The PMO ISSE assesses each team's practice against the SADD's Application outcomes each year, and again whenever the Certification to Field thresholds are reviewed. An outcome counts as operating only when the work it requires is done and running, not when a tool is bought or a document written. Outcomes the mission teams or the owning teams practise on their own are assessed for each team. Each shortfall becomes one gap in the [gap register](https://github.com/jessestarkey/Kestrel/blob/main/tools/sip/capability-gaps.yaml), naming one missing capability, its owning team, and a target date. Gaps are ranked by the outcome's Security Impact, except that a gap waits for any gap its outcome depends on. Each gap's staffing, tooling, and licensing are costed, and the program managers carry the total as a discrete application security line in the budget request. The ranked list appears in the Security Implementation Plan's AP-1.1 record, which sequences the work.

---

## 1. Application Intake and Onboarding

*Traces to AP-1.2.1, AP-1.2.2, AP-1.2.3, and AP-1.2.4.*

**One way in.** Every new application, service, agent, or COTS product enters through one intake request, the Application Intake request type in Jira Service Management. So does a major addition to an existing one, such as a new external interface or a new data source. An add-on installed into a product KESTREL already runs, such as a Splunk add-on or a Confluence app, enters the same way. The request comes before design starts or a purchase is made. The PMO ISSE approves it before any work begins. The request type is defined in [`infra/jira/intake.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.yaml), which a check holds to this section.

**What the request records.**

- What the software is for
- The owning team
- The product owner
- The spoke or host it will run on
- The payload vendor terms it falls under
- The expected delivery date
- Its API schemas, or None
- The product it is an add-on to, or None

**The fixed questions.** Every requesting team answers the same questions at intake, choosing from fixed options. Eleven are the threat modeling methodology's feature checklist items, asked word for word, so the answers carry into the threat model. The other four cover what that generic checklist cannot ask about KESTREL.

- **Users and exposure.** Who can reach it: KESTREL staff, mission partners, the public, or the internet through the access point.
- **Interfaces exposed.** Whether it offers a public or partner API, an internal or service-to-service API, GraphQL, WebSockets, a webhook receiver, search over an index, or WebRTC.
- **APIs it calls.** Whether it calls other KESTREL services, partner or outside services, or a third-party model's API.
- **Authorization boundary crossings.** Whether it exchanges data with any system outside KESTREL.
- **Cross-domain solution roles.** Whether it submits, receives, or brokers transfers through a cross domain solution, on either side.
- **Sensitive data handled.** Personal information, credentials or keys, ongoing external data feeds, or files released outside the boundary.
- **KESTREL data and contractual scope.** CUI, payload vendor A or B data, mission imagery and signals, or export-controlled technical data.
- **Reach into the fleet.** Whether it can send anything to an aircraft, a station, or a datalink.
- **AI use and model sourcing.** Whether it uses a model, and whether that model is vendor-hosted, self-hosted, trained, or fielded.
- **Agent capabilities.** Whether an AI agent in it keeps memory, calls tools or MCP servers, or runs code.
- **Called by AI agents.** Whether any AI agent can call it.
- **AI inputs and outputs.** Whether a model reads user prompts or outside content, or its output drives decisions or reaches OT.
- **Development and delivery.** Whether the team writes code, runs a pipeline, and builds images, or deploys commercial or open-source software only.
- **Vendor-hosted or SaaS components.** Whether any part runs in a vendor's service.
- **Administrative and support access.** Whether it has an administrative interface, or a vendor supports it remotely.

The answers set the threat model's rigor under Section 2 and decide whether Section 4's review applies. They are self-reported and unverified, so the checklist answers enter the threat model marked [ANSWER REQUIRED], and the threat model confirms or corrects each one. A wrong answer found later reopens the intake.

**Review and approval.** The PMO ISSE reviews each request, and sends it back to the team when an answer is missing or implausible. The PMO ISSE then approves or declines it in the workflow's approval step, which has no other way forward. Approval admits the work into the secure development lifecycle and is not an authorization decision.

**What intake starts.** On approval, an Automation for Jira rule opens linked items for the downstream work, each assigned to the product owner. Every request opens its security impact analysis (`GV-5.11`) and the application's record in Jira Service Management Assets (`AP-4.7`). The record starts in development, and nothing deploys without it. Software the team builds also opens its security requirements and its threat model. A COTS product opens its vendor risk assessment, its boundary threat model, its secure baseline, and its patching instead. An answer showing AI use opens AI use case intake as well. An exposed API opens its security testing (`AP-3.4`), its entry in the runtime API inventory (`AP-5.7`), and its logging (`DE-2.4`), and the request must attach each API's OpenAPI or GraphQL schema. The inventory compares what answers in production with those schemas. Calling other KESTREL services adds those east-west calls to the same inventory. Calling a partner or outside service opens its interconnection agreement review (`GV-5.6`), and calling a third-party model's API opens that dependency's governance (`AI-8.3`).

---

## 2. Security Requirements and Threat Modeling

*Traces to AP-1.3.1, AP-1.3.2, AP-1.3.3, AP-1.3.4, AP-1.4.1, AP-1.4.2, AP-1.4.3, AP-1.4.4, AP-1.4.5, AP-1.4.6, AP-1.4.7, AP-1.4.8, AP-2.20.1, AP-2.20.2, AP-5.1.1, and AP-5.1.2.*

**Where the requirements come from.** The PMO ISSE derives them from the controls in the AO-tailored baseline that an application implements. OWASP ASVS 5.0 Level 2 is the reference, the version the threat modeling library quotes. Level 3 applies to anything partner-facing, internet-reachable, or callable by an agent, as intake records. Each requirement enters the team's backlog as an acceptance criterion with the test named below. A product owner accepts no story until its security tests pass. The set is kept in the [requirement register](https://github.com/jessestarkey/Kestrel/blob/main/tools/requirements/requirements.yaml), and the table below is [generated](https://github.com/jessestarkey/Kestrel/blob/main/tools/requirements/wiki.py) from it.

**Control traceability.** Every control the applications implement is allocated in the register, with the requirements that stand behind it. The appendix shows the trace. The SCTM stays the record of every control in the system, and this trace is the finer grain an engineer builds against. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/requirements/check.py) reads the SCTM and fails on an allocated control outside the approved set, or on one with no active requirement. A change to the tailored baseline, or to which controls an application carries, therefore reopens the allocation before it can pass.

**What a requirement must say.** A requirement is written so that a test case follows from it directly. Each names the behavior, the limit or value, and the data it applies to. A cryptographic requirement names the algorithm, the key length, where the key comes from, and the data classes it protects, never a bare instruction to encrypt data at rest. Requirements consume the program's own services, namely Entra ID for sign-in, the policy decision service for data access, Key Vault for keys, and the shared logging library. The logging requirement points at Application/API Logging (`DE-2.4`) rather than defining an event list per application.

**The standing requirements.**

<!-- requirements:start -->
| ID | Area | Requirement | How it is tested | ASVS 5.0 | Controls |
|---|---|---|---|---|---|
| APR-001 | Authentication | Users sign in only through Entra ID or Active Directory with a CAC or ECA credential. No application keeps its own accounts, passwords, or sign-in page. | A request without a valid identity provider token is refused with 401, and SAST finds no password store, hash, or sign-in form in the code. | V6.3, V6.8, V10.5 | IA-2, IA-2(1), IA-2(2), IA-8 |
| APR-002 | Authentication | Every token is validated for issuer, audience, expiry, and a signature by the identity provider's published keys. A token signed with none, HS256, or an unlisted key is refused. | Tokens with a wrong audience, an expired time, alg none, an HS256 signature, and an unknown key ID are each refused with 401. | V9.1, V9.2, V10.1, V10.3 | IA-2, SC-23 |
| APR-003 | Authentication | An administrative action, an export, or a release requires a sign-in no older than 15 minutes, checked from the token's authentication time. | The same action with a token whose authentication time is 16 minutes old is refused and redirected to sign in again. | V7.6 | IA-11 |
| APR-004 | Authorization | Access is denied by default and checked on the server for every request and every object, scoped to the caller's team and role. | A test account for each role reaches only its own team's objects, and changing an object ID in a request returns 403. | V8.2, V8.3 | AC-3, AC-6 |
| APR-005 | Authorization | Data access decisions come from the program's policy decision service, using the DMP's subject and resource attributes. The application refuses access when the service cannot be reached. | A record outside the caller's payload vendor rights is refused, and stopping the policy decision service makes every data request fail closed. | V8.2, V8.4 | AC-3, AC-4 |
| APR-006 | Authorization | Administrative functions sit on separate routes that need an administrative role from Entra ID, and are never published through the DMZ edge. | A non-administrative account gets 403 on every administrative route, and the edge returns 404 for each one. | V8.2, V13.4 | AC-6 |
| APR-007 | Authorization | An export of more than 1,000 records or 100 MB needs the export role, passes through a named release path, and is logged with its scope. | An export above either limit without the export role is refused, and one with the role appears in Splunk with its record count. | V2.3, V14.2 | AC-4 |
| APR-008 | Sessions | A session ends after 15 minutes idle and 8 hours in all, under the AMP's session lifetimes. Sign-out ends it on the server. | A session token used after 15 idle minutes, after 8 hours, or after sign-out is refused. | V7.3, V7.4 | AC-12, SC-23 |
| APR-009 | Sessions | The session is a new random token issued at each sign-in, held only in a cookie set Secure, HttpOnly, and SameSite=Strict. | The session identifier changes across sign-in, the cookie carries all three attributes, and no token appears in a URL or in local storage. | V3.3, V7.2 | SC-23 |
| APR-010 | Input | Every input is checked on the server against a schema that sets type, length, and range, and a request with an unknown field or a value outside the schema is rejected. | Fuzzed, oversized, and malformed inputs and an added unknown field each return 400 without an error trace. | V2.2, V4.1, V4.2 | SI-10 |
| APR-011 | Input | Queries bind every value as a parameter, and no input reaches a template engine, an interpreter, a shell, or a deserializer as code. | SAST finds no string-built query, eval, shell call, or unsafe deserializer, and DAST finds no injection. | V1.2, V1.3, V1.5 | SI-10 |
| APR-012 | Input | An upload is accepted only from an allowlist of types checked by content, under a size limit, scanned for malware before it is stored, and stored outside any served path under a generated name. | A file of an unlisted type, an oversized file, the EICAR test file, and a name with a path separator are each refused. | V5.2, V5.3 | SI-10 |
| APR-013 | Input | The application calls out only to hosts named in its allowlist, never to an address taken from a request. | A request that names an internal address, a metadata address, or an unlisted host is refused without a connection being made. | V1.3, V13.2 | SI-10, AC-4 |
| APR-014 | Input | Each caller is limited to a set request rate, request size, and processing time, and repeated failures are slowed and logged. | Requests above the rate limit get 429, an oversized body gets 413, and a slow request is cut off at its time limit. | V2.4, V4.1 | SC-5 |
| APR-015 | Output | Output is encoded for the context it is shown in, and rich text, Markdown, and PDF input passes an allowlist sanitizer before it is rendered. | DAST and the stored payload set find no script execution, injected markup, or reflected content. | V1.2, V1.3, V3.2 | SI-10 |
| APR-016 | Output | Browser responses carry the runtime baseline's headers, a CSP of default-src 'self' with no third-party sources, HSTS, nosniff, and frame-ancestors 'none'. CORS allows only the baseline's origins. | Every response carries the headers, and a request from an unlisted origin gets no CORS grant. | V3.4, V3.5, V3.6 | SC-18 |
| APR-017 | Output | Errors show users a generic message and a reference number, and detail goes only to the logs. | A forced error returns the generic message and its reference, and the same reference appears in Splunk with the detail. | V13.4, V16.5 | SI-11 |
| APR-018 | Logging | The application emits the events Application/API Logging (DE-2.4) defines through the shared logging library, with the user, action, object, result, source, trace identifier, and UTC time from the system clock. | Each listed event appears in Splunk during the test with every field, including a denied access and an export. | V16.2, V16.3 | AU-2, AU-3, AU-3(1), AU-8, AU-12 |
| APR-019 | Logging | Events never hold secrets, tokens, or record content, and the application has no permission to change or delete its events once written. | A scan of the test run's events finds no token, secret, or record body, and the workload identity is refused a delete on the log store. | V16.2, V16.4 | AU-9 |
| APR-020 | Cryptography | Connections use TLS 1.3 with TLS_AES_256_GCM_SHA384, or TLS 1.2 with the CNSA suites only where KMP Section 1 allows it, and mutual TLS inside the mesh. No code turns off certificate validation. | A TLS 1.1 or AES-128 handshake fails, a plaintext request fails, and SAST finds no disabled certificate check. | V12.1, V12.2, V12.3 | SC-8, SC-8(1), SC-13 |
| APR-021 | Cryptography | Personal fields and payload vendor restricted fields are encrypted with AES-256-GCM through the platform library, under a customer-managed key in the spoke's Key Vault. Other CUI relies on the store's encryption at rest under KMP key ownership. | A database read outside the application returns ciphertext for each personal and vendor field, and the key is held in Key Vault, not the application. | V11.3, V14.1, V14.2, Level 3 only | SC-28, SC-28(1), SC-12, SC-13 |
| APR-022 | Cryptography | Cryptography comes only from FIPS 140-3 validated modules through the platform libraries, with the CNSA algorithms KMP Section 1 sets, SHA-384 or SHA-512 for hashing, and the operating system's random source. No team writes its own cryptography or fixes an algorithm in code. | SAST finds no unapproved algorithm, library, random source, or hardcoded algorithm choice. | V11.2, V11.4, V11.5 | SC-13 |
| APR-023 | Cryptography | Secrets and keys are read at run time from Key Vault through the workload identity, and none sit in code, configuration, images, or environment files. | Secret detection finds nothing in the repository or image, and the workload starts only with its workload identity. | V13.3 | SC-12 |
| APR-024 | Authorization | A multi-step workflow, such as a release or a mission plan approval, is enforced on the server in order, and a step cannot be skipped or repeated by calling it directly. | Calling a later step without the earlier one, or repeating a completed step, returns 409. | V2.3 | AC-3 |
<!-- requirements:end -->

**Validation against the threat models.** The PMO ISSE checks the set against every threat model the design gate has reviewed. An abuse case in a model is met by a requirement citing its ASVS section, or is recorded as held by another outcome, such as dependency review. An abuse case keyed by a control, and each Critical or High risk category in the gate's snapshot, is recorded with the requirements or the outcome that mitigates it. The check fails on any modeled threat with neither, so a new model or a new rule finding reopens the set. Validating the Confluence model added APR-003, APR-007, APR-013, APR-014, and APR-024, which the control-derived set had missed. It also added the SSRF and PDF injection terms to APR-013 and APR-015.

**Sign-off and baseline.** The Security Team, the Platform Team lead, the mission team leads, and the ML lead review the set before it is baselined. The Configuration Control Board approves the baseline, and the register records the version, the decision, and a digest of the approved set. Every later change is recorded in the register with its summary, approver, decision, and new digest. The check fails when the set differs from its latest approved digest, so a requirement cannot change or drop out quietly. A withdrawn requirement keeps its number, its reason, and the change that withdrew it.

**The methodology.** KESTREL threat-models with Threagile, using the program's custom image. That image adds IL5 rules and a risk engine that cites MITRE ATLAS for AI. The methodology, its risk rules, and its templates live in the program repository's `threat-models` folder, imported from the threat modeling methodology at a recorded commit. The intake form's checklist questions are always compared with that copy. Each model is YAML in the same folder, built from the program's modular templates and asset libraries, never from a blank page. A team starts by reusing the closest existing model for the same kind of architecture.

**The asset libraries.** The libraries describe KESTREL's own estate, so a model copies assets that exist. Every resource the infrastructure code declares becomes its own technical asset, so each firewall, load balancer, private endpoint, vault, database server, and cluster add-on appears separately. A builder generates these assets, with the networks, clusters, namespaces, segments, and node pools, from the code and from one description per resource type in `tools/threat-models/asset-types.yaml`. Each generated asset carries a trace to the declaration it stands for, which makes the code the source of truth for every modeled resource. Components with no infrastructure code yet, such as the aircraft, ground stations, and data center hardware, stay one asset per kind and trace to the system description until the asset inventory lists each device. A check fails if any component or managed service has no library entry, or if a generated library no longer matches the code. It also fails if a trace names a declaration the code does not have, or if two entries claim one declaration.

**The tooling.** The threat model workflow runs every model on each change. It builds the custom image from the Threagile fork at the commit the threat model register pins. It then merges the model's fragments, adds the program's risk rules, runs the analysis, gates the result, and keeps the report. In the real system the image comes through Artifactory's ghcr.io mirror after its signature is verified.

**What a model contains.**

- The technical assets and the data assets they hold
- The trust boundaries and the communication links that cross them
- The risks the image finds, each with its mitigation or acceptance
- For an AI use case or agent, its models, tools, and the data each tool can reach

**Rigor.** Anything partner-facing, internet-reachable, able to act on aircraft, or callable by an agent gets the full model. Anything else may model only its data flows and trust boundaries, from a template. The intake answers decide which, by a rule the intake check holds to this paragraph. The threat model register records each intake request's required rigor, its model, and the date a pending model is due.

**The design gate.** The PMO ISSE reviews each model before building starts. Findings use Threagile's own scale, from Low to Critical, as the risk charter sets out.

| Severity | What the gate requires |
|---|---|
| Critical or High | Mitigated in the design, or accepted under Risk Acceptance Process (`RK-1.4`), before building starts |
| Elevated | A mitigation with an owner and a date, tracked in Jira |
| Medium or Low | A backlog item with an owner and a date within 180 days, tracked in Jira |

The PMO ISSE records the review in the threat model register as cleared or returned, with the run's findings kept as the gate snapshot. A returned model lists the findings left open, and building waits until each is mitigated in the design or accepted. A check holds every model's ledger to this table, so a gate cannot read cleared while a Critical or High finding is open. A COTS product's model covers the connections KESTREL builds around it, such as its sign-in, its stores, and its network path, and not the product's internals.

A change that adds an interface, data flow, external connection, or agent tool makes the model stale. The pipeline catches it at merge (`AP-2.20`).

**Architecture risks.** A design risk is a threat model finding the gate did not close by a mitigation in the design. It is accepted by the AO, or by the PMO ISSE under the standing delegation, partly mitigated while it is accepted, or deferred while the gate waits for a decision. Each one is entered in the program's [risk register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/register.yaml) (`RK-1.3`) through its architecture risk intake route, so KESTREL keeps one register. The entry points at its finding and its acceptance rather than restating them. Its architecture block adds the affected component, the disposition, and the compensating measures to the fields every entry carries. Its review date never falls after the acceptance's expiry. The entry's owner updates it when a new model or a design change touches its finding, when its acceptance is reviewed or extended, and on its review date. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_architecture.py) fails when an accepted finding in any model, or any acceptance of one, has no entry.

**Architecture risk movement.** At the end of each quarter, the PMO ISSE runs the [trend report](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/architecture_trend.py) on the register's design risks. The report goes into the register's quarterly review rather than down a second path. It shows what opened, what closed, and what is past its review date, since a static total hides whether risks are closing. The review escalates to the PMO ISSE and the AO, by triggers written in advance, any open design risk that meets one of four conditions. First, its rating is outside the band the risk appetite lets the program carry for its CCSD rows. Second, its review date has passed. Third, its acceptance expires within 30 days. Fourth, its acceptance has been extended more than once. An urgent item, such as an acceptance lapsing or a rating rising, is raised when it happens rather than held for the report.

**From finding to backlog.** Every finding the gate accepts as real leaves the model as a backlog item, unless the design mitigates it or the review rules it a false positive. The model's risk tracking names each item's ticket, owning team, and due date. An acceptance under Risk Acceptance Process names its expiration instead, and the PMO ISSE owns it until then. A Medium or Low finding is due within 180 days of its conversion, and an Elevated finding keeps the date the gate set. A [script](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/backlog.py) builds one item per ticket from every modeled application's gate run, with its owner, highest severity, due date, and findings, for import into Jira. It fails on any finding left only in the model, and lists the items past due for the PMO ISSE to raise with their owners.

**Keeping models current.** A model stays the record only while the architecture matches it. On every merge request to the program repository, a [staleness check](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/staleness.py) compares four kinds of fact at the merge request's base and head: data flows, interfaces, external connections, and each agent's tools and reach. It reads them from the system description's flow table, the flow baseline, the API definitions, the private endpoints, the interconnection agreements, and the AI use cases. It ties each change to the applications whose names it carries, by the terms in its [configuration](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/staleness.yaml). A change to a modeled application whose model the same merge request leaves untouched is a divergence. An external connection or an agent tool weighs 3, an interface 2, and a data flow 1. When an application's divergences reach 3, the merge waits until the owning team updates the model and the PMO ISSE reviews it at the design gate. Smaller divergences are listed for the model's next review. Each night the check also opens a re-review item for any model whose last gate review is more than 365 days old. Each item names the model's owning team and why it is due.

**Champions.** Each team that builds software designates one engineer as its threat modeling champion, in the [champion register](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/champions.yaml). A champion spends a tenth of their time facilitating the team's sessions and giving each model a first-pass review before the gate. Each champion takes the PMO ISSE's 16-hour workshop, then co-facilitates one model with the PMO ISSE, and is designated once that model clears its gate. The workshop is repeated every 12 months, and the PMO ISSE does the first pass for a team whose champion is still in training. A model whose intake answers show a new trust boundary, a new external interface, the most sensitive data, or an agent that acts goes to security engineering from its first session. The register names the intake answers behind each of those triggers, and the PMO ISSE decides every gate whichever path a model takes.

**Generated drafts.** *Traces to AP-1.4.6.* When the flow map adds an application, its champion may start from a draft rather than a blank page. The [generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/generate.py) reads the flow map and the asset libraries and writes a draft spec, with each allowed flow as a link and each peer resolved to its library asset. It uses no model, so no design data leaves the boundary. Every field the flow map cannot state stays marked TODO, and every peer the libraries lack is listed as unresolved. A draft sits in the drafts folder and counts as no model. The [draft gate](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/check_drafts.py) accepts it only from the team's champion or the PMO ISSE, with the corrections recorded and nothing left unresolved. The accepted spec then joins the models and the register through the design gate above, so a draft never stands in for the reviewed model.

---

## 3. Secure Coding and Dependency Standards

*Traces to AP-2.1.1, AP-2.1.3, AP-2.1.4, AP-2.1.5, AP-2.2.1, AP-2.2.2, AP-2.2.3, AP-2.2.4, AP-2.4.1, AP-2.4.2, AP-2.4.3, AP-2.4.4, AP-2.7.1, AP-2.7.2, AP-2.7.3, AP-2.8.2, AP-2.8.3, AP-2.9.1, AP-2.9.2, AP-2.11.1, AP-2.11.2, AP-2.11.3, AP-2.11.4, AP-2.14.2, AP-2.16.1, AP-2.16.2, AP-2.17.2, AP-2.23.1, AP-2.25.1, AP-2.25.2, AP-2.12.1, AP-2.12.2, AP-2.12.3, DE-2.4.1, DE-2.4.2, DE-2.4.3, DE-2.4.4, DE-2.4.5, DE-2.4.7, and DE-2.4.8.*

**The coding standard.** The [secure coding standard](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-standard/standard.yaml) holds this section's languages, prohibited patterns, required patterns, error handling rules, and build hardening as data a tool or reviewer can judge. Its pattern rules run in GitLab SAST beside GitLab's own, as High findings that hold a merge until the PMO ISSE approves it. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-standard/check.py) in the Validate infrastructure workflow holds the standard to this section, the rules, and the build template. The PMO ISSE reviews it each year against the flaw classes SAST and the penetration tests report.

**The paved road.** Every new service starts from the Platform Team's template for its language, listed in the [paved road catalog](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/paved-road/catalog.yaml). The `python-service` template already requires an Entra ID token on every route and refuses unknown fields and oversized requests. It verifies TLS 1.3 on every outbound call, hashes with SHA-384, logs JSON lines with a correlation ID, and answers errors generically, as APR-010, APR-017, APR-020, and APR-022 require. Its pipeline includes every gate a fielded service runs, at one signed template release. It depends only on the catalog's vetted libraries, each pinned to one version under an accepted license. The Go, Rust, and TypeScript templates follow by 2028-12-31, once their toolchain images and the front end sign-in pattern exist. The Platform Team reviews the catalog each quarter, bumps each pin that passes the dependency criteria, and adds defaults that recent findings call for. A check holds each template to the catalog, and each template's tests prove its defaults hold.

**Approved languages.**

| Language | Use |
|---|---|
| Go | New services and the Platform Team's automation |
| Rust | New services that parse untrusted or vendor-format data |
| Python | Machine learning, data pipelines, and agents |
| TypeScript | Web front ends |
| C or C++ | Only where a vendor SDK requires it, and always fuzzed (`AP-3.6`) |
| Java | Only where a vendor SDK requires it |

New services use a memory-safe language. A new service in C or C++ needs the PMO ISSE's approval, recorded at intake.

**Prohibited.**

- Evaluating or executing untrusted input, such as `eval` or a shell command built from it
- SQL or queries built by string concatenation
- Loading a pickled or serialized model or object from outside the program, unless ModelScan has passed it (`AI-4.7`)
- Turning off certificate or hostname checking
- MD5 or SHA-1 for any security purpose
- Secrets in code, configuration, or pipeline variables
- Rust `unsafe` blocks without a `SAFETY:` comment giving the reason and a Section 4 review
- In C and C++, the unbounded string functions `gets`, `strcpy`, `strcat`, `sprintf`, and `vsprintf`

**Required patterns.** The first version takes its patterns from ASVS and the Application Security and Development STIG, one for each flaw class KESTREL's stack produces, such as binding every query value as a parameter. Each annual review adds the flaw classes SAST and the penetration tests find most often in KESTREL's code.

**Error handling.** A user who meets an error sees a generic message and a correlation ID, never a stack trace, exception text, query fragment, file path, or internal host name. Sign-in and account recovery answer the same way whether or not the account exists. Each service catches every error at its boundary, denies the request, and sends the detail to Splunk under the correlation ID, where only the owning team and the Security Team read it. Debug modes are off in every release build. SAST rules, the security tests in Section 2, and code review check these rules.

**Build hardening.** Every build that produces native code extends the [native build template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/native-hardening.gitlab-ci.yml) for its language. C and C++ build with GCC Toolset 14 and the OpenSSF hardening guide's flags, including stack protection, fortified functions, full relocation read-only, position-independent executables, and control-flow protection. Go builds position-independent executables, and Rust's defaults already do so with relocations read-only. A job then reads each binary the build produced and fails the build when one lacks a property its language's profile requires, since a toolchain upgrade or vendored code can drop a flag silently. A target that cannot carry a property needs a hardening waiver.

**Container hardening.** Trivy checks every pushed image's configuration and its release's Kubernetes manifests against the [container hardening benchmark](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/hardening/benchmark.yaml) before signing. The benchmark is the restricted Pod Security Standard plus the runtime baseline's privilege, filesystem, and resource settings. A failed required check stops the image before it is signed, so it cannot reach production.

**Hardening waivers.** A deviation from either benchmark needs an entry in the [hardening waiver register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/hardening/waivers.yaml). Each entry names the project, the subject, and the rules waived, with its justification, compensating control, residual risk, the board decision that approved it, and an expiry no more than a year away. A waiver whose residual risk is above Very Low also needs an acceptance under Risk Acceptance Process (`RK-1.4`). The gate stops honoring a waiver on its expiry date, and the Security Team reviews the register each quarter.

**Licenses.** Program counsel settled this policy, and reviews it each year. The dependency review gate (`AP-2.8`) checks every component's license against it, from the SPDX identifiers in the [dependency criteria](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/dependencies/criteria.yaml). Only accepted licenses pass. A license counsel reviews fails until counsel decides, and then passes only under an exception for that component and version.

| Decision | Licenses |
|---|---|
| Accepted | MIT, BSD, Apache 2.0, ISC, Python Software Foundation, MPL 2.0 |
| Reviewed by program counsel | LGPL, EPL, the GPL family, and any source-available license, such as BUSL |
| Refused | AGPL and SSPL in anything KESTREL serves, and any component with no license or an unknown one |

**Provenance.** The PMO ISSE owns these criteria and reviews them every six months. A component may be used only when it meets every threshold below.

| Criterion | Threshold | Checked by |
|---|---|---|
| Source | Resolved through Artifactory from the ecosystem's approved upstream (`AP-2.7`) | Artifactory |
| Known vulnerabilities | None of High or Critical severity | Xray, at every merge request |
| Malicious versions | None that Xray reports | Xray, which also blocks the download |
| Committers | At least 2 in the last year | Xray's operational risk policy |
| End of life | Not marked end of life by its project | Xray's operational risk policy |
| Release age | Published at least 14 days before first use | The quarantine window (`AP-2.7.3`) |
| OpenSSF Scorecard | 5.0 or more for a new direct dependency | The Security Team reviewer |
| Repository age | At least 90 days for a new direct dependency | The Security Team reviewer |
| Lookalike names | Not imitating a reserved KESTREL name or a popular package | The Security Team reviewer |
| Signed release | A signature or provenance attestation where the ecosystem offers one, recorded | The Security Team reviewer |

Every change to a dependency manifest needs the Security Team's approval (`AP-2.18`), so the reviewer applies the criteria a tool cannot.

**The quarantine window.** JFrog Curation's kestrel-release-age policy blocks any package version its upstream published fewer than 14 days ago, at every package remote and before the version is cached. Most typosquatted and hijacked versions are withdrawn within days, so KESTREL is never their first consumer, at the cost of two weeks' delay on new releases. The [repositories file](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/repositories.yaml) records the policy, and a check keeps its window equal to the release age above. Container images stay outside it, since every image is pinned by digest in reviewed code. An urgent fix inside the window needs a Curation waiver for that package version. Only the Security Team, the policy's decision owner, approves one, for at most 30 days, and records it on the dependency review's merge request.

**Package sources.** Builds resolve packages only through Artifactory, one ecosystem per approved language: Go, Python, npm for TypeScript, Maven for Java, and Cargo for Rust. Each ecosystem's [repositories](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/repositories.yaml) name the one upstream it may fetch from, and the firewall allows no other. C and C++ code builds only against vendor SDKs, which enter through vendor intake.

**Reserved names.** KESTREL's own packages are published only to Artifactory, under a reserved name. These are the kestrel.mil module path for Go, a kestrel- prefix for Python and Rust, the @kestrel scope for npm, and the mil.kestrel group for Java. Artifactory refuses those names from every public index, so a build that cannot find one fails rather than taking a stranger's package. The list of internal package names is not shared outside KESTREL.

Xray and GitLab Dependency Scanning check these at every merge request. A component that fails cannot merge without an exception under Risk Acceptance Process (`RK-1.4`). The exception records the reason, the compensating measure, and a review date.

**External runtime services.** Every provider-hosted service an application calls in its request path has an entry in the [external service inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/external-services.yaml). Today those are the foundation model deployment, the report index, the managed databases and file share, the security event stream, and, from Phase 3, rights protection in the Microsoft 365 DoD tenant. Each entry records the provider, the owning team, and every application that calls it, with the purpose of the calls, the data classes sent, and the credential used. It also records where the provider processes and stores the data, its retention, and its incident notification terms. Residency stays within the SA-9(5) parameter CCSD tailoring action 5 sets, namely the IL5 US Gov regions and the Microsoft 365 DoD tenant. Every private endpoint in the network register is either a service's egress or a platform endpoint with its reason, so the inventory and permitted egress cannot drift apart. Before a release is fielded, a [release gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/external_services_gate.py) reads the application's configuration and refuses any provider host the inventory does not list for that application. A new dependency therefore enters through Section 1 and the inventory first. The foundation model's model-specific terms belong to the AI/ML Security Plan.

**Client-side code.** KESTREL's own web applications serve all of their client code themselves, with no third-party scripts, fonts, or analytics. The edge sets a content security policy on every response from them that lets the browser load code only from the application's own origin. A COTS product behind the edge keeps the policy its vendor sets. A [client code job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/client-code.gitlab-ci.yml) reads each web application's built assets and fails the build on any script, stylesheet, font, or module import from another origin. An external script could pass only with a SHA-384 or SHA-512 subresource integrity digest and an origin the policy allows, and the policy allows none today. A pinned digest is refreshed only under dependency upgrade review.

**Software bill of materials.** Every image a build pushes gets a CycloneDX 1.6 SBOM. Syft reads the pushed image itself by its digest, so the SBOM lists the package versions the build resolved and shipped, not the ranges a manifest declared. Cosign attaches the SBOM to the image as a signed attestation in Artifactory, keyed to the image's digest rather than a version tag. Artifactory runs no cleanup policy on KESTREL's images, so an SBOM stays as long as the image it describes. The release pipeline verifies the attestation before the release key signs, and a release without one stops (Section 5).

**Distribution.** Anyone with read access to Artifactory retrieves an image's SBOM by its digest with `cosign verify-attestation`, which also proves the SBOM came from KESTREL's pipeline. The Government customer, the SCA, and other consumers without that access ask the PMO ISSE, and the Platform Team sends the verified SBOM over the approved HTTPS or SFTP transfer within five business days. The [pipeline template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/sbom.gitlab-ci.yml) does the work, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_sbom.py) in the Validate infrastructure workflow tests it. Packages other than images, such as the Python and Go packages KESTREL publishes, get no SBOM yet.

**SBOM enrichment.** In each release tag's pipeline, the verified SBOM goes to Dependency-Track as a candidate project, versioned by the image digest. Dependency-Track correlates every component against NVD, GitHub Security Advisories, and OSV. The [enrichment script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/sbom_enrichment.py) then joins each component with its vulnerabilities and with this section's decision on its license. The job fails when any component the SBOM lists was never correlated. The enriched record goes into the release bundle beside the SBOM, so the signed manifest carries it. A fielded release stays in Dependency-Track, which analyzes it again every day under the VPMP.

**Exploitability statements.** Each vulnerability the enrichment matches to a release image gets a determination in the [VEX register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/vex/statements.yaml), keyed to that image's digest. A Security Team analyst or the PMO ISSE decides it as not affected, exploitable, resolved, or a false positive, in CycloneDX's terms. Not affected needs one of CycloneDX's justifications, such as code not reachable. Exploitable needs a response and the VPMP ticket that tracks the fix. A determination holds for one digest only, so each release is decided again. The pipeline writes a CycloneDX VEX document listing every matched vulnerability, attaches it to the image as a signed attestation, and uploads it to Dependency-Track. A match with no determination is published as in triage, so a consumer never reads silence as safety. A determination changes no remediation deadline. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/vex/check.py) in the Validate infrastructure workflow holds every statement to these rules.

**Vendor SBOM intake.** *Traces to AP-2.12.1.* Every software supplier sends an SBOM with each delivery and update, as clause KC-10 requires. The supply chain lead commits it to the supplier deliveries project, whose [intake job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/vendor-sbom.gitlab-ci.yml) validates it against the acceptance criteria in the [vendor SBOM register](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/sboms.yaml) (`tools/suppliers/sboms.yaml`). A document is accepted when it is CycloneDX 1.4 to 1.6 or SPDX 2.3, names the version delivered, and gives every component a version, a package URL or CPE, and a SHA-2 hash. Every component must also declare its own dependencies, so a list of direct dependencies alone is rejected rather than filed. An accepted SPDX document is converted to CycloneDX, which Dependency-Track ingests. The register records each document against its product and version, and a supplier that cannot provide one is recorded as a gap with its finding and tightened monitoring.

**Vendor SBOM correlation.** *Traces to AP-2.12.2.* An accepted SBOM is loaded into Dependency-Track as a fielded project named for the product's intake record, with the VPMP tags its intake answers give. Dependency-Track correlates it every day, and the ticket rule for fielded projects opens a VULN ticket for each new vulnerability, so a vendor finding takes the same tier and deadline as a first-party one. A finding in a tier of 14 days or less also gets a supplier action, a request for a fix date or an exploitability statement, which the [supplier action list](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/supplier_actions.py) names from the open tickets.

**Vendor exploitability statements.** *Traces to AP-2.12.3.* Each supplier is asked for its VEX statements with its SBOM. The [VEX intake](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/vex_intake.py) applies a statement only when it describes the version KESTREL fields and a vulnerability Dependency-Track matched in it. It must also say not affected, with a CycloneDX justification, or false positive, and explain itself. Each applied statement becomes a suppressed analysis whose details name the supplier, the document, and the supplier's words, so a suppression is never silent. Every other statement is refused with its reason. A finding with no statement stays open, since supplier silence is not a suppression.

**Application logging.** *Traces to DE-2.4.1 to DE-2.4.5, DE-2.4.7, and DE-2.4.8.* Every first-party application logs through the shared logging library, published to Artifactory as kestrel-log. The [log schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/schema.yaml) (`infra/logging/schema.yaml`) fixes the fields every record carries, including the acting user, source, outcome, and a W3C trace ID. It also lists the web, security, workflow, function invocation, and agent tool-call events, and the fields a record may never carry. The library refuses a record that breaks the schema in development and test, and in production it sends a schema violation in its place. Security events are written apart from the request log, and the two highest-consequence approval workflows record each step with its principal. The [coverage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/coverage.yaml) (`infra/logging/coverage.yaml`) lists what each application, gateway, workflow, and function app writes, and a check holds it to the inventory and the edge.

**Agent tool-call records.** *Traces to DE-2.4.8.* Each application whose AI use case can act writes one agent record for every tool call or action it proposes. The coding agent and the mission planning agent are the two today. A record carries the tool, its parameters with forbidden keys dropped, the plan step, the approval behind it, and the chain of principals it acts for. It also carries the policy's decision and reason, and whether the call was dispatched, blocked, or escalated to a person. A dispatched call adds the tool's result, reduced to its status and object identifiers. A session's end is written with its reason, and every record of one run shares its trace ID, so an analyst can rebuild the run in order. The records ride the existing application source in Splunk, so no new source or volume is needed. The logging check fails when an application whose use case can act writes no agent records.

**Install scripts.** No package's install script runs in a build. Every runner sets each job to skip npm and Yarn package scripts and to install Python packages from wheels only, so no setup.py runs. A Python package published only as source needs the Security Team's approval at dependency review. The Platform Team then builds its wheel once, in an isolated job with no credential, scans it, and publishes it to the local repository. Cargo build scripts and Maven plugins cannot be turned off, since the build needs them, so the dependency scan reads them first.

**Malware scanning.** ClamAV scans at four points, under the [scanning register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/malware/scanning.yaml):

- The dependencies a build resolved, before the build uses them
- The build's outputs, before anything is published, and each vendor delivery at intake
- Each pushed image, layer by layer, before it is signed
- Everything the package mirror cached in the previous 26 hours, each day

A scan refuses signatures more than seven days old, and flags any archive it cannot open or any file too large to scan. Xray blocks the download of any package version it knows is malicious.

**Quarantine.** A flagged file fails its build. The pipeline uploads the sample to the quarantine repository, which no build resolves from, with its signature and source as properties. It then removes the pushed image or the mirror's cached copy. Splunk raises a high-severity finding for the on-call analyst, and the Security Team handles it as an incident under the IRP, not as a failed test.

**Base images.** Every image starts from one of the Platform Team's golden images, built on Iron Bank and pinned by digest. Each build records its image's base, every stage's base, and every image it copies tools from, each by digest, with the repository and upstream registry it came through. Cosign attaches that record to the image as a signed attestation. A base not pinned by digest, not a golden image, or past its upstream's end of life fails the build, and the image is never signed.

**Base image staleness.** Each day a [lineage report](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/lineage_report.py) reads back the lineage record of every image running in a production cluster. It compares each base digest with the base's current digest in Artifactory. A base is stale under any of three conditions. First, a newer digest of it exists. Second, its digest is more than 45 days old, which allows one missed monthly rebuild of the golden images. Third, its upstream is past the end of life the [base image list](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/containers/base-images.yaml) records. Each stale image raises a finding for its owning team, named from its namespace, which rebuilds it through its own pipeline.

**Infrastructure as code.** GitLab IaC Scanning checks every OpenTofu file, Kubernetes manifest, Containerfile, and Ansible playbook on each commit and merge request. A new Critical or High finding holds the merge until the PMO ISSE approves it, the same threshold as SAST, and Conftest checks each rendered plan before it applies. The scanner's rules follow the baselines Baseline Configuration Standards publishes. Every disabled rule, per-file suppression, and dismissed finding needs an entry in the [IaC baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/iac/baseline.yaml) with its reason, an ISSO's approval, and a review date. The Security Team reviews the baseline each quarter, and a check fails on any suppression the baseline does not record.

**Network policy.** Every workload runs in a namespace generated from the approved flow map, which denies all traffic both ways and allows only the team's mapped flows. A release may carry a network policy only when it matches an approved one word for word, and may carry no namespace or Cilium policy of its own. The pipeline's manifest gate refuses anything else, and admission refuses a pod whose namespace has lost its default-deny policy. A new flow is added to the flow map first, through Communication Requirements Mapping (`NE-1.5`).

**Network policy changes.** A merge request that changes the approved namespaces or the flow map gets a [rule-by-rule comparison](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/network/policy_diff.py) with its merge base, attached to the merge request. It lists every rule added, broadened, or removed. A rule is broadened when it admits every namespace, any port, any peer, or an address range wider than a /24, or when a default-deny policy changes. Added and broadened rules show the pipeline as a warning rather than a failure, since only a reviewer can tell a needed flow from an over-permissive one. The Platform Team and the Security Team, as code owners, approve each widened flow as a decision.

**IDE security plugins.** Developers write KESTREL code on the performer's laptops, so the performer agreement requires the plugins the [plugin register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/ide/plugins.yaml) selects. Visual Studio Code is the supported editor, and SonarQube for IDE is its security plugin, in standalone mode. It flags vulnerable patterns and secrets as code is written in Go, Python, TypeScript, Java, and C and C++. It analyzes on the laptop and binds to no server, so no KESTREL code leaves the boundary. SonarQube for IDE has no Rust analyzer, so Rust code is checked only in the pipeline. The performer's device management installs the plugin and writes the [managed settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/ide/vscode-settings.json). They turn off the editor's and the plugin's telemetry, stop extensions updating themselves, and allow only the register's extensions, through the AllowedExtensions policy. The performer reports which laptops hold the plugin, so coverage is measured rather than assumed. The plugins aid the developer, while the pipeline's scans stay the authoritative check.

**Settling an inline finding.** A developer either fixes an inline finding or dismisses it. A dismissal is false-positive or not-applicable, never silent. The developer records it in the project's `.kestrel/ide-dismissals.yaml` in the same merge request, with the rule, the file, the reason in a sentence, their name, and the date. A pipeline job fails a merge request whose record has an incomplete entry. Each quarter, the Security Team lists the rules that three or more developers dismissed and reviews each for the SAST baseline, since a rule everyone dismisses may need tuning. The workflow stops at disposition, because a significant finding the developer dismissed resurfaces in the gated SAST scan.

**Coding agent guardrails.** *Traces to AP-2.1.4.* The coding agent runs as a service in Platform Prod, and each session works in its own sandbox container. KESTREL's [security analyzer](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/analyzer.py) sends every proposed command and file action to the [sandbox action policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-agent/sandbox.rego) before the sandbox runs it. The policy denies by default, so an action runs only when its kind, each command, and each path are on its allowlists. It always refuses these actions:

- Force pushes, pushes to a protected branch, hard resets, amended commits, and other history rewrites
- Commands outside the allowlist, including network tools, and command substitution
- Paths outside the workspace and every credential store
- Changes to pipeline, ownership, and security files that the developer did not ask for
- Any write to the agent's own instruction files
- A sub-agent holding a permission its parent session lacks

A policy that cannot be reached counts as a denial, so the agent fails closed. The [configuration](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/config.toml) turns off the browsing agent and Jupyter, keeps conversations in memory, and gives the sandbox no host network. Repository instructions such as AGENTS.md and a setup script are never loaded on their own. The service shows each one to the developer, and the policy admits it only by the digest the developer approved. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/check.py) holds the configuration, the policy, and the analyzer to these rules.

**Code security assistant.** *Traces to AP-2.1.2.* On the developer VDI pool, the KESTREL Security Assist extension adds a code action to each SonarQube for IDE finding. It sends the finding and at most 40 surrounding lines to the coding agent service over F54, and shows the candidate fix as a preview. The [service logic](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/security_assist.py) calls the foundation model only through the AI gateway, as the coding agent's existing principal. It never sends a secret finding, and it refuses an answer that cites another rule or edits outside the lines sent. The developer decides whether to apply the fix and stays accountable for it, and a commit that applies one carries the AI-Assisted-By trailer. On a laptop the extension offers no fix, since only the VDI pool reaches the service. The assistant is a scope of AIUC-007 under the AI/ML Governance Charter's Section 7, and it is not in use until the board decides that scope.

**Coding agent credentials.** *Traces to AP-2.1.5.* No developer holds a model or tool key for the coding agent, and the sandbox holds no credential at all. The [credential register](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/credentials.yaml) records each credential the service holds, who issues it, its scope, and its lifetime. GitLab issues a two-hour token for one developer after they sign in, limited to reading and writing repositories. The service keeps it in memory and revokes it when the session ends. The service reaches the foundation model through the AI gateway under its own workload identity, so no model key exists to leak. A suspected exposure is handled by revoking the token at once, and offboarding blocks the developer's GitLab account. Secret scanning adds a rule for a literal model or tool key in an agent's settings, so a key written into a repository is caught before it is pushed.

**Secret scanning.** Source code lives on performer laptops, so KESTREL scans for secrets at four points, under the [secret scanning settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/settings.yaml):

- **Before a commit.** Every repository carries a Gitleaks pre-commit hook, which the performer installs on each laptop. It scans the staged change and refuses the commit on a match. A developer can skip it, so it saves a rotation rather than enforcing anything.
- **At the push.** GitLab's secret push protection is on for the whole KESTREL group, with no project excluded, and rejects a push carrying a known credential pattern. It is the enforcing control. A skip, by push option or commit message, is recorded as an audit event, and Splunk raises it. The Security Team treats each skip as a disclosure until it adjudicates the push a false positive.
- **In every pipeline.** A scan execution policy runs GitLab pipeline secret detection in every pipeline on every branch, which no project can remove. A new finding holds the merge until the Security Team approves it as a false positive, even when it was dismissed in the merge request.
- **Across history.** The same policy scans each project's full history every Sunday. A repository is also swept in full when it is onboarded, after a force push, and when the rules change.

Push protection uses GitLab's high-confidence default patterns and reads no custom rules. The hook and the pipeline therefore add KESTREL's own formats to the defaults: literal directory bind passwords and state passphrases, Splunk collector tokens, Atlassian personal access tokens, and literal agent model keys. One [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_secret_detection.py) holds the hook's rules and the pipeline's ruleset to the same content, and tests each rule against a sample. A secret found in history is rotated first, revoked second, and removed from history last, since clones and backups still hold it. The first sweep of KESTREL's own repository found 13 matches across 262 commits, and the Security Team adjudicated every one a false positive.

**Pipeline credentials.** A pipeline job obtains every credential it uses in one of four ways, and the [credential register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/credentials.yaml) records which. The runner's workload identity signs in to Azure, and GitLab issues an ID token for each service the job calls, scoped to that one service. A GitLab job token covers calls back to GitLab, and both kinds of token expire with the job. Any secret still needed, such as a GitLab access token or a state passphrase, is read from Key Vault at run time, and only the runners the register names may read it. No CI/CD variable holds a credential, because GitLab shows a variable to anyone who can change the pipeline. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_credentials.py) in the Validate infrastructure workflow fails a template that reads an unregistered credential or a secret its runner was not granted. A daily [audit](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/ci_variable_audit.py) reads every group and project variable in GitLab and reports any that is not in the register, without printing a value.

**Signed pipeline templates.** Every pipeline extends the Platform Team's templates at a release tag, and each release is signed at a key ceremony, out of every runner's reach. Two of three Platform Team key officers rebuild the release's SHA-384 manifest from the tag and sign it with a key in the nShield security world, which needs both their cards. The manifest and its signature are published with the release, and the package registry refuses to replace them. The pipeline integrity guard checks its own copy of the templates against the manifest before it runs. It then refuses any pipeline that includes a template whose release is unsigned or whose file differs from the manifest. The guard reads the public key from the security policy project, which the Security Team owns, never from the templates themselves.

---

## 4. Adversarial Code Review

*Traces to AP-2.10.1, AP-2.10.2, AP-2.10.3, and AP-2.10.4.*

**Which changes need it.** A change needs adversarial review when it meets any of six criteria, kept in the [criteria file](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/adversarial-review.yaml).

- Authentication, authorization, or session handling
- Cryptography or key use
- Partner release logic
- The code that keeps payload vendor A and B data apart
- Any tool an AI agent can call, or an agent's instructions and tool configuration
- A new trust boundary, external interface, or parser of untrusted input

Each criterion is checkable from the change itself, in two ways. First, it names paths, such as an `auth/` folder or a `.proto` file, and the Adversarial review section of CODEOWNERS lists them. Code owner approval is required on every protected branch, so GitLab holds the merge on those paths. Second, it names patterns in added lines, such as a JWT library import or a tool decorator. The [adversarial review job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/adversarial-review.gitlab-ci.yml) runs in every merge request pipeline and fails while a matched change lacks its review. The PMO ISSE and the Security Team lead revisit the criteria each year, and whenever a threat model adds a trust boundary.

**Who reviews.** A designated reviewer from outside the authoring team. A Security Team member is designated after three reviews done alongside a designated reviewer, and the criteria file lists each one with their shadow reviews. The ISSM designated the first two Security Team reviewers when the process began. The PMO ISSE reviews the Security Team's own high-risk changes, since a reviewer never sits in the authoring team.

**What the reviewer tries.** The reviewer reads the change as an attacker would. They try to bypass the control it implements, and to chain it with weaknesses already in the threat model or the scanners' results. They also abuse logic the scanners cannot see, such as order of operations and trust in inputs. For an agent tool, they also try to make the agent misuse it through its instructions or the content it reads. Code the coding agent wrote gets the same review as any other change.

**AI adversarial analysis.** *Traces to AP-2.10.3.* Before reviewing, the reviewer may start the coding agent's analyze-change task on the merge request. It sends the complete change set and the matched criteria to the foundation model through the AI gateway, under the coding agent's existing principal. The [analysis](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/adversarial_analysis.py) returns numbered leads, AI-1 onward, each citing a matched criterion and a changed line. A lead that cites anything else is dropped and counted. Only the reviewer sees the leads, which are input to the review and never the review itself. The assistant is a scope of AIUC-007 and is not in use until the board decides that scope.

**The record.** The reviewer approves and leaves a review note on the merge request, opening with the heading `## Adversarial review`. The note names each criterion the change met and lists every attempt, settled as sound or as a finding. When the reviewer read the AI analysis, the note says `AI analysis: read`, and an attempt built on a lead cites it. Each criterion then still needs one attempt that cites no lead, since a review made entirely of agent leads was not performed. Recording what held up matters as much as what failed, since it shows later what the review covered. Each finding is either fixed in the same merge request or settled as a ticket. The job reads the note and passes only when the approval comes from a designated reviewer outside the authoring team, who is not the author, and the note is complete. The reviewer then re-runs the job.

**Tracking findings.** A finding settled as a ticket gets a ticket in the APPSEC project and a [finding record](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/adversarial-findings/TEMPLATE.yaml) with its owner, severity, and due date. The due date is the VPMP's, from its decision model with the finding's exposure, automatability, and impact, moved up a tier for the applications the VPMP lists. A finding closes only when a designated reviewer, not the person who wrote the fix, re-reads the fixed code and records it as verified. An adversarial finding is usually a reasoning error, and a plausible fix can leave it intact, so a developer's assertion never closes one. A finding the program carries instead closes on a granted acceptance under the Risk Acceptance Process. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_adversarial_review.py) holds the criteria, the CODEOWNERS section, the reviewers, and every finding record to this section.

---

## 5. Release Risk and Registry Hygiene

*Traces to AP-3.2.1, AP-3.2.3, AP-3.2.4, AP-3.3.1, AP-3.3.2, AP-3.3.3, AP-3.4.1 to AP-3.4.4, AP-3.6.1, AP-3.6.2, AP-4.1.1, AP-4.1.2, AP-4.1.3, AP-4.2.1, AP-4.2.2, AP-4.3.1, AP-4.3.2, AP-4.4.2, AP-4.5.1, AP-4.5.2, AP-4.5.3, AP-4.6.1, AP-4.6.2, AP-4.6.3, AP-4.7.1, AP-4.7.2, AP-5.2.1, AP-5.2.2, AP-5.3.1, AP-5.3.2, AP-5.4.1, AP-5.4.2, AP-5.5.1, AP-5.5.2, AP-5.6.1, AP-5.6.2, AP-5.6.3, AP-5.7.1, and AP-5.7.2.*

**Branch protection.** Every repository in the KESTREL group meets the [branch protection standard](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/branch-protection.yaml). No one pushes or force pushes to a protected branch, and a merge needs a passing pipeline, the code owners' approval, and a second reviewer. Neither the author nor anyone who committed to the change may approve it, and every commit is signed. GitLab enforces the review rules at the group through an approval policy that no project can loosen and no user, role, or token can bypass. The group's push rule rejects unsigned commits.

**Drift.** A daily [scan](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/branch_protection_scan.py) reads each repository's settings from GitLab and compares them with the standard. It opens an issue in a repository that has drifted, naming the settings to restore, for the team that owns the subgroup. The team restores them within five business days, and the next scan closes the issue. A repository that cannot conform, such as a vendor's mirror, needs an exception the ISSM approves. It names the rule, the compensating measure, and an expiry no more than 90 days out.

**Compliance report.** On the first of each month, a [job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/branch_protection_monthly.py) reads the previous month's daily scan reports and publishes the branch protection compliance report to the PMO ISSE. It lists each repository as conforming, deviating, or under exception, with each open deviation's start date and age in days. It also lists the repositories that drifted and were restored during the month, each exception's expiry, and any day with no scan. A day with no scan is a gap in the evidence, not a pass. The report is kept for three years, as evidence that the protection held across each assessment period.

**The approval record.** GitLab streams every review, approval, dismissal, and override in the group to Splunk, which hashes each batch it writes. No Platform Team administrator holds a Splunk role that could change it. Splunk raises a finding on any bypass of the approval policy or branch protection, any merge with a policy violation, any change to the central policy, and any day the stream falls silent.

**Separation of duties.** Before the release key signs, the release pipeline resolves every approver and author of each merge in the release to a person through Entra ID, by employeeId. It refuses the release when an approver is also an author or committer under another account, or is a bot or an agent. It also refuses an approver who cannot be resolved, or who is not in the project team's developer group or the Platform Team, Security Team, or Program Office groups. The [rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/merge-separation.yaml) name those groups.

**Bundle integrity.** When the release runner assembles a release bundle, it records the SHA-256 digest of every file and image in a manifest, and signs the manifest with the release key. Before each deployment to a production spoke or an on-premises target, a job verifies the signature and every member against the manifest. The deployment job repeats the check in its own workspace. A changed, missing, or added member stops the deployment with no override. Splunk raises a critical finding, and the Security Team works it as an incident.

**Registration at release.** Before the release key signs anything, the release pipeline completes the application's Assets record. It refuses an application with no record, one still proposed, or one retired. It then records the release's version, environment, endpoints, repository, commit, and image digest, and marks the application fielded.

**The record's values.** Owner, mission criticality, and classification use the tagging framework's values, and a release never changes them. Mission criticality is the worse of what the application's loss and a wrong output would do, so it can differ from the segment it runs in. An AI application takes the rating the AI/ML Security Plan gives its use case, and an application's threat model carries the same rating as its record. Recovery objectives belong to the segment or backed-up system the application runs in. A retired record is kept with its date and reason. First-party and third-party records share these fields, so the inventory answers who owns what and where it runs in one place.

**The scoring model.** The release gate combines what the upstream scans already found into one decision, and rescans nothing. The [model](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/release-risk/model.yaml) names each input, how its report is recognized, and how its severities map onto one scale, from Critical to Low. Each tool's scale is undone first. KICS reports its own High as GitLab Critical, so an IaC Critical scores as High, and API fuzzing reports every finding as Unknown, which scores as High. Any other unrated finding counts as High, since nothing shows it is less. Findings dismissed in GitLab, and container vulnerabilities accepted in the container gate's exception file, are left out, since their own gates already decided them. ASD STIG findings enter the model by category, with CAT I as Critical, CAT II as High, and CAT III as Low.

**ASD STIG compliance.** Every rule of the Application Security and Development STIG, Version 6 Release 5, is mapped in the [ASD STIG mapping](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/mapping.yaml) to what meets it. That is a requirement in Section 2, a coding standard rule, a runtime baseline setting, or another named control. A rule that cannot apply to KESTREL says why. A rule KESTREL does not meet names its board decision and an expiry within a year. On each release tag, a [scan](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/asd_stig_scan.py) evaluates every applicable rule. A rule a scanner can judge is read from the SAST, DAST, and runtime baseline results. Each other rule is read from the review its owning team records in STIG Manager, exported to the repository under code owner review. Each open or unreviewed rule becomes a finding at its category in the release gate, so a CAT I or CAT II rule blocks the release until the team fixes it. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/check.py) holds the mapping to DISA's rule list and to this section.

**Conditions that block outright.** A release cannot proceed while any of these hold.

- An open Critical finding from any scanner
- An open High finding from SAST, dependency, container, DAST, or ASD STIG scanning
- A secret detected in the code or its history
- A missing signature, provenance attestation, or SBOM, or one that names another image
- A failed container scan or hardening gate, or a failed runtime baseline check in stage (appendix)

**The score.** Every other open finding adds points.

| Finding | Points |
|---|---|
| High from IaC or API fuzzing | 8 |
| Medium from any scanner | 3 |
| Low from any scanner | 1 |

Points double for anything partner-facing, internet-reachable, or callable by an agent, as intake recorded.

**The threshold.** A release scoring 20 or less carries Very Low residual risk and proceeds on the pipeline's evidence. Every release is CCSD row 10, so a release scoring above 20 goes to the PMO ISSE. The PMO ISSE sends it back, or routes it under Risk Acceptance Process (`RK-1.4`). Open findings in a release that proceeds become tickets with the VPMP's deadlines.

**The gate.** On the protected release runner, before the release key signs, a [gate job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/release-gate.gitlab-ci.yml) applies the model to the release. GitLab starts it only after the scans, the container and hardening gates, and the provenance and SBOM checks have passed. It refuses a release that meets a blocking condition, and refers one above the threshold, so the release key never signs either. Each run writes a decision record into the release bundle, so the signed manifest carries it. The record holds the decision, the score, each input report's digest, every finding counted, and any override applied.

**Overrides.** A blocked or referred release proceeds only under a recorded decision, and the threshold itself never moves. The owning team requests an acceptance under Risk Acceptance Process, naming the release as its source and the findings it would carry. The accepting authority comes from the acceptance ladder's flight safety and keys column, since every release is CCSD row 10. The PMO ISSE may accept only a Very Low residual, once fixes or compensating measures bring it there, and anything higher goes to the AO. The team whose release is blocked never decides it. Once the acceptance is granted, an entry in the [override register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/release-risk/overrides.yaml) names the release, the acceptance, and each finding by its gate key, and the gate is run again. The gate applies an override only while its acceptance is granted and unexpired, and only when it names every finding the release carries past the threshold. A secret and missing or mismatched release evidence are never overridden. An acceptance expires within a year, and a finding still open then becomes a POA&M item.

**STIG risk tracking.** The [STIG finding register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/register.yaml) lists every ASD STIG rule open or held under a deviation in each fielded release. Each entry carries its category, the release it was found in, the date it was first seen, any deviation decision, and the POA&M item that owns its remediation. Each month a [tracking job](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/stig_tracking.py) rebuilds the register from the fielded releases' own scan results, and records each closure as fixed or moved under a deviation. An open finding binds to the POA&M item whose source is STIG and whose reference reads `<STIG ID> on <project path>`. The job then reports the change since the last register to the Security Team and the PMO ISSE, with each category's count and the age of what stays open. The job escalates two conditions to the PMO ISSE and the ISSM, under the [tracking rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/tracking.yaml). The first is a POA&M milestone that has passed. The second is a category above its tolerance, which is none for CAT I and CAT II and ten for CAT III.

**What runs in production.** Each day a runtime audit reads every production cluster's pods with a reader role that excludes Secrets. Two reports follow. First, the [registry source report](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/registry_source.py) resolves every running container by registry host and digest against the [runtime registry list](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/registries.yaml), which covers the namespaces admission exempts as well. Second, the [deployment inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/deployments.py) writes what each cluster runs to the application's Assets record as observed attributes, beside the certified ones. It raises a version never certified, or an application with no record, as an incident under the IRP. An authorized version in the wrong spoke, or a fielded release with nothing running, goes to the owning team. Drift is never closed by changing the certified record. Splunk also watches the clusters' audit logs for a workload deployed with an image outside Artifactory, and names the identity that deployed it.

**The runtime API inventory.** Every API an application declares at intake has an entry in the [runtime API inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/apis.yaml). An entry carries the schema intake recorded, the routes that schema declares, and the hosts the API answers on. It also records four facts a responder needs under time pressure. These are the accountable team, from the owner-team tag, and the CCSD information types it carries, from the Data focus area's label set. The last two are how a caller authenticates and what decides what the caller may do. An authentication method nobody has confirmed is recorded as unknown with the task that will confirm it, while a confirmed absence is a finding. The gateway's protection settings for each published API stay in the CMP's API register, and a check holds the two to the same owner and schema.

**Undocumented and retired routes.** Each day the runtime audit reads 30 days of calls from the DMZ edge's access log, API Management's gateway log, and the mesh sidecars' access logs, east-west calls included. A [discovery job](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/api_discovery.py) matches every call that answered against the inventory. It reads a gRPC call's method from its path and matches it to the proto's declared methods. It raises four kinds of finding. First, a host no entry names. Second, a route no schema declares. Third, a call answered under a version the entry retired. Fourth, a declared route with no call in 30 days. Each finding goes to the owning team, which documents the route through intake, retires it, or blocks it at the gateway. The data center's COTS products sit outside the edge, the gateway, and the mesh, so their entries say they are not observed. A GraphQL operation name travels in the request body, which no access log records, so a GraphQL API is held as its one route until the application logs operation names under API logging (`DE-2.4`).

**Registry retention.** Artifactory keeps these images:

- Every fielded release
- The certified release before it, for rollback (`AP-4.6`)
- Every release baselined to the IL6 enclave

Candidate builds, the images a release tag names, are kept for 90 days, and development and test images are kept for 30 days. The minimum rollback depth is one certified release before the fielded one, as Application Rollback (`AP-4.6`) requires. The [retention rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/repositories.yaml) record these values, and a check holds them to this section. Each Sunday a [hygiene job](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/registry_hygiene.py) checks references before age. It keeps any image the deployment inventory saw running, any fielded release, any rollback target, and any IL6 baseline. It then deletes the rest past their window, with each one's signature, attestation, and SBOM. On the first of each month the same job publishes a retention report. It shows each image still held past its window and why, each application with fewer rollback targets than the minimum depth, and everything deleted that month. A fielded release missing from the registry is a departure in its own right. The Platform Team reviews the reports each quarter and opens a change for any rule that no longer fits.

**Dynamic scanning.** *Traces to AP-3.2.1, AP-3.2.3, and AP-3.2.4.* Every application the edge publishes has a target in the [DAST register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/dast.yaml), or a stated reason it has none. GitLab DAST scans each target in its team's stage, from its team's runner, through the shared [DAST template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/dast.gitlab-ci.yml). Every candidate build gets a passive scan on a bounded crawl, since a full crawl does not fit a deployment window. Each release tag and a weekly schedule run the full active scan. Sign-out paths are excluded, so the scan never ends its own session. The partner API is tested as an API under the next paragraphs, not crawled as a browser application.

**Interactive testing.** *Traces to AP-3.2.2.* The Contrast agent operator injects Contrast Assess into each stage namespace the scans reach, when the stage pod starts, under the [Contrast register](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/contrast/contrast.yaml). The agent watches the scan's traffic from inside the process, so a finding names the route, the vulnerable call, and the data flow from source to sink. No release image carries the agent, which keeps Assess out of production. After the scans, an IAST results job reads the build's findings from the TeamServer and writes them as SARIF. The nightly findings run ranks them with the DAST findings as externally reachable. Go, Rust, C, and C++ services cannot take an injected agent, and the register records each with the uninstrumented targets and their reasons.

**Scanning as each role.** Each target is scanned once without signing in, and once for every role the identity model grants on it. Each role has its own scan identity, an Entra app registration that trusts only the pipeline's GitLab ID token, so no scan identity holds a password or secret. The job exchanges that token for a stage access token, sends it only to the target's host, and keeps it in a report no user can download. A scanner that loses its session keeps reporting, so a [coverage check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/dast_coverage.py) fails the scan unless it reached the role's canary page and never landed on a sign-in path. A profile still waiting on its scan identity names the task that will create it.

**DAST findings.** DAST findings follow the VPMP's remediation tiers, and this plan documents only how a first-party finding enters them. A dynamic finding names no CVE, so it is not in KEV. Its exposure comes from the application's intake record. The Security Team rates whether it is automatable and what control it gives at triage, and an untriaged finding takes the fastest tier the table allows for its exposure. Triage separates a real finding from scanner noise and dismisses noise in GitLab's vulnerability report with a reason, so the release gate stops counting it. A confirmed finding that misses its tier goes through Risk Acceptance Process (`RK-1.4`) or becomes a POA&M item.

**API security testing.** *Traces to AP-3.4.1 to AP-3.4.4.* Every first-party API in the runtime API inventory has an entry in the [API test register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/api-tests.yaml), or a reason with its task. The register adds only what testing needs, such as the stage target, the test identities, and the per-identity limit, and reads routes from the inventory. On each release tag and the weekly schedule, GitLab API Fuzzing runs the entry's profile against the schema intake recorded. Beside it, the [API test job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/api_tests.py) runs the cases below against the service in stage, never through the WAF.

- **Contract.** Each undeclared method on a declared path, and each retired version, must answer 404, 405, or 410. A GraphQL API adds introspection, query depth, batching, and field authorization cases, and a gRPC API adds a reflection case.
- **Access.** Every route is called without a token and as each identity the API denies, and every route that names an object is called as an identity that does not own it.
- **Rate and injection.** Calls past the per-identity limit must be throttled, and the throttled answer must leak nothing. SQL, command, template, and deserialization payloads go into every path parameter, and a server error, error signature, or delayed answer fails the case.
- **Abuse sequences.** Each sequence traces to an abuse case in its application's threat model, or to this plan. Together they skip, reorder, replay, and race steps, and change values the workflow assumes only it sets. They cover the approval of agent drafts, partner release, and cross-team access across the payload vendor split.

Every request served that should have been refused is a finding, triaged under the DAST findings paragraph above.

**Fuzz testing.** *Traces to AP-3.6.1 and AP-3.6.2.* Every first-party parser that takes untrusted input has a target in the [fuzz register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/fuzz.yaml). The targets cover the feedback endpoints that accept products released from the IL6 enclave, the partner API, and the ingest code for each payload vendor's raw formats. The harness's language decides its engine: libFuzzer and AFL++ for C and C++, Atheris for Python, and Jazzer for Java. A change to a parser or its harness fuzzes it for ten minutes in the merge request. The campaign then runs on a schedule without a pipeline timeout, resuming from the stored corpus each time, so coverage builds from run to run. The fuzzed build carries coverage and sanitizer instrumentation and is never pushed to a registry or a release path.

**Vendor formats.** The payload vendors' format parsers are fuzzed only in Platform Dev/Test's fuzz-campaigns namespace, which allows no network traffic. Their seeds are synthetic samples each vendor built from its format specification, so raw vendor data never leaves its zone. The Platform Team starts these campaigns for the Data Team, which owns the parsers and their findings.

**Fuzz findings.** A [triage script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/fuzz_triage.py) groups each run's crashes by signature: the error kind and the top three frames in the project's own code. A known signature only adds to its count, and a new one fails the job and becomes a draft finding with its minimized reproducer. The ISSO and the owning team's lead then judge exploitability, since no tool can. That rating sets the finding's VPMP inputs, so it takes a tier, a deadline, and a place in the remediation ranking like any other finding. The finding goes to the owning team's backlog as a confidential issue, and it closes only when the reproducer replays cleanly against the fixed build.

**Rollback.** *Traces to AP-4.6.1.* The owning team returns a production spoke to a prior release with one action: it runs the project's pipeline with the target release tag. The [rollback job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/bundle-integrity.gitlab-ci.yml) verifies the target's signed bundle and image as a deployment would, including the provenance and SBOM attestations. The [rollback gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/rollback_gate.py) then refuses a target that Artifactory no longer marks certified for the application, or one that is the fielded release itself. It also judges the target's recorded findings under today's release risk model, so a target the gate would stop today needs an override in force. Only then does the job apply the whole bundle as one set. The recovery time objective is 30 minutes from the decision to roll back. A release whose database migration cannot be reversed says so in its change record, which bounds how far back it can go.

**Progressive delivery.** *Traces to AP-4.6.2.* A new release runs beside the fielded one as a canary, and the mesh widens its share of traffic at 5, 25, 50, and 100 percent. Each step bakes for 20 minutes and is judged only on at least 200 canary requests. The [promotion criteria](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/progressive.yaml) name authentication failures, authorization denials, grants to a role the route does not allow, server errors, and the team's error signatures. Runtime protection events join from Phase 4. Each rate is compared with the fielded release's, so a change in traffic does not abort a release. A failed criterion aborts the rollout with the same reversal a rollback makes.

**Feature flags.** *Traces to AP-4.6.3.* A flag that switches authorization, validation, cryptography, logging, rate limits, diagnostics, or authentication is security relevant under the [feature flag rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/feature-flags.yaml). Such a flag ships as release configuration, so changing it takes the same review, approval, and signed release as the code it switches. GitLab lets any Developer change a runtime flag, so a runtime flag may switch only behavior that is not security relevant. Each project declares its flags in a file the Security Team reviews as a code owner. The release gate's flag check refuses a security-relevant runtime flag or a flag past its retirement date, at most 180 days after it was added. GitLab's audit stream records every runtime flag change with its actor, and Splunk reports each change to the owning team.

**The unified vulnerability dashboard.** *Traces to AP-5.6.1 and AP-5.6.2.* Each day a [findings run](https://github.com/jessestarkey/Kestrel/blob/main/infra/findings/aggregate.py) reads every open finding from the stores that already hold them. These are GitLab's vulnerability report, the VULN and EXPO tickets, and each fielded release's VEX in Dependency-Track. The report carries SAST, IaC, DAST, API, dependency, and container findings, and the tickets carry Dependency-Track's, ACAS's, and STIG Risk Tracking's findings. A tool that writes SARIF is read directly. Findings on the same component and weakness merge into one, keeping every source, and a VEX statement of not affected closes its match. A reachable DAST or API finding and an underlying dependency or host finding in one application form an exposure path, which no single tool reports. Each run is compared with the previous one, so the dashboard trends new, persisting, and resolved findings.

**Ranking.** The dashboard orders findings with the enterprise remediation ranking in the Risk Management Program Charter, not a scale of its own. A ticket keeps the tier the VPMP tiering job set, and a first-party finding takes its tier from the same decision table, as the DAST findings paragraph describes. Criticality comes from the application's inventory record. A finding with no criticality on record takes the highest weight and is flagged, so the gap is fixed at the record. Reachability is the Security Team's judgment until instrumentation exists. The KEV catalog comes from the same address the tiering job reads, and an isolated enclave would need its own mirror of KEV and EPSS.

**Access and reporting.** *Traces to AP-5.6.3.* A ranked list of exploitable weaknesses is a targeting document, so only Splunk's administrators and the Security Team's and the CSSP's readers open the [dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/vulnerability-posture.yaml). The PMO ISSE, the ISSM, and the government AO's staff read it through the Security Team's reader role. On the first of each month, the [posture report](https://github.com/jessestarkey/Kestrel/blob/main/infra/findings/report.py) is generated from the same runs the dashboard reads, so the two cannot disagree. Its portfolio cut gives aging, trend, and counts by tier and team, and names no component. Each team's cut lists its own findings with the component, weakness, and deadline, and opens as a confidential issue in that team's findings project.

---

## 6. Runtime Protection and Vulnerability Disclosure

*Traces to AP-5.8.1, AP-5.8.2, AP-5.9.1, AP-5.9.2, AP-5.10.1 to AP-5.10.3, and AP-5.11.1 to AP-5.11.3.*

**Runtime secrets.** The same daily audit enumerates the secrets in each production cluster: values written into pod definitions, Kubernetes Secrets the pods mount, and secrets in each running image's layers, which Trivy scans. The [audit](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/runtime_secrets.py) reconciles them with the spoke's Key Vault and the [secrets register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/secrets.yaml). It also reads each vault secret's last read from the vault's audit log. A mounted Secret passes only when a SecretProviderClass syncs it from the vault or a cert-manager Certificate in the repository issues it. A vault secret nobody has read since a rotation more than 30 days old is idle.

**Closing a secret finding.** The Security Team opens a [disposition record](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/secret-dispositions/TEMPLATE.yaml) for each finding, and a check holds each closed record to three rules. First, an exposed credential is rotated and its old value revoked, never only deleted, since every clone, layer, backup, and log still holds it. Its consumer then reads a registered vault secret instead. Second, an idle or unissued secret is retired only after someone confirms nothing calls it, and it leaves the register. Third, someone other than the person who rotated the credential verifies the consumer still works. Rotation itself runs through the vault under AMP Section 3.

**RASP agents.** *Traces to AP-5.9.1.* The Contrast agent operator injects Contrast Protect into every production instance of the four internet-reachable applications, as the [Contrast register](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/contrast/contrast.yaml) sets out. Protect runs with Assess off and reports to the TeamServer over F10. The agent fails open, so an application stays available when the TeamServer is unreachable. A daily [coverage report](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/contrast/coverage.py) compares every running pod with the operator's injection mark and the TeamServer's last activity. An instance without its agent fails the report and reaches the Security Team through Splunk as a coverage gap, never a tolerated exception. Unsupported runtimes and the applications left uninstrumented are recorded with their reasons.

**RASP policy.** *Traces to AP-5.9.2.* The [protection policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/contrast/protect-policy.yaml) is the PMO ISSE's risk decision, and it sets each detection class to the treatment below. Each application starts in monitor mode. It moves to blocking after 30 days without an unexplained false positive, with the Security Team's approval, and the policy records both.

| Treatment | Detection classes |
|---|---|
| Blocked | SQL and command injection, path traversal, unsafe deserialization, expression language injection, XML external entities |
| Logged and reported | Cross-site scripting, method tampering, and probing that matches no rule |
| Suppressed | None today. A suppression needs the Security Team's approval and is reviewed each quarter. |

Every block and every attack that reached its sink goes to Splunk as a security event. No application deviates from this default yet. A deviation is recorded here with its reason and in the policy with its approval.

**Vulnerability disclosure, from Phase 2.** *Traces to AP-5.10.1 to AP-5.10.3.* KESTREL's internet-reachable endpoints are enrolled in the DoD Vulnerability Disclosure Program, which DC3 runs. The [program record](https://github.com/jessestarkey/Kestrel/blob/main/infra/vdp/program.yaml) holds the terms below, and a check holds it to the public zone, the VPMP, and the published file.

- **Scope.** Every name in KESTREL's public zone, up to and including its sign-in page. Every role needs a CAC or ECA credential, so nothing past sign-in is in scope, and neither are fleet, partner, CSSP, or cloud provider systems. The PMO ISSE settled scope and authorization language with program counsel and the PSO, and DC3 confirmed the scope at enrollment.
- **Allowed testing.** What the DoD program's policy permits. Denial of service, social engineering, physical testing, and reaching data beyond what proves a flaw are never allowed. The DoD policy's authorization statement is the safe harbor, and KESTREL adds no terms of its own, so a researcher reads one policy.
- **Publication.** A [security.txt file](https://github.com/jessestarkey/Kestrel/blob/main/infra/vdp/security.txt) under RFC 9116 points researchers to the DoD program and its policy. It names each host's well-known path and expires within a year, so it is renewed before it lapses. The edge serves it on every host in scope once the public zone is published.
- **Intake.** DC3 relays reports to the Security Team's monitored Jira queue, which the Security Team lead owns and the on-call analyst reads each business day.
- **Triage and disposition.** The Security Team validates each relayed report against the fielded system within 3 business days and rates it on the VPMP's tiers. Every report gets a written disposition, sent back through DC3, including duplicates and rejections. A confirmed finding enters the VPMP's remediation path on the same terms as a scanner or penetration test finding, and the POA&M if it misses its deadline.
- **Coordinated disclosure.** DC3 agrees a disclosure date with the researcher at triage, from KESTREL's remediation estimate. KESTREL updates DC3 at each milestone and at least every 30 days, so the researcher is kept informed. What KESTREL may say publicly is agreed with the PSO and the foreign disclosure officer at triage. The researcher is credited through DC3's acknowledgments unless they decline.

**Evidence collection.** *Traces to AP-5.11.1.* The pipeline files its own evidence as each artifact is produced. The [evidence register](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/pipeline.yaml) names each artifact type, the job that writes it, and the activity whose work it records. At the end of each release pipeline, a collection job on the release runner fetches each type from its job and files it in the program evidence repository under the release's tag. A second job files each night's runtime audit results under the day's date. Each artifact carries its activity, outcome, and controls as metadata, with the release, environment, pipeline, production time, and SHA-384 hash. The controls come from the outcome's claims in the SADD, so no one tags an artifact by hand. A release pipeline missing a job the register names fails the collection, so a release never ships with a gap in its evidence.

**Evidence freshness.** *Traces to AP-5.11.2.* A [freshness report](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/freshness.py) runs each night after the runtime audit's collection. A release's artifacts stay current while that release is the newest for its project, up to one year. The runtime audit's results stay current for two days, since the audit runs every night. An evidence record stays current for its activity's ConMon period plus 14 days of grace. The report places every control the Application focus area claims in one of three states: current, stale, or missing. Missing controls are listed first, since nothing supports them at all. Stale and missing controls go to the Platform Team's queue.

**Evidence export.** *Traces to AP-5.11.3.* Each quarter, and on demand before an assessment, the Platform Team runs the [export](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/export.py). It writes the current evidence set as OSCAL 1.1.2 assessment results, with one observation per artifact or record and a link to it in the repository. The stale and missing controls travel with it as properties. The export records no findings, since a finding is the SCA's judgment in the traceability artifact. The flow is one way, so a correction is made at the source and reaches the next export.

---

## 7. Penetration Testing

*Traces to AP-3.5.1, AP-3.5.2, and AP-3.5.3. From Phase 2.*

**NIST Control Mapping:** CA-8 (full), CA-8(1) (partial), SA-11(5) (partial).

**Provider and independence.** The penetration testing provider tests under contract C28, whose clause KC-84 requires rules of engagement for each test. The provider designs, builds, and operates no part of KESTREL. Its testers report to the ISSM, who scopes each engagement, so the PMO ISSE never scopes a check on the design they wrote. Testers are enrolled as outside defenders under AMP Section 1, and they hold the engagement's group only for its window.

**Schedule.** All of KESTREL is tested at least once a year, and the paths reachable from outside every six months. The annual cadence is a floor. A new spoke or segment, a new or changed interconnection, a new external API, a change to how people or workloads authenticate, or a major mission release schedules a test of what changed. That test runs before the change is fielded, or within 30 days after when the AO accepts the schedule. The first full test, PT-2029-01, runs from 2029-02-05 to 2029-02-23, with its report due 2029-03-09. The first external test follows in August 2029.

**Rules of engagement.** Every engagement's rules include production, credential theft and reuse, privilege escalation toward Tier 0, and the key integrations. Those are the interconnections, the cross domain transfer paths, the Entra ID and Active Directory trust, and the pipeline. Testers also try again the vendor split and the Dev/Test to production deny that the segmentation probe checks. Denial of service, changes to mission data, and testing of live aircraft are forbidden. Fleet systems are tested only on a spare ground control station and spare datalink equipment on the bench, or on the simulator. The tester stops and calls the ISSM on reaching mission data in the clear, on any sign of a real intruder, or on any effect on operations. The CSSP is told of each window five days ahead.

**Findings.** *Traces to AP-3.5.2.* Each finding enters the VPMP's remediation path, as a vulnerability disclosure finding does. The tester rates the VPMP's four inputs for what the finding gave them, and the tier and deadline follow from the VPMP's decision model. The finding is then ranked with every other vulnerability under the Risk Management Program Charter's Section 5. The report also rates each finding on the charter's Section 1 scale, and one rated Moderate or above enters the risk register. A finding that misses its deadline becomes a POA&M item with the source Penetration test. A proposed fix is validated by repeating the technique that produced the finding, not by reading the fix against the finding's description. The record says whether the fix removed the one instance or the pattern behind it.

**Retest and closure.** *Traces to AP-3.5.3.* The tester who found a finding retests it by retrying the original attack path, and the finding closes only when that attempt fails. The retest record states what was retried and what happened. A finding closed by a compensating control rather than a fix also needs a granted acceptance under Risk Acceptance Process. Its retest shows what the control blocks, for that decision.

**The record.** [`pentest.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/pentest.yaml) holds the scope, the rules every engagement must include, the schedule, and each finding. [`check.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/check.py) holds it to the contract, the VPMP, the ranking model, the POA&M, and the risk register. [`rank.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/rank.py) gives each open finding to the remediation ranking.

---

## Appendix: Reference Catalogs and Configuration Baselines

Each item below is living data that the pipeline or a team consults, kept where its tool reads it.

**Control-to-Requirement Traceability** *(AP-1.3.1)*: Each control in the AO-tailored baseline that an application implements, with the requirements in Section 2 that stand behind it. Generated from the requirement register, and checked against the SCTM.

<!-- requirement-trace:start -->
| Control | Why an application implements it | Requirements |
|---|---|---|
| AC-3 | Every application decides access to its own objects and functions | APR-004, APR-005, APR-024 |
| AC-4 | Applications that export or release data enforce the payload vendor split and releasability on the way out | APR-005, APR-007, APR-013 |
| AC-6 | Application roles grant only what each function needs | APR-004, APR-006 |
| AC-12 | The application ends its own sessions on idle and absolute limits | APR-008 |
| IA-2 | Every user is identified and authenticated through the identity provider before any access | APR-001, APR-002 |
| IA-2(1) | Privileged users reach applications only through the identity provider's multifactor sign-in | APR-001 |
| IA-2(2) | Non-privileged users reach applications only through the identity provider's multifactor sign-in | APR-001 |
| IA-8 | Partner users authenticate through the same identity provider | APR-001 |
| IA-11 | Applications require fresh authentication before privileged and bulk actions | APR-003 |
| SC-23 | Applications protect the authenticity of each session and token they accept | APR-002, APR-008, APR-009 |
| AU-2 | Applications log the event types the program selects | APR-018 |
| AU-3 | Each application event carries who | APR-018 |
| AU-3(1) | Events also carry the object and the trace identifier | APR-018 |
| AU-8 | Event times come from the synchronized system clock in UTC | APR-018 |
| AU-9 | Applications cannot alter or delete the events they emit | APR-019 |
| AU-12 | Applications generate their events through the shared logging library | APR-018 |
| SC-5 | Applications limit request rates and sizes so one caller cannot exhaust them | APR-014 |
| SC-8 | Applications accept and make connections only over the approved TLS | APR-020 |
| SC-8(1) | Applications rely on cryptographic protection in transit | APR-020 |
| SC-12 | Applications take keys and secrets only from the program's key services | APR-021, APR-023 |
| SC-13 | Applications use only the CNSA algorithms through FIPS 140-3 validated modules | APR-020, APR-021, APR-022 |
| SC-18 | Browser applications restrict the code a page may load and run | APR-016 |
| SC-28 | Applications that store CUI encrypt it at rest | APR-021 |
| SC-28(1) | Personal and vendor-restricted fields are encrypted with field-level keys | APR-021 |
| SI-10 | Applications validate every input on the server | APR-010, APR-011, APR-012, APR-013, APR-015 |
| SI-11 | Applications show users generic errors and keep detail in the logs | APR-017 |
<!-- requirement-trace:end -->

**Approved Component and Paved-Road Template Catalog** *(AP-2.2.2, from Phase 2)*: Two parts, held in GitLab.

- **Products.** The open-source and source-available products the Security Implementation Plan selects, such as PyRIT, promptfoo, and Threagile. The Security Team admits each one after checking its license, provenance, and maintenance. It also checks for any call outside the boundary. Remote features and telemetry must be turned off, as with promptfoo and SonarQube for IDE. Each product is mirrored through Artifactory. Program counsel confirms a source-available license first. The supply chain risk management plan's review applies too.
- **Libraries and templates.** The vetted libraries for each approved language, plus one service template per language. Each template comes with Entra ID sign-in, the platform cryptography libraries, schema input validation, and Splunk logging already wired in. Every new service starts from one.

**Runtime Configuration Baseline** *(AP-4.4.1 and AP-4.4.2)*: The [runtime baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/runtime-baseline/baseline.yaml) states each setting as a required value and names what enforces it. Each release keeps a versioned copy and records its own interfaces, allowed origins, and workload identities. Admission refuses a pod that breaks the image, privilege, filesystem, resource, or network policy settings. Before the release key signs, a [stage job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/runtime-baseline.gitlab-ci.yml) checks every other setting. Conftest reads the release's rendered manifests against its copy. A probe then tests the release running in stage for its transport, headers, cookies, CORS, debug endpoints, and the security events it sends Splunk. A failed setting blocks the release unless an unexpired runtime waiver in the hardening waiver register covers it. Its defaults are these:

- **Identity:** a workload identity per service, with no shared or long-lived credential
- **Privileges:** a non-root user, dropped capabilities, and a read-only filesystem
- **Limits:** resource limits set
- **Network policy:** a namespace that denies all traffic both ways, allowing only the flow map's approved flows
- **Interfaces:** only the interfaces the threat model lists exposed
- **Transport:** TLS 1.3, or TLS 1.2 with the CNSA suites only where KMP Section 1 allows it
- **Response headers:** CSP `default-src 'self'` with no third-party sources, HSTS, `X-Content-Type-Options: nosniff`, and `frame-ancestors 'none'`
- **Cookies:** Secure, HttpOnly, and SameSite=Strict
- **CORS:** only the origins listed in the baseline
- **Logging and diagnostics:** logging to Splunk, with debug endpoints and stack traces turned off

---

## Approval

**Approved By:** The Configuration Control Board, chaired by the chief engineer, as version 1.0, after the Security Team's review. Decision [CCB-2027-035](Configuration-Control-Board-Decision-Log). Each later version went back to the board, under the decisions below.

| Versions | Decisions |
|---|---|
| 1.1 to 1.3 | [CCB-2027-039](Configuration-Control-Board-Decision-Log), [CCB-2027-041](Configuration-Control-Board-Decision-Log), and [CCB-2027-047](Configuration-Control-Board-Decision-Log) |
| 1.4 to 1.7 | [CCB-2027-056](Configuration-Control-Board-Decision-Log), [CCB-2027-064](Configuration-Control-Board-Decision-Log), [CCB-2027-065](Configuration-Control-Board-Decision-Log), and [CCB-2027-072](Configuration-Control-Board-Decision-Log) |
| 1.8 to 1.10 | [CCB-2027-080](Configuration-Control-Board-Decision-Log), [CCB-2027-081](Configuration-Control-Board-Decision-Log), and [CCB-2027-084](Configuration-Control-Board-Decision-Log) |
| 1.11 | [CCB-2027-090](Configuration-Control-Board-Decision-Log) and [CCB-2027-091](Configuration-Control-Board-Decision-Log) |
| 1.12 | [CCB-2027-096](Configuration-Control-Board-Decision-Log) |
| 1.13 | [CCB-2027-101](Configuration-Control-Board-Decision-Log) and [CCB-2027-104](Configuration-Control-Board-Decision-Log) |
| The first annual review's revision | [CCB-2027-121](Configuration-Control-Board-Decision-Log) |

**Circulated To:** the Platform Team, the mission teams, the Data Team, the ML Team, the Security Team, and the CSSP.

**Approval Date:** 2027-11-06.

**Distribution and changes.** The ASP is CUI and is read on the program wiki by KESTREL staff only. The PMO ISSE alone edits it, and the Platform Team proposes changes to the pipeline sections through the PMO ISSE. Every change after version 1.0 returns to the Configuration Control Board before it takes effect.

---

## Periodic Review and Revision

**Review Cadence:** Annually, as a floor. The first annual review is recorded in [its review record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/AP-6.1.3/2028.md), and the next falls a year after it.

**Revision Triggers:**
- A change to the coding standard, the approved languages, the hardening benchmarks, or the component catalog
- A change to a release threshold or the scoring model
- A new kind of application, such as the first agent with tools that reach the fleet
- A change to the application threat landscape, such as a new class of attack on agents
- A change to a governing requirement
- A material finding from the Branch Protection Compliance Report or the Unified Vulnerability Dashboard showing practice no longer matches this plan
- A product substitution recorded in the Security Implementation Plan, for any product this document names
