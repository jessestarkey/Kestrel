> **Notional system.** KESTREL is fictional. This page stands in for a governing document in KESTREL's self-hosted Confluence. Its names, thresholds, and decisions are invented to show a completed AI/ML Governance Charter.

# KESTREL AI/ML Governance Charter

This charter sets out how KESTREL decides which AI it builds and runs, and on what terms. It covers the use case inventory, the program-level AI threat assessment, the responsible AI policy, and the AI/ML Governance Review Board. It also covers the regulatory mapping, the risk tiering of AI suppliers, and a quarterly posture report. It carries out the design decisions in the [Governance](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/11-governance.md) and [Artificial Intelligence](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/06-artificial-intelligence.md) sections of the SADD. The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/11-governance.md) is the record of each product selection.

This charter governs use cases. The AI/ML Security Plan (AISP) governs how models are built, tested, and served. Each model's threat model and model card stay with the model.

**NIST Control Mapping:** None for the charter as a whole. It bundles the AI/ML governance outcomes for the board and the teams that bring it use cases. Each section carries its own mapping.

> **When each section takes effect.** Sections 1 and 4 take effect in late Phase 1, so the board can approve the first use cases before training. Until the responsible AI policy in Section 3 is issued, the board judges use cases against the AISP. Sections 2, 3, 5, 6, 7, and 8 take effect in Phase 2.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| Charter Version | 0.10 |
| Date | 2028-09-11 |
| Prepared By | PMO ISSE, with the chief engineer as board chair, the privacy officer, program legal counsel, the ML Team lead, and the intelligence mission leads |
| Approved By | Each section's own authority, as listed under Approval |
| Source SADD Version | 1.0 |
| Source SIP Version | 0.22 |
| Classification / Handling | CUI |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-25 | PMO ISSE | Initial draft |
| 0.2 | 2026-11-25 | PMO ISSE | Recorded the coding agent's persistent memory, which the board reviews again before the agent is fielded, and named each tier's assurance level as the AISP sets it |
| 0.3 | 2027-12-11 | PMO ISSE | Section 1 approved. Sharpened the tier criteria so an action a person approves no longer counts as acting alone, and added data sensitivity and who can reach the model. Generated the inventory from its register, and recorded the vendor AI features the discovery sweep checks |
| 0.4 | 2027-12-13 | PMO ISSE | Section 4 approved, with the board's roster, how its decisions and conditions are recorded and verified, and the residual risk it recommends to the AO |
| 0.5 | 2027-12-16 | PMO ISSE | Every use case now reaches the board with a draft threat model, and every approval carries a finished threat model as a standing condition |
| 0.6 | 2027-12-17 | PMO ISSE | The inventory records the board's first decisions, approving all seven use cases |
| 0.7 | 2028-01-08 | PMO ISSE | Added Section 7 for the AI KESTREL uses in its own security work, following SABER v2.0, under decision CCB-2027-077. The Posture Report is now Section 8 |
| 0.8 | 2028-07-18 | PMO ISSE | Linked each use case to the model versions it runs on in Section 1 |
| 0.9 | 2028-08-05 | PMO ISSE | Added the generated security posture tables to Section 8 |
| 0.10 | 2028-09-11 | PMO ISSE | Mapped Section 5 to the AI regulatory requirements and added the quarterly regulatory watch |

---

## Purpose and Scope

This charter is the single reference for everyone who proposes, approves, or oversees AI on KESTREL. It covers every AI use case inside the boundary, wherever its model runs. It also covers AI features vendors switch on inside products KESTREL owns. Each section revises on its own trigger, as Periodic Review and Revision lists.

---

## 1. AI/ML Use Case Inventory and Risk Tiering

*Traces to GV-4.1.1, GV-4.1.2, GV-4.1.3, and GV-4.1.4.*

**NIST Control Mapping:** PM-5 (partial), RA-3 (partial), and PM-11 (partial).

**How use cases enter.** Every AI use case enters through the application intake request with an AI section, under AI Use Case Intake and Onboarding (`AI-1.1`). The request names the sponsor, the data needed, any action the use case can take, and a proposed tier. The sponsor is the intelligence mission lead for a mission use case and the ISSM for a security use case. The engineering lead sponsors a development use case.

**Discovery.** Each quarter the PMO ISSE runs a discovery sweep, checking these against the inventory:

- Azure AI service usage in every subscription
- Procurement records for anything sold with AI
- AI features vendors have switched on in products KESTREL owns

