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
| ASP Version | 1.12 |
| Date | 2028-03-27 |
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

---

## Purpose and Scope

This ASP covers every piece of software KESTREL builds or hosts inside its authorization boundary. That includes the mission teams' applications, the Data Team's ingest code, and the Platform Team's automation. It also covers the AI use cases and agents, and the COTS products KESTREL runs itself. It does not cover the provider services KESTREL inherits, though a new one still enters through Section 1. Remediation deadlines for flaws found after release belong to the Vulnerability and Patch Management Plan (VPMP). Model-specific testing belongs to the AI/ML Security Plan (AISP).

Certification to Field's Branch Protection Compliance Report (`AP-4.1`) and the Unified Vulnerability Dashboard (`AP-5.6`) check practice against this plan. Their findings feed the Splunk dashboards the owning teams and the PMO ISSE work from.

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

*Traces to AP-1.3.2, AP-1.4.1, AP-1.4.2, AP-1.4.3, AP-1.4.4, and AP-1.4.5.*

**Where the requirements come from.** The PMO ISSE derives them from the CCSD's control set. OWASP ASVS 5.0 Level 2 is the reference. Level 3 applies to anything partner-facing, internet-reachable, or callable by an agent. Each requirement enters the team's backlog as an acceptance criterion with a test that proves it. A product owner accepts no story until its security tests pass.

**The standing requirements.**

| Area | Requirement | How it is tested |
|---|---|---|
| Authentication | Users sign in only through Entra ID or Active Directory with a CAC or ECA credential. No application keeps its own accounts or passwords. | A request without a valid token is refused |
| Authorization | Access is denied by default and checked on the server for every object, scoped to the caller's team. | A test account for each role reaches only its own team's objects |
| Sessions | A session ends after 15 minutes idle and 8 hours in all. Sign-out ends it on the server. | A token used after either limit is refused |
| Input | Every input is checked on the server against a schema, and anything outside it is rejected. | Fuzzed and malformed inputs are rejected without an error trace |
| Output | Output is encoded for where it is shown. Errors show users a generic message, and detail goes only to the logs. | DAST finds no injection or reflected content |
| Logging | Sign-ins, access decisions, privileged actions, and data exports are logged to Splunk with the user, action, object, and result. | Each event appears in Splunk during the test |
| Cryptography | Only FIPS 140-3 validated modules through the platform libraries, with the TLS versions and algorithms KMP Section 1 sets. No team writes its own cryptography or fixes an algorithm in code, so the algorithm can change without a rebuild. | SAST finds no unapproved algorithm, library, or hardcoded algorithm choice |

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
| Medium or Low | Tracked by the owning team |

The PMO ISSE records the review in the threat model register as cleared or returned, with the run's findings kept as the gate snapshot. A returned model lists the findings left open, and building waits until each is mitigated in the design or accepted. A check holds every model's ledger to this table, so a gate cannot read cleared while a Critical or High finding is open. A COTS product's model covers the connections KESTREL builds around it, such as its sign-in, its stores, and its network path, and not the product's internals.

An accepted risk joins the Architecture Risk Tracking register (`AP-5.1`). A change that adds an interface, data flow, external connection, or agent tool makes the model stale. The pipeline catches it at merge (`AP-2.20`).

---

## 3. Secure Coding and Dependency Standards

*Traces to AP-2.2.1, AP-2.2.3, AP-2.2.4, AP-2.4.1, AP-2.4.2, AP-2.4.3, AP-2.4.4, AP-2.7.1, AP-2.7.2, AP-2.8.2, AP-2.8.3, AP-2.11.1, AP-2.11.4, AP-2.16.1, AP-2.16.2, AP-2.25.1, and AP-2.25.2.*

**The coding standard.** The [secure coding standard](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-standard/standard.yaml) holds this section's languages, prohibited patterns, required patterns, error handling rules, and build hardening as data a tool or reviewer can judge. Its pattern rules run in GitLab SAST beside GitLab's own, as High findings that hold a merge until the PMO ISSE approves it. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-standard/check.py) in the Validate infrastructure workflow holds the standard to this section, the rules, and the build template. The PMO ISSE reviews it each year against the flaw classes SAST and the penetration tests report.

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
| Release age | Published at least 14 days before first use | The quarantine window (`AP-2.7.3`), from Phase 2 |
| OpenSSF Scorecard | 5.0 or more for a new direct dependency | The Security Team reviewer |
| Repository age | At least 90 days for a new direct dependency | The Security Team reviewer |
| Lookalike names | Not imitating a reserved KESTREL name or a popular package | The Security Team reviewer |
| Signed release | A signature or provenance attestation where the ecosystem offers one, recorded | The Security Team reviewer |

Every change to a dependency manifest needs the Security Team's approval (`AP-2.18`), so the reviewer applies the criteria a tool cannot. Until the quarantine window starts in Phase 2, the reviewer also confirms a new version's release age.

**Package sources.** Builds resolve packages only through Artifactory, one ecosystem per approved language: Go, Python, npm for TypeScript, Maven for Java, and Cargo for Rust. Each ecosystem's [repositories](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/repositories.yaml) name the one upstream it may fetch from, and the firewall allows no other. C and C++ code builds only against vendor SDKs, which enter through vendor intake.

**Reserved names.** KESTREL's own packages are published only to Artifactory, under a reserved name. These are the kestrel.mil module path for Go, a kestrel- prefix for Python and Rust, the @kestrel scope for npm, and the mil.kestrel group for Java. Artifactory refuses those names from every public index, so a build that cannot find one fails rather than taking a stranger's package. The list of internal package names is not shared outside KESTREL.

Xray and GitLab Dependency Scanning check these at every merge request. A component that fails cannot merge without an exception under Risk Acceptance Process (`RK-1.4`). The exception records the reason, the compensating measure, and a review date.

**Software bill of materials.** Every image a build pushes gets a CycloneDX 1.6 SBOM. Syft reads the pushed image itself by its digest, so the SBOM lists the package versions the build resolved and shipped, not the ranges a manifest declared. Cosign attaches the SBOM to the image as a signed attestation in Artifactory, keyed to the image's digest rather than a version tag. Artifactory runs no cleanup policy on KESTREL's images, so an SBOM stays as long as the image it describes. The release pipeline verifies the attestation before the release key signs, and a release without one stops (Section 5).

**Distribution.** Anyone with read access to Artifactory retrieves an image's SBOM by its digest with `cosign verify-attestation`, which also proves the SBOM came from KESTREL's pipeline. The Government customer, the SCA, and other consumers without that access ask the PMO ISSE, and the Platform Team sends the verified SBOM over the approved HTTPS or SFTP transfer within five business days. The [pipeline template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/sbom.gitlab-ci.yml) does the work, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_sbom.py) in the Validate infrastructure workflow tests it. Packages other than images, such as the Python and Go packages KESTREL publishes, get no SBOM yet. Matching SBOMs against new vulnerability data in Dependency-Track starts in Phase 2.

**Install scripts.** No package's install script runs in a build. Every runner sets each job to skip npm and Yarn package scripts and to install Python packages from wheels only, so no setup.py runs. A Python package published only as source needs the Security Team's approval at dependency review. The Platform Team then builds its wheel once, in an isolated job with no credential, scans it, and publishes it to the local repository. Cargo build scripts and Maven plugins cannot be turned off, since the build needs them, so the dependency scan reads them first.

**Malware scanning.** ClamAV scans at four points, under the [scanning register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/malware/scanning.yaml):

- The dependencies a build resolved, before the build uses them
- The build's outputs, before anything is published, and each vendor delivery at intake
- Each pushed image, layer by layer, before it is signed
- Everything the package mirror cached in the previous 26 hours, each day

A scan refuses signatures more than seven days old, and flags any archive it cannot open or any file too large to scan. Xray blocks the download of any package version it knows is malicious.

**Quarantine.** A flagged file fails its build. The pipeline uploads the sample to the quarantine repository, which no build resolves from, with its signature and source as properties. It then removes the pushed image or the mirror's cached copy. Splunk raises a high-severity finding for the on-call analyst, and the Security Team handles it as an incident under the IRP, not as a failed test.

**Base images.** Every image starts from one of the Platform Team's golden images, built on Iron Bank and pinned by digest. Each build records its image's base, every stage's base, and every image it copies tools from, each by digest, with the repository and upstream registry it came through. Cosign attaches that record to the image as a signed attestation. A base not pinned by digest, or not a golden image, fails the build, and the image is never signed.

**Infrastructure as code.** GitLab IaC Scanning checks every OpenTofu file, Kubernetes manifest, Containerfile, and Ansible playbook on each commit and merge request. A new Critical or High finding holds the merge until the PMO ISSE approves it, the same threshold as SAST, and Conftest checks each rendered plan before it applies. The scanner's rules follow the baselines Baseline Configuration Standards publishes. Every disabled rule, per-file suppression, and dismissed finding needs an entry in the [IaC baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/iac/baseline.yaml) with its reason, an ISSO's approval, and a review date. The Security Team reviews the baseline each quarter, and a check fails on any suppression the baseline does not record.