The Azure check runs the Resource Graph query in `tools/ai/discovery.kql`. Each vendor feature is recorded in `tools/ai/discovery.yaml` with its state and how it is kept off. A feature not in the inventory must have no vendor host allowed by the firewall. Anything found that was never submitted goes through intake, or is switched off.

**What is registered.** The inventory registers the use case, meaning the decision or action the AI supports. Each entry links to the Jira Service Management Assets records of the model versions it runs on. A first-party model reads uncertified until Certification to Field registers a version, and a vendor model reads unregistered until it is registered under Section 6. The application inventory's record for each model lists the same use cases, and the inventory check fails if the two disagree. A change to one model therefore resolves to every use case it affects, through `tools/ai/impact.py`, which names each affected use case's version, tier, sponsor, and board decision. The chief engineer runs it for every model change request and model incident, and each sponsor it names is told. An entry survives retraining and a model swap, since only its links change.

**Risk tiers.** A use case's tier rises with what a wrong or manipulated output could do, and with any ability to act. Model size and sophistication do not set the tier.

| Tier | Criteria | Review | Testing | Reassessed |
|---|---|---|---|---|
| High | Can affect a flight, an aircraft, or a release to partners, or acts without a person approving each action, or produces mission output no person reviews | Full board | AI Cyber T&E at AL 4, red teaming, and the OT-adjacent assessment if it reaches the fleet | Every 6 months |
| Moderate | Produces mission output a person reviews before it is used, or acts only by proposing changes a person approves, such as code | Full board | AI Cyber T&E at AL 2 or AL 3, as the AISP sets | Every year |
| Low | Internal support with no mission effect, no ability to act, and none of the raising factors below | PMO ISSE desk review | AI Cyber T&E at AL 1 | Every year |

**Raising factors.** A use case is at least Moderate when it handles personal information beyond the account names in system logs, or partner or payload vendor data. The same holds when mission partners or other agents can call its inference interface.

**Reassessment.** A use case is re-tiered when its purpose, data sources, autonomy, or users change, not only its model. A tier increase sends the use case back to the board for a new decision.

**The inventory today.** The table below is generated from `tools/ai/use-cases.yaml`, which stands in for the Jira project. Each entry records its answers to the criteria above, and the check fails if a recorded tier differs from the one they give. Every entry stays proposed until the board decides it under Section 4.

<!-- ai-use-cases:start -->
| Use case | Sponsor | Models | Can act | Tier | Status | Reassess by |
|---|---|---|---|---|---|---|
| AIUC-001: Onboard detection | Intelligence mission leads | Onboard EO/IR and RF detection models | No, it cues the operator in flight | High | Approved | 2028-12-08 |
| AIUC-002: Cloud detection | Intelligence mission leads | Cloud EO/IR and RF detection models | No, analysts review every detection | Moderate | Approved | 2028-12-10 |
| AIUC-003: Imagery sanitizing | Intelligence mission leads | Person-detection model | No, but its misses reach partner releases | High | Approved | 2028-12-08 |
| AIUC-004: LLM analyst assistant with report search | Mission Team 1's mission lead | Foundation model deployment, embedding model | No | Moderate | Approved | 2028-12-10 |
| AIUC-005: Mission-planning agent | Mission Team 2's mission lead | Foundation model deployment | Yes, it drafts flight plans an operator approves | High | Approved | 2028-12-08 |
| AIUC-006: AI-assisted alert triage | ISSM | Foundation model deployment | No, it summarizes and takes no action | Low | Approved | 2028-12-10 |
| AIUC-007: Coding agent | Engineering lead | Foundation model deployment | Yes, it opens merge requests a developer approves, and keeps notes per repository and developer | Moderate | Approved | 2028-12-10 |
<!-- ai-use-cases:end -->

**Platform models.** A model adopted before any use case is listed here with its sponsor, provisional tier, and removal review date. It is reached only from ML Dev/Test until a use case is certified on it. KESTREL has none today.

**Review and retirement.** The PMO ISSE reviews the inventory each quarter with the discovery sweep. A retired use case is closed with its date and reason, and its model links are removed.

---

## 2. Program-Level AI Threat Assessment

*Traces to GV-4.2.1 and GV-4.2.2.*

**NIST Control Mapping:** None for the architecture baseline, and RA-3 (partial) for the ranking.

**Takes effect in Phase 2.**

**Architecture baseline.** Each year the PMO ISSE maps KESTREL's whole AI estate as one architecture in Threagile, kept as YAML in GitLab. The map covers trust zones, external interfaces, and the paths between models, use cases, and agents. It includes both agents and every use case on the foundation model. It is drawn from the SADD. It is updated whenever the SADD records a material change, such as a new use case, data path, or interface.