**Network policy.** Every workload runs in a namespace generated from the approved flow map, which denies all traffic both ways and allows only the team's mapped flows. A release may carry a network policy only when it matches an approved one word for word, and may carry no namespace or Cilium policy of its own. The pipeline's manifest gate refuses anything else, and admission refuses a pod whose namespace has lost its default-deny policy. A new flow is added to the flow map first, through Communication Requirements Mapping (`NE-1.5`).

**Secret scanning.** Source code lives on performer laptops, so KESTREL scans for secrets at four points, under the [secret scanning settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/settings.yaml):

- **Before a commit.** Every repository carries a Gitleaks pre-commit hook, which the performer installs on each laptop. It scans the staged change and refuses the commit on a match. A developer can skip it, so it saves a rotation rather than enforcing anything.
- **At the push.** GitLab's secret push protection is on for the whole KESTREL group, with no project excluded, and rejects a push carrying a known credential pattern. It is the enforcing control. A skip, by push option or commit message, is recorded as an audit event, and Splunk raises it. The Security Team treats each skip as a disclosure until it adjudicates the push a false positive.
- **In every pipeline.** A scan execution policy runs GitLab pipeline secret detection in every pipeline on every branch, which no project can remove. A new finding holds the merge until the Security Team approves it as a false positive, even when it was dismissed in the merge request.
- **Across history.** The same policy scans each project's full history every Sunday. A repository is also swept in full when it is onboarded, after a force push, and when the rules change.

Push protection uses GitLab's high-confidence default patterns and reads no custom rules. The hook and the pipeline therefore add KESTREL's own formats to the defaults: literal directory bind passwords, literal state passphrases, Splunk collector tokens, and Atlassian personal access tokens. One [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_secret_detection.py) holds the hook's rules and the pipeline's ruleset to the same content, and tests each rule against a sample. A secret found in history is rotated first, revoked second, and removed from history last, since clones and backups still hold it. The first sweep of KESTREL's own repository found 13 matches across 262 commits, and the Security Team adjudicated every one a false positive.

**Pipeline credentials.** A pipeline job obtains every credential it uses in one of four ways, and the [credential register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/credentials.yaml) records which. The runner's workload identity signs in to Azure, and GitLab issues an ID token for each service the job calls, scoped to that one service. A GitLab job token covers calls back to GitLab, and both kinds of token expire with the job. Any secret still needed, such as a GitLab access token or a state passphrase, is read from Key Vault at run time, and only the runners the register names may read it. No CI/CD variable holds a credential, because GitLab shows a variable to anyone who can change the pipeline. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_credentials.py) in the Validate infrastructure workflow fails a template that reads an unregistered credential or a secret its runner was not granted. A daily [audit](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/ci_variable_audit.py) reads every group and project variable in GitLab and reports any that is not in the register, without printing a value.

---

## 4. Adversarial Code Review

*Traces to AP-2.10.1 and AP-2.10.2. From Phase 2.*

**Which changes need it.** A change needs adversarial review when it touches any of these.

- Authentication, authorization, or session handling
- Cryptography or key use
- Partner release logic
- The code that keeps payload vendor A and B data apart
- Any tool an AI agent can call, or an agent's instructions and tool configuration
- A new trust boundary or external interface, as the threat model shows

GitLab code owners mark these paths. The Security Team's approval is then a required check, so the merge button stays unavailable until it is given.

**Who reviews.** A Security Team member who holds the team's reviewer designation. The designation follows three reviews done alongside a designated reviewer. The reviewer is never from the authoring team.

**What the reviewer tries.** The reviewer reads the change as an attacker would. They try to bypass the control it implements, chain it with known weaknesses, and abuse logic the scanners cannot see. For an agent tool, they also try to make the agent misuse it. Any AI-assisted analysis runs on a model hosted in ML Prod.

**The record.** The review note on the merge request lists the attack paths tried, the findings, and how each was settled. A finding left open becomes a ticket with the VPMP's deadline. Code the coding agent wrote gets the same review as any other change.

---

## 5. Release Risk and Registry Hygiene

*Traces to AP-4.1.1, AP-4.1.2, AP-4.2.1, AP-4.2.2, AP-4.3.1, AP-4.3.2, AP-4.5.1, AP-4.7.1, AP-4.7.2, and AP-5.4.1.*

**Branch protection.** Every repository in the KESTREL group meets the [branch protection standard](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/branch-protection.yaml). No one pushes or force pushes to a protected branch, and a merge needs a passing pipeline, the code owners' approval, and a second reviewer. Neither the author nor anyone who committed to the change may approve it, and every commit is signed. GitLab enforces the review rules at the group through an approval policy that no project can loosen and no user, role, or token can bypass. The group's push rule rejects unsigned commits.

**Drift.** A daily [scan](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/branch_protection_scan.py) reads each repository's settings from GitLab and compares them with the standard. It opens an issue in a repository that has drifted, naming the settings to restore, for the team that owns the subgroup. The team restores them within five business days, and the next scan closes the issue. A repository that cannot conform, such as a vendor's mirror, needs an exception the ISSM approves. It names the rule, the compensating measure, and an expiry no more than 90 days out.

**The approval record.** GitLab streams every review, approval, dismissal, and override in the group to Splunk, which hashes each batch it writes. No Platform Team administrator holds a Splunk role that could change it. Splunk raises a finding on any bypass of the approval policy or branch protection, any merge with a policy violation, any change to the central policy, and any day the stream falls silent.

**Separation of duties.** Before the release key signs, the release pipeline resolves every approver and author of each merge in the release to a person through Entra ID, by employeeId. It refuses the release when an approver is also an author or committer under another account, or is a bot or an agent. It also refuses an approver who cannot be resolved, or who is not in the project team's developer group or the Platform Team, Security Team, or Program Office groups. The [rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/merge-separation.yaml) name those groups.

**Bundle integrity.** When the release runner assembles a release bundle, it records the SHA-256 digest of every file and image in a manifest, and signs the manifest with the release key. Before each deployment to a production spoke or an on-premises target, a job verifies the signature and every member against the manifest. The deployment job repeats the check in its own workspace. A changed, missing, or added member stops the deployment with no override. Splunk raises a critical finding, and the Security Team works it as an incident.

**Registration at release.** Before the release key signs anything, the release pipeline completes the application's Assets record. It refuses an application with no record, one still proposed, or one retired. It then records the release's version, environment, endpoints, repository, commit, and image digest, and marks the application fielded.

**The record's values.** Owner, mission criticality, and classification use the tagging framework's values, and a release never changes them. Mission criticality is the worse of what the application's loss and a wrong output would do, so it can differ from the segment it runs in. An AI application takes the rating the AI/ML Security Plan gives its use case, and an application's threat model carries the same rating as its record. Recovery objectives belong to the segment or backed-up system the application runs in. A retired record is kept with its date and reason. First-party and third-party records share these fields, so the inventory answers who owns what and where it runs in one place.

**Conditions that block outright.** A release cannot proceed while any of these hold.

- An open Critical finding from any scanner
- An open High finding from SAST, dependency, container, or DAST scanning
- A verified secret in the code or its history
- A missing signature, provenance attestation, or SBOM
- A failed runtime baseline check in stage (appendix)

**The score.** Every other open finding adds points. Each scanner's severity is first mapped onto one scale, from Critical to Low.

| Finding | Points |
|---|---|
| High from IaC, API fuzzing, or ASD STIG checks | 8 |
| Medium from any scanner | 3 |
| Low from any scanner | 1 |

Points double for anything partner-facing, internet-reachable, or callable by an agent, as intake recorded.

**The threshold.** A release scoring 20 or less carries Very Low residual risk and proceeds on the pipeline's evidence. Every release is CCSD row 10, so a release scoring above 20 goes to the PMO ISSE. The PMO ISSE sends it back, or approves it once fixes or compensating measures bring it back to Very Low. Anything still above Very Low goes to the AO under Risk Acceptance Process (`RK-1.4`). Open findings in a release that proceeds become tickets with the VPMP's deadlines.

**Registry retention, from Phase 2.** Artifactory keeps these images:

- Every fielded release
- The certified release before it, for rollback (`AP-4.6`)
- Every release baselined to the IL6 enclave

Candidate builds are kept for 90 days, and dev/test images for 30. A weekly job deletes any image past its window that no running deployment, tagged release, or rollback target references. A monthly report shows where the registry departs from these rules.

---

## 6. Runtime Protection and Vulnerability Disclosure

*Traces to AP-5.9.2 and AP-5.10.1.*