**Ranking.** The PMO ISSE ranks the MITRE ATLAS techniques that matter most across that map. Each technique is scored for likelihood and impact under the risk charter's method, not by how many findings it has. The program's custom Threagile image carries the AI risk rules, each citing its ATLAS techniques. The ranking uses each model's threat model and red team findings rather than repeating them. It goes to the board and to the ML and mission teams, and it feeds each model's threat model.

---

## 3. Responsible AI Policy and Principles

*Traces to GV-4.3.1 and GV-4.3.2.*

**NIST Control Mapping:** None. The SABER declines a mapping for this outcome, since its principles sit above any one control.

**Takes effect in Phase 2.** Until then, the board judges use cases against the AISP.

KESTREL adopts the DoD AI ethical principles. Each is written below as a commitment a reviewer can test a design against, mapped to the outcomes that enforce it.

| Principle | KESTREL's commitment | Enforced by |
|---|---|---|
| Responsible | Every use case has a named sponsor, and every model a named owner in the ML Team | AI Use Case Intake and Onboarding (`AI-1.1`), Model Registration and Inventory Logging (`AI-6.7`) |
| Equitable | Each detection model's recall in every tested condition stays within 10 points of its overall recall. Conditions include terrain, lighting, weather, and sensor type. | Out-of-Distribution Robustness Testing (`AI-5.5`), Model Deployment Risk Threshold Evaluation (`AI-6.5`) |
| Traceable | Analysts can see when AI contributed to a product, and every certified model traces to its data and code | Model Card Generation (`AI-5.8`), Dataset Lineage and Version Control (`AI-2.4`), AI-BOM Generation (`AI-4.15`) |
| Reliable | Each model meets its use case's certified thresholds in production, and drift beyond them triggers re-certification | Model Deployment Risk Threshold Evaluation (`AI-6.5`), Model Drift Detection and Alerting (`AI-9.1`) |
| Governable | No model commands an aircraft. A person approves every AI agent action affecting a flight. Every model can be withdrawn at once. | OT and Safety-Critical AI Governance (`AI-1.8`), Agentic Tool-Call/Action Output Validation (`AI-8.7`), Rollback/Kill-Switch Mechanism (`AI-8.14`) |

Evaluating performance across groups of people has no outcome to map to, since KESTREL's models do not decide about individuals. Section 5 records it as an open gap rather than forcing a fit.

The policy is part of every user's training on JKO.

> **Privacy.** This policy does not restate the privacy policy. KESTREL's program-wide privacy position lives there. This section covers only what AI adds on top.

---

## 4. AI/ML Governance Review Board

*Traces to GV-4.4.1, GV-4.4.2, GV-4.4.3, and AI-1.8.1.*

**NIST Control Mapping:** PM-11 (partial) for the review workflow. The prohibited use case list carries no mapping of its own, since its technical enforcement stays with AI-1.8.4.

**Takes effect in late Phase 1.**

**Members.** The program office charters the board, and the chief engineer chairs it. Its members are the PMO ISSE, the privacy officer, program legal counsel, the ML Team lead, and the use case's sponsor. The foreign disclosure officer joins for any use case the inventory marks as reaching a partner release. A quorum is the chair or the PMO ISSE, plus the privacy officer or counsel, the ML Team lead, and the sponsor. The program manager chartered the board on 2027-12-13. The roster below is generated from `tools/ai/board.yaml`.

<!-- ai-board:start -->
| Position | Holder | Joins |
|---|---|---|
| Chief engineer (chair) | Ruth Castellanos | Every review |
| PMO ISSE | Jordan Ellery | Every review |
| Privacy officer | Mei Hartigan | Every review |
| Program legal counsel | Samuel Okafor | Every review |
| ML Team lead | Ingrid Solberg | Every review |
| Foreign disclosure officer | Victor Alvarado | Partner-release reviews |
<!-- ai-board:end -->

**The review path.**

| Tier | Path | Turnaround |
|---|---|---|
| Low | A recorded desk review by the PMO ISSE, who may send it to the full board | 5 business days |
| Moderate | Full board | 10 business days |
| High | Full board | 10 business days |

Every use case reaches the board with a draft threat model, seeded from its intake answers, whatever its tier. The PMO ISSE reviews the draft at a desk review, and the full board at its review. Every use case gets one of three recorded decisions before any corpus is assembled or any engineering starts:

- Approved
- Approved with conditions, each naming its owner and deadline
- Rejected, with the basis stated

Every approval carries one standing condition: the finished threat model, due before any corpus is assembled.

**How decisions are recorded.** Every decision is recorded against its use case, with the date the intake request reached the board, who was present by position, the tier, and the outcome. `tools/ai/board.yaml` stands in for the Jira decision record. A decision is never edited. A changed outcome is a new decision that names the one it replaces. Each condition is written into the use case's intake record with its owner and due date. The PMO ISSE verifies every condition closed, with its evidence, at Certification to Field, and no use case is certified while one is open. A condition still open past its due date goes to the steering committee. A check in the validation workflow fails when any of these is missing, or when a decision's tier differs from the inventory's.

**Platform models.** The board admits a platform model for experimentation only, by a recorded decision. If no use case is certified on it by its recorded date, the board reviews it for removal.

**What the board decides and does not.**

| The board decides | It escalates | It may not decide |
|---|---|---|
| Whether a use case may proceed, and on what conditions | A disputed decision, or a condition overdue and still open, to the steering committee | Accepting risk, which goes through Risk Acceptance Process (`RK-1.4`) |
| A use case's tier | A condition the team will not accept, to the steering committee, and residual risk it will not resolve, to the AO as a recommendation through Risk Acceptance Process (`RK-1.4`) | Certifying a model, which is the PMO ISSE's Certification to Field |
| Treatment of each AI supplier finding, under Section 6 | | Approving a release to a partner, which is the foreign disclosure officer's |

**Prohibited use cases.** The board rejects these at intake without review:

- A model that commands an aircraft, its flight controls, or its payload
- A model or agent that selects or nominates targets without an analyst's judgment
- An agent whose action reaches a station by any path other than the operator approval queue (F34)
- A model or agent that changes a ground control station, launch equipment, or datalink setting
- An agent that loads keys, firmware, or models onto fleet equipment

Onboard detection models only cue the operator. Agent tool scoping enforces this list technically, under OT and Safety-Critical AI Governance (`AI-1.8`). The list is part of the AI and OT training for the ML Team, the mission teams, and Fleet Operations. The board reviews it each year.

**Reporting.** The board sends a posture report to the steering committee each quarter, as Section 8 sets out.

---

## 5. AI/ML Regulatory and Framework Mapping

*Traces to GV-4.5.1, GV-4.5.2, and GV-4.5.3.*

**NIST Control Mapping:** None. The SABER declines a mapping for this outcome, since its subject is the AI framework landscape rather than one control.

**Takes effect in Phase 2.**

| Source | Basis |
|---|---|
| DoD AI Cybersecurity Risk Management Tailoring Guide | Binding, as the AO directs |
| DoD AI ethical principles, and the Responsible AI strategy and implementation pathway | Binding departmental policy |
| NIST AI Risk Management Framework | Voluntary alignment |
| OWASP Securing Agentic Applications | Voluntary alignment, through SABER v2.0 |

The basis matters. An unmet binding requirement is a finding for the POA&M. An unmet voluntary one is a choice the board records.

The PMO ISSE breaks each source into testable requirements and maps each to the outcome that satisfies it. The rows join the Compliance focus area's regulatory mapping register (`CO-1.1`), not a second register here. An unmatched requirement becomes a gap with a named owner. The rows and their reverse index are on the [AI Regulatory Mapping](AI-Regulatory-Mapping) page, so a change to an outcome shows the requirements it reaches.

**The watch.** The PMO ISSE watches the AI policy landscape each quarter, in the same sitting as the general regulatory watch. A new or revised AI directive is assessed within a quarter of issue. The mapping is re-run each year, and sooner when a use case becomes agentic, can affect a flight, or takes in personal data. A check fails on any use case whose scope has changed since the mapping last ran.

**Permanently open gaps.** Three requirements have no technical control to map to. KESTREL records each as an owned gap instead of forcing it onto the nearest test.

| Gap | Owner | KESTREL's position |
|---|---|---|
| Documented human oversight | PMO ISSE | The approval gates are built, but their sufficiency is a judgment the board re-records each year |
| Disparate performance across groups of people | ML Team lead | KESTREL's models do not decide about individuals. The Equitable commitment in Section 3 covers performance across conditions instead. |
| Disclosure to people an automated decision affects | Program legal counsel | ISR subjects are not notified. Disclosure runs to analysts and product consumers through AI marking. |

---

## 6. AI/ML Vendor/Model Risk Tiering