**RASP policy, from Phase 4.** Contrast Protect instruments the analyst portal, the signals workbench, the partner API, and the LLM analyst assistant's front end. Each starts in monitor mode. It moves to blocking after 30 days without an unexplained false positive, with the Security Team's approval.

| Treatment | Detection classes |
|---|---|
| Blocked | SQL and command injection, path traversal, unsafe deserialization, expression language injection, XML external entities |
| Logged and reported | Cross-site scripting, method tampering, and probing that matches no rule |
| Suppressed | None today. A suppression needs the Security Team's approval and is reviewed each quarter. |

Every event goes to Splunk. No application deviates from this default yet. A deviation is recorded here with its reason.

**Vulnerability disclosure, from Phase 2.** KESTREL's internet-reachable endpoints are enrolled in the DoD Vulnerability Disclosure Program, which DC3 runs.

- **Scope.** The endpoints behind the access point, up to the sign-in page. Every role needs a CAC or ECA credential, so nothing past sign-in is in scope. The PMO ISSE confirms this scope with DC3 at enrollment.
- **Allowed testing.** What the DoD program's policy permits. Denial of service, social engineering, and physical testing are never allowed.
- **Response times.** DC3 acknowledges each report and sets disclosure timing. The Security Team triages each relayed report within 3 business days, and the fix follows the VPMP's deadlines.
- **Intake.** DC3 relays reports to the Security Team's monitored Jira queue, which the Security Team lead owns. Each report is tracked to closure like a penetration test finding.

---

## Appendix: Reference Catalogs and Configuration Baselines

Each item below is living data that the pipeline or a team consults, kept where its tool reads it.

**Approved Component and Paved-Road Template Catalog** *(AP-2.2.2, from Phase 2)*: Two parts, held in GitLab.

- **Products.** The open-source and source-available products the Security Implementation Plan selects, such as PyRIT, promptfoo, and Threagile. The Security Team admits each one after checking its license, provenance, and maintenance. It also checks for any call outside the boundary. Remote features and telemetry must be turned off, as with promptfoo and SonarQube for IDE. Each product is mirrored through Artifactory. Program counsel confirms a source-available license first. The supply chain risk management plan's review applies too.
- **Libraries and templates.** The vetted libraries for each approved language, plus one service template per language. Each template comes with Entra ID sign-in, the platform cryptography libraries, schema input validation, and Splunk logging already wired in. Every new service starts from one.

**Runtime Configuration Baseline** *(AP-4.4.1)*: The [runtime baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/runtime-baseline/baseline.yaml) states each setting as a required value and names what enforces it. Each release keeps a versioned copy and records its own interfaces, allowed origins, and workload identities. Admission refuses a pod that breaks the image, privilege, filesystem, resource, or network policy settings. The other settings are checked against the running release in stage from Phase 2, and the owning team confirms them at Certification to Field until then. Its defaults are these:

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

**Approved By:** The Configuration Control Board, chaired by the chief engineer, as version 1.0, after the Security Team's review. Decision [CCB-2027-035](Configuration-Control-Board-Decision-Log). Version 1.1, to the appendix, went back to the board under [CCB-2027-039](Configuration-Control-Board-Decision-Log), version 1.2, to Section 3, under [CCB-2027-041](Configuration-Control-Board-Decision-Log), and version 1.3, to Section 1, under [CCB-2027-047](Configuration-Control-Board-Decision-Log).

**Circulated To:** the Platform Team, the mission teams, the Data Team, the ML Team, the Security Team, and the CSSP.

**Approval Date:** 2027-11-06.

**Distribution and changes.** The ASP is CUI and is read on the program wiki by KESTREL staff only. The PMO ISSE alone edits it, and the Platform Team proposes changes to the pipeline sections through the PMO ISSE. Every change after version 1.0 returns to the Configuration Control Board before it takes effect.

---

## Periodic Review and Revision

**Review Cadence:** Annually, as a floor. The first review falls in Phase 2, due 2028-11-06.

**Revision Triggers:**
- A change to the coding standard, the approved languages, the hardening benchmarks, or the component catalog
- A change to a release threshold or the scoring model
- A new kind of application, such as the first agent with tools that reach the fleet
- A change to the application threat landscape, such as a new class of attack on agents
- A change to a governing requirement
- A material finding from the Branch Protection Compliance Report or the Unified Vulnerability Dashboard showing practice no longer matches this plan
- A product substitution recorded in the Security Implementation Plan, for any product this document names