*Traces to GV-4.6.1.*

**NIST Control Mapping:** RA-7 (partial).

**Takes effect in Phase 2.**

Each AI supplier starts at the tier the SCRM plan's vendor process gives it. The board then raises the tier for exposures a standard questionnaire does not ask about.

| Supplier and model | Starting tier | AI exposures | AI tier |
|---|---|---|---|
| Microsoft, for the Azure OpenAI foundation model | Moderate | Training corpus not attested. Model versions retire on the provider's schedule. Abuse monitoring is an exemption Microsoft grants, not a setting. If access ends, every LLM use case stops, with no fallback model. | High |
| OpenHands, the coding agent's open-source framework | Low | No supplier stands behind it. Its releases change agent behavior. | Moderate |
| Public pretrained backbones for the detection models | Low | Training data not attested, and a backbone could carry a backdoor. Each enters only through Artifactory after scanning. | Moderate |

Any supplier risk KESTREL chooses to carry goes through Risk Acceptance Process (`RK-1.4`). The board decides treatment but accepts nothing itself. Each vendor-delivered model is registered in Assets once its risk is treated, and each use case certified on it is then linked.

---

## 7. AI Assistance in Security Functions

*Traces to GV-4.7.1, GV-4.7.2, GV-4.7.3, and GV-4.7.4.*

**NIST Control Mapping:** None. Its source outcome declines RA-3, AC-4, and SA-9, which other outcomes hold.

**Takes effect in Phase 2.** Until then, the conditions the board set when it approved each assistant apply.

This section covers the AI KESTREL uses for its own security work, as distinct from mission AI. Each assistant is a use case in Section 1, decided by the board, so this section adds only the terms that apply because a security function relies on it.

| Assistant | Use case | May read | May produce | Decisions a person keeps | Model and data boundary | Fallback |
|---|---|---|---|---|---|---|
| AI-assisted alert triage | AIUC-006, decided under AIRB-2027-001 | Splunk alerts and the events behind them | A summary of each alert that cites the events it used | Every response, by the analyst on duty | Azure OpenAI in Azure Government at IL5, which may receive CUI but nothing from the IL6 side | The analyst triages from the alert and its events under the Incident Response Plan |

**Decision rule.** An assistant's output informs a security decision but never makes or approves one. A named person owns each decision, and every claim in the output links to its source record. A claim with no source record is treated as unverified, however plausible it reads.

**Accuracy.** Each quarter, the Security Team samples 50 of an assistant's outputs against an analyst's own review of the same records. The board withdraws the assistant if it misses what the analyst found in more than 5 percent of the sample, or asserts something the records do not support in more than 2 percent. The sample is repeated after any change of model version, since the provider can change the model behind a stable endpoint.

**Further assistants.** The SADD schedules the other AI-assisted security activities for Phase 4, from detection rule drafting to POA&M review. Each enters through AI use case intake and gains a row here before anyone relies on it.

---

## 8. AI/ML Governance Posture Report

*Traces to GV-4.4.4, AI-6.7.1, AI-6.7.2, and GV-4.6.3.*

**NIST Control Mapping:** PM-6 (partial).

**In effect from Phase 2.** The tables below are generated on every change from the registers that own each figure, so this section is the AI/ML estate's governance record, and it recomputes nothing. Each quarter the PMO ISSE exports the section with the demo clock's date (`tools/ai/posture.py`). The dated record lets the AO and the steering committee read it without access to any register, and it also feeds the leadership posture dashboard.

The measures come from four sources. First, use cases and tiers come from the inventory in Section 1. Second, decisions, conditions, and escalations come from the board's decision record in Section 4. Third, supplier tiers come from Section 6. Fourth, the regulatory gaps come from Section 5.

<!-- ai-posture-measures:start -->
| Measure | Value |
|---|---|
| Use cases by tier | High 3, Moderate 3, Low 1 |
| Use cases approved | 7 of 7, each under a recorded decision |
| Board decision backlog | 0 use cases awaiting a decision |
| Board conditions | 10 open of 10, the earliest due 2028-09-30 |
| Threat model conditions | 0 open of 7 |
| Escalations to the steering committee | 0 |
| AI suppliers by tier | High 1, Moderate 2, Low 0 |
| Open AI supplier findings | Not yet tracked, since Section 6's tiers are still proposed |
| Open regulatory gaps | 3, all permanent, in Section 5 |
<!-- ai-posture-measures:end -->

**Model inventory.** Each model's governance fields come from its Assets record, which Model Registration and Inventory Logging completes at certification. Vendor-hosted models are listed here until GV-4.6.3 registers them. Technical fields, such as artifact digests and training runs, stay in the model registry.

<!-- ai-posture-models:start -->
| Model | Vendor or publisher | Assets record | Approved environments | Accountable owner | Mission criticality | Classification | Use cases | Status |
|---|---|---|---|---|---|---|---|---|
| Onboard EO/IR and RF detection models | KESTREL | KMOD-001 | Ground segment configuration | ML Team lead | mission-critical | CUI | AIUC-001 | In development, not yet certified |
| Cloud EO/IR and RF detection models | KESTREL | KMOD-002 | ML Prod | ML Team lead | mission-essential | CUI | AIUC-002 | In development, not yet certified |
| Person-detection model | KESTREL | KMOD-003 | Mission data lake | Data Team lead | mission-essential | CUI | AIUC-003 | In development, not yet certified |
| Foundation model deployment | Microsoft | None until registered | Azure OpenAI in KESTREL's tenant | ML Team lead | From its registration | CUI | AIUC-004, AIUC-005, AIUC-006, AIUC-007 | Not yet registered, pending GV-4.6.3 |
| Embedding model | Microsoft | None until registered | Azure OpenAI in KESTREL's tenant | ML Team lead | From its registration | CUI | AIUC-004 | Not yet registered, pending GV-4.6.3 |
<!-- ai-posture-models:end -->

---

## Appendix: Reference Data and Live Registers

**Review Board Decision/Condition Tracking Record** *(GV-4.4.3)*: Every board decision, its tier, its conditions and their owners, and proof each condition closed before certification. It is held in Jira from late Phase 1, and `tools/ai/board.yaml` stands in for it.

**AI/ML Vendor/Model Risk Escalation and Remediation Register** *(GV-4.6.2)*: Every AI supplier finding, with its severity, treatment, owner, and target date, held in Jira.

**MITRE ATLAS Program-Level Threat Ranking** *(GV-4.2.2)*: The current ranking from Section 2, held in Confluence. The first is due in Phase 2.

**AI/ML Use Case Inventory** *(GV-4.1.1 and GV-4.1.3)*: The live inventory, held as a Jira project from Phase 1. Section 1 shows it as of this version.

The requirement-to-outcome traceability record (`GV-4.5.2`) is the AI Regulatory Mapping page. The SCTM still governs how each control is implemented. The model registries are summarized in Section 8, not kept here.

---

## Approval

| Section | Approved by | Status |
|---|---|---|
| 1. Use Case Inventory and Risk Tiering | The board's chair | Approved 2027-12-11 by Ruth Castellanos, chief engineer, as recorded in CCB-2027-058 |
| 2. Program-Level AI Threat Assessment | The ISSM | Pending |
| 3. Responsible AI Policy and Principles | The Configuration Control Board, as a standard under the Governance Program Charter | Pending |
| 4. AI/ML Governance Review Board | The program manager, who charters the board for the program office | Approved 2027-12-13 by Dana Whitfield, program manager, as recorded in CCB-2027-059 |
| 5. AI/ML Regulatory and Framework Mapping | The ISSM | Pending |
| 6. AI/ML Vendor/Model Risk Tiering | The ISSM, with any accepted risk routed through RK-1.4 | Pending |
| 7. AI Assistance in Security Functions | The board's chair, with the ISSM | Pending |
| 8. AI/ML Governance Posture Report | The AO, as its reader | Pending |

**Circulated To:** the board, the intelligence mission leads, program legal counsel, the privacy officer, the ML Team, the mission teams, Fleet Operations, and the steering committee.

---

## Periodic Review and Revision

Each section revises on its own trigger:

- **Use case inventory:** each quarter with the discovery sweep, and when a use case's purpose, data, autonomy, or users change
- **AI threat assessment:** each year, and when the SADD records a material change to the AI estate
- **Responsible AI policy:** each year, under the Governance Program Charter's document lifecycle
- **Review board:** when its membership, scope, or decision thresholds change. The prohibited use case list is reviewed each year.
- **Regulatory mapping:** each year, and within a quarter of a new or revised AI directive
- **Supplier tiering:** each year, and when a supplier or the control baseline changes
- **AI assistance:** each year for the decision rule, each quarter for each assistant's accuracy sample, and when an assistant gains a data source, a tool, or a function, or its model version changes
- **Posture report:** exported each quarter
- **Any section:** a product substitution recorded in the Security Implementation Plan, for any product the section names
