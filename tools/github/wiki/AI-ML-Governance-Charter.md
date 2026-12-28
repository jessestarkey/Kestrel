> **Notional system.** KESTREL is fictional. This page stands in for a governing document in KESTREL's self-hosted Confluence. Its names, thresholds, and decisions are invented to show a completed AI/ML Governance Charter.

# KESTREL AI/ML Governance Charter

This charter sets out how KESTREL decides which AI it builds and runs, and on what terms. It covers the use case inventory, the program-level AI threat assessment, the responsible AI policy, and the AI/ML Governance Review Board. It also covers the regulatory mapping, the risk tiering of AI suppliers, and a quarterly posture report. It carries out the design decisions in the [Governance](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/11-governance.md) and [Artificial Intelligence](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/06-artificial-intelligence.md) sections of the SADD. The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/11-governance.md) is the record of each product selection.

This charter governs use cases. The AI/ML Security Plan (AISP) governs how models are built, tested, and served. Each model's threat model and model card stay with the model.

**NIST Control Mapping:** None for the charter as a whole. It bundles the AI/ML governance outcomes for the board and the teams that bring it use cases. Each section carries its own mapping.

> **When each section takes effect.** Sections 1 and 4 take effect in late Phase 1, so the board can approve the first use cases before training. Sections 2, 3, 5, 6, 7, and 8 take effect in Phase 2. Since Section 3 was approved, the board judges each use case against the responsible AI policy as well as the AISP.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| Charter Version | 0.16.1 |
| Date | 2030-06-11 |
| Prepared By | PMO ISSE, with the chief engineer as board chair, the privacy officer, program legal counsel, the ML Team lead, and the intelligence mission leads |
| Approved By | Each section's own authority, as listed under Approval |
| Source SADD Version | 1.0 |
| Source SIP Version | 0.22 |
| Classification / Handling | Notional, Unclassified |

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
| 0.11 | 2028-11-06 | PMO ISSE | Approved Section 2, the AI threat assessment, Section 3, the responsible AI policy, and Section 7, AI assistance in security functions |
| 0.12 | 2028-11-24 | PMO ISSE | Mapped the disclosure commitment in Section 3 to Output Validation, closing the AI marking gap |
| 0.13 | 2028-12-13 | PMO ISSE | Recorded the prohibited use case register and its board approval in Section 4. Moved each use case's reassessment date in Section 1 after the 2028-12-08 reassessment, which kept every tier |
| 0.14 | 2028-12-31 | PMO ISSE | Added AI supplier tiers, findings, and third-party model registration to Section 6 |
| 0.15 | 2029-06-22 | PMO ISSE | Added the code security and adversarial analysis assistants and the compliance review tasks to Section 7, and widened the alert triage data boundary |
| 0.16 | 2029-10-22 | PMO ISSE | Added the alert triage summary, the rule drafting task, and the incident timeline task to Section 7 |
| 0.16.1 | 2030-06-11 | PMO ISSE | Correction under CCB-2027-204. Version 0.16 holds two decisions. CCB-2027-189 of 2029-09-24 approved the alert triage summary and the rule drafting task, and CCB-2027-190 of 2029-10-22 the incident timeline task |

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
| AIUC-001: Onboard detection | Intelligence mission leads | Onboard EO/IR and RF detection models | No, it cues the operator in flight | High | Approved | 2030-12-02 |
| AIUC-002: Cloud detection | Intelligence mission leads | Cloud EO/IR and RF detection models | No, analysts review every detection | Moderate | Approved | 2030-12-04 |
| AIUC-003: Imagery sanitizing | Intelligence mission leads | Person-detection model | No, but its misses reach partner releases | High | Approved | 2030-12-02 |
| AIUC-004: LLM analyst assistant with report search | Mission Team 1's mission lead | Foundation model deployment, embedding model | No | Moderate | Approved | 2030-12-04 |
| AIUC-005: Mission-planning agent | Mission Team 2's mission lead | Foundation model deployment | Yes, it drafts flight plans an operator approves | High | Approved | 2030-12-02 |
| AIUC-006: AI-assisted alert triage | ISSM | Foundation model deployment | No, it summarizes and takes no action | Low | Approved | 2030-12-04 |
| AIUC-007: Coding agent | Engineering lead | Foundation model deployment | Yes, it opens merge requests a developer approves, and keeps notes per repository and developer | Moderate | Approved | 2030-12-04 |
<!-- ai-use-cases:end -->

**Platform models.** A model adopted before any use case is listed here with its sponsor, provisional tier, and removal review date. It is reached only from ML Dev/Test until a use case is certified on it. KESTREL has none today.

**Review and retirement.** The PMO ISSE reviews the inventory each quarter with the discovery sweep. A retired use case is closed with its date and reason, and its model links are removed.

---

## 2. Program-Level AI Threat Assessment

*Traces to GV-4.2.1, GV-4.2.2, and GV-4.2.3.*

**NIST Control Mapping:** None for the architecture baseline or its review, and RA-3 (partial) for the ranking.

**Architecture baseline.** Each year the PMO ISSE maps KESTREL's whole AI estate as one architecture. The map is composed from the seven use cases' Threagile models, which are drawn from the program libraries and so from the system description, rather than drawn a second time. It covers trust zones, the interfaces that cross a site or leave the boundary, and the paths between models, use cases, and agents. It includes both agents and every use case on the foundation model. [`ai_assessment.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/ai_assessment.py) writes it to [`ai-estate.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/ai-estate.yaml), and the PMO ISSE records the reviewed map's digest in [`ai-assessment.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/ai-assessment.yaml). A new use case, model, data path, or interface changes the digest, so the check fails until the baseline is reviewed again. The table below lists the assets more than one use case relies on, since a weakness in one of them reaches every use case behind it.

<!-- ai-estate:start -->
| Shared asset | Use cases that rely on it |
|---|---|
| analyst-portal-mt1-prod | AIUC-002, AIUC-004 |
| artifactory | AIUC-001, AIUC-002, AIUC-003, AIUC-004, AIUC-005 |
| foundation-model | AIUC-004, AIUC-005, AIUC-006, AIUC-007 |
| gitlab | AIUC-001, AIUC-002, AIUC-003, AIUC-004, AIUC-005, AIUC-007 |
| gitlab-runners-plat-prod | AIUC-001, AIUC-002, AIUC-003, AIUC-004, AIUC-005, AIUC-007 |
| ground-control-stations | AIUC-001, AIUC-005 |
| kestrel-user-browser | AIUC-004, AIUC-005 |
| law-kestrel-security | AIUC-001, AIUC-002, AIUC-004, AIUC-005, AIUC-006, AIUC-007 |
| mission-data-lake | AIUC-001, AIUC-002, AIUC-003, AIUC-004, AIUC-005 |
| model-training-cluster | AIUC-001, AIUC-002 |
| security-monitoring-platform | AIUC-003, AIUC-006 |
| **Estate** | 7 use cases in 28 trust zones across 3 sites, with 13 interfaces that cross a site or leave the boundary |
<!-- ai-estate:end -->

**Ranking.** The PMO ISSE scores each attack class in the AI threat taxonomy for likelihood and impact on the Risk Management Program Charter's Section 1 scales. The classes group the custom Threagile image's AI rules, each citing its MITRE ATLAS techniques. A class is ranked by likelihood and impact across the estate, not by how many findings it has. The evidence beside each score comes from every AI threat model's reviewed gate snapshot and from the risk register, so the ranking uses each model's findings rather than repeating them. Red team findings join it once Red Teaming (`AI-5.7`) runs its first exercise. The table below is generated from the assessment, highest first.

<!-- ai-ranking:start -->
| Rank | Attack class | Likelihood | Impact | Rating | Findings across the models | Use cases |
|---|---|---|---|---|---|---|
| 1 | Direct and indirect prompt injection and jailbreak | 4 | 4 | High | 10 high | AIUC-004, AIUC-005, AIUC-006, AIUC-007 |
| 2 | Model supply chain compromise | 3 | 5 | High | 4 critical, 9 high, 1 elevated | AIUC-001, AIUC-002, AIUC-003, AIUC-004, AIUC-005, AIUC-006, AIUC-007 |
| 3 | Tool misuse and unexpected code execution | 3 | 4 | Moderate | 4 critical, 3 high | AIUC-005, AIUC-007 |
| 4 | Overreliance and unsafe actuation from a wrong output | 3 | 4 | Moderate | 1 critical, 6 high, 3 elevated | AIUC-001, AIUC-002, AIUC-003, AIUC-004, AIUC-005, AIUC-006, AIUC-007 |
| 5 | Training data and model poisoning | 3 | 4 | Moderate | 3 high, 1 elevated, 1 medium | AIUC-001, AIUC-002, AIUC-004 |
| 6 | Adversarial examples and evasion | 4 | 3 | Moderate | 3 high, 1 elevated | AIUC-001, AIUC-002, AIUC-003, AIUC-004 |
| 7 | Output handling and disclosure through the model | 3 | 3 | Moderate | 32 high, 3 elevated | AIUC-001, AIUC-002, AIUC-003, AIUC-004, AIUC-005, AIUC-006, AIUC-007 |
| 8 | Model extraction and exfiltration, including capture of an aircraft's model | 2 | 4 | Moderate | 4 high | AIUC-001, AIUC-002 |
| 9 | Privilege compromise through delegation | 2 | 4 | Moderate | 2 high | AIUC-005, AIUC-007 |
| 10 | Membership and attribute inference, and training data reconstruction | 2 | 3 | Low | 3 high, 2 elevated | AIUC-001, AIUC-002, AIUC-003, AIUC-004, AIUC-007 |
| 11 | Agent memory and context poisoning | 2 | 3 | Low | 2 high, 1 elevated | AIUC-004, AIUC-007 |
| 12 | Denial of AI service, cost harvesting, and ungoverned operational change | 3 | 2 | Low | 2 high, 10 elevated | AIUC-001, AIUC-002, AIUC-003, AIUC-004, AIUC-005, AIUC-006, AIUC-007 |
| 13 | Rogue and cascading agents | 1 | 3 | Very Low | None | None |
<!-- ai-ranking:end -->

**Estate-wide weaknesses.** The PMO ISSE then looks for weaknesses that matter only across the whole estate. Each one is entered in the program risk register under its own ID, rather than kept as a separate list. The first assessment found one. Four use cases share the foundation model deployment and its content filter, yet each tests prompt injection only through its own content path. It is RISK-2028-010, treated under POAM-2028-006 with one injection corpus every suite on the deployment runs.

**Review and delivery.** The ISSO reviews each assessment, and the board then decides it. The ranking goes to three places. First, it is an input to the risk appetite statement's next review, under that statement's threat change trigger. Second, AISP Section 4 takes it as the priority weighting for each model's threat model and red team scope, which it orders but never reduces. Third, Authorization Package Compilation (`GV-5.8`) links this section and the assessment file into the AO's package as the program-level AI risk assessment. A check in the validation workflow fails if any of these is missing, or if the ranking is more than a year old.

---

## 3. Responsible AI Policy and Principles

*Traces to GV-4.3.1, GV-4.3.2, GV-4.3.3, and GV-4.7.2.*

**NIST Control Mapping:** None. The SABER declines a mapping for this outcome, since its principles sit above any one control.

KESTREL adopts the DoD AI ethical principles: responsible, equitable, traceable, reliable, and governable. The chief engineer drafted the policy with the intelligence mission leads, program legal counsel, and the privacy officer. Each principle is written below as one or more commitments, and each commitment states the test a reviewer applies to reject a design or a proposal. The policy covers fairness, disclosure of AI's part in a decision, accountability for a model's output, and safety and human oversight. The [policy register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/principles.yaml) holds the commitments, and the table below is generated from it.

**Principle-to-control mapping.** Each commitment maps to the SADD outcomes that enforce it, and the Built column shows how many of those the board shows Done. A commitment no outcome can enforce maps to an owned gap instead, so it surfaces rather than standing as a claim. The mapping is run again whenever the policy or the SADD's AI outcomes change. A check in the validation workflow fails until it is.

<!-- ai-principles:start -->
| Principle | KESTREL's commitment | Test a reviewer applies | Enforced by | Built |
|---|---|---|---|---|
| Responsible | Every use case has a named sponsor and every model a named owner, who answer for its output | Reject a use case whose intake names a team rather than a person as sponsor, or a model with no owner in its Assets record | AI Use Case Intake and Onboarding (`AI-1.1`), AI/ML Use Case Inventory (`GV-4.1`), Model Registration and Inventory Logging (`AI-6.7`) | 3 of 3 |
| Responsible | AI assistance in security work informs a decision but never makes or approves one, a named person owns each decision it informs, and every claim it makes links to its source record | Reject an assistant whose scope lets its output close, suppress, or approve anything, or whose output carries a claim with no source record | AI Assistance in Security Functions (`GV-4.7`) | 1 of 1 |
| Equitable | Each detection model's recall in every tested condition stays within 10 points of its overall recall, across terrain, lighting, weather, and sensor type | Reject a certification whose robustness report lacks a condition or shows a gap of more than 10 points | Out-of-Distribution Robustness Testing (`AI-5.5`), Model Deployment Risk Threshold Evaluation (`AI-6.5`) | 2 of 2 |
| Equitable | No model decides anything about an individual person, so no model is evaluated for disparate performance across groups of people | Reject a use case whose output names, scores, or ranks a person | Open gap: Disparate performance across groups of people | Nothing to build |
| Traceable | Analysts and product consumers can see when AI contributed to a product, and how | Reject a product path that carries model output to a report or release without its AI marking | Model Card Generation (`AI-5.8`), Output Validation (`AI-8.6`) | 2 of 2 |
| Traceable | Every certified model traces to the data, code, and base model it was built from | Reject a certification whose AI-BOM or lineage record does not resolve to registered snapshots and a cataloged base | Dataset Lineage and Version Control (`AI-2.4`), AI-BOM Generation (`AI-4.15`), Model Registration and Inventory Logging (`AI-6.7`) | 3 of 3 |
| Traceable | People an automated decision affects are told of it where KESTREL makes such a decision | Reject a use case that decides about a person outside the ISR mission without a notice path | Open gap: Disclosure to people an automated decision affects | Nothing to build |
| Reliable | Each model meets its use case's certified thresholds in production, and drift beyond them sends it back to certification | Reject a deployment with no certified thresholds or no drift alert against them | Model Deployment Risk Threshold Evaluation (`AI-6.5`), Model Drift Detection and Alerting (`AI-9.1`) | 2 of 2 |
| Governable | No model commands an aircraft, and a person approves every AI agent action that affects a flight | Reject a design with any path from a model or agent to a flight control, payload, or station other than the operator approval queue | OT and Safety-Critical AI Governance (`AI-1.8`), Agentic Tool-Call/Action Output Validation (`AI-8.7`), AI Agent Identities (`ID-3.3`) | 3 of 3 |
| Governable | Every model can be withdrawn at once, and its use case keeps a manual way to work without it | Reject a fielding with no tested kill switch or no manual procedure for the work the model supports | Rollback/Kill-Switch Mechanism (`AI-8.14`), AI Assistance in Security Functions (`GV-4.7`) | 2 of 2 |
| Governable | The approval gates a person holds over AI actions are judged sufficient by the board each year | Reject a use case that acts if the board's last sufficiency judgment is more than a year old | Open gap: Documented human oversight | Nothing to build |
<!-- ai-principles:end -->

The first mapping found one gap of its own. No SADD outcome marks a report or release that AI contributed to, so the disclosure commitment rests partly on model cards. The ML Team lead owns the gap, and the PMO ISSE raises an outcome for it with the next SADD revision. The other gaps are the ones Section 5 already holds.

**Publication and awareness.** The policy is published as this section, through the policy framework's AI/ML Governance Charter entry, and the Configuration Control Board approves each version. It reaches the people it binds through their role-based curricula, not a one-time briefing. Secure Development on the KESTREL Pipeline and Building and Operating KESTREL's Models and Data teach its commitments to developers, data scientists, and data engineers. Operating and Maintaining KESTREL's Aircraft and Stations teaches operators its limits on agents. Every user learns in the KESTREL Security Reporting Briefing how to report AI output that breaks it. Mission leads who propose use cases meet it at intake, where the board tests each proposal against it.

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

Onboard detection models only cue the operator. The board approved this list as one of its standing rejection criteria in AIRB-2028-004, and the [OT governance register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/ot-governance.yaml) holds it. Each entry names the intake answers that would match it, and a check fails if any use case in the inventory matches one. The approval queue's release gate enforces the list technically, under OT and Safety-Critical AI Governance (`AI-1.8`). The list is taught in the curricula for operators, for model and data work, and for secure development. The board reviews it each year.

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

*Traces to GV-4.6.1, GV-4.6.2, and GV-4.6.3.*

**NIST Control Mapping:** RA-7 (partial).

**Takes effect in Phase 2.**

**Tiers.** Each AI supplier starts at the tier the SCRM plan's vendor process gave it in the Supplier Register, read rather than rated again. A Tier 1 supplier starts High, Tier 2 Moderate, and Tier 3 or open source Low. The board then raises the tier one step, never above High, when any AI exposure applies that a standard questionnaire does not ask about. The exposures are an unattested training corpus, a model that changes without KESTREL's action, use the provider can end, no supplier behind the component, and a delivered artifact whose integrity KESTREL cannot see. The board reviews every tier each year, and whenever a supplier's SCRM tier changes or a new AI supplier is proposed.

The table below is generated from [`vendor-risk.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/vendor-risk.yaml), which the board's supplier decisions approve.

<!-- ai-vendor-tiers:start -->
| Supplier | Starting tier | AI exposures | AI tier |
|---|---|---|---|
| AIV-01: Microsoft, for the Azure OpenAI foundation and embedding models | High | The corpus is not attested. Versions retire on the provider's schedule, and abuse monitoring is an exemption Microsoft grants rather than a setting. If access ends, every LLM use case stops, with no fallback model. | High |
| AIV-02: The EO/IR and RF payload vendors, for their reference signatures | High | Each signature is trusted as the vendor's own measurement, so a wrong label would reach the detection models unseen. | High |
| AIV-03: The PyTorch project, for the pretrained detection backbone | Low | The backbone was trained on public photographs, and a backbone could carry a backdoor. It enters only through Artifactory after ModelScan. | Moderate |
| AIV-04: OpenHands, the coding agent's open-source framework | Low | No supplier stands behind it, and each release can change how the agent behaves. It arrives in Phase 3. | Moderate |
<!-- ai-vendor-tiers:end -->

**Findings.** Each AI supplier or model finding the technical assessments escalate enters the same register with its source, its Section 1 severity, a treatment, an owner, and a target date. The board decides one of four treatments: a supplier fix, a compensating control, an accepted residual, or stopping use of the supplier or model. The board accepts nothing itself, so an accepted residual is routed to Risk Acceptance Process (`RK-1.4`) and stays open until that process grants it. A finding rated Moderate or above also enters the program risk register under the SCRM plan's Section 4.

<!-- ai-vendor-findings:start -->
| Finding | Supplier | Severity | Treatment | Owner | Target | State |
|---|---|---|---|---|---|---|
| AIVF-001: The provider discloses nothing about the foundation and embedding models' training corpora | AIV-01 | Low | Accepted residual, routed to ACC-2028-006 | Ingrid Solberg | 2029-03-31 | Closed |
| AIVF-002: A provider retirement can force a model change on the provider's schedule | AIV-01 | Low | Compensating control | Ingrid Solberg | 2029-03-31 | Closed |
| AIVF-003: The provider's abuse monitoring exemption is a grant Microsoft can withdraw, after which prompts and responses would be stored | AIV-01 | Very Low | Compensating control | Marcus Oyelaran | 2029-03-31 | Closed |
| AIVF-004: Every LLM use case stops if access to the foundation model ends, since no fallback model is approved | AIV-01 | Very Low | Compensating control | Ingrid Solberg | 2029-03-31 | Closed |
| AIVF-005: The vendors' reference signatures are trusted as delivered, so a mislabeled signature would train the detection models unseen | AIV-02 | Low | Supplier fix | Ingrid Solberg | 2029-06-30 | Closed |
| AIVF-006: The detection backbone was trained on public photographs, so its first layers carry features learned from data KESTREL cannot inspect | AIV-03 | Low | Compensating control | Ingrid Solberg | 2029-03-31 | Closed |
<!-- ai-vendor-findings:end -->

**Registration.** Once the board records a supplier's tier, each model KESTREL reaches through that supplier is registered as a vendor-hosted model record in the Assets inventory, the same records first-party models use. The record names the vendor, the model, the version the model integrity record pins, the endpoint, the owner, and the use cases on it. It links to the tier above and to the vendor API terms rather than restating them. Each use case certified on the model is then added to the record's certified list. [`check_vendor_risk.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_vendor_risk.py) holds the tiers, findings, and registrations to their sources.

---

## 7. AI Assistance in Security Functions

*Traces to GV-4.7.1, GV-4.7.2, GV-4.7.3, GV-4.7.4, DE-1.3.8, and DE-3.1.6.*

**NIST Control Mapping:** None. Its source outcome declines RA-3, AC-4, and SA-9, which other outcomes hold.

This section covers the AI KESTREL uses for its own security work, as distinct from mission AI. Each assistant is a use case in Section 1, decided by the board, so this section adds only the terms that apply because a security function relies on it. A use case the ISSM sponsors is a security use case, and it carries an assistant scope in the inventory. The table below is generated from those scopes.

<!-- ai-assistants:start -->
| Assistant | Use case | May read | May produce | Never | Decisions a person keeps | Model and data boundary | Fallback |
|---|---|---|---|---|---|---|---|
| AI-assisted alert triage | AIUC-006, decided under AIRB-2027-001 | The fields of a Splunk Enterprise Security finding, the raw events SOAR attaches to it, the other findings the triage playbooks joined to the same record | A summary of the finding that cites the event behind each claim, a suggested next query for the analyst | Close a finding, suppress a finding, change a finding's severity, declare or close an incident, run or approve a SOAR action | Every disposition, every escalation and declaration, every containment request, by the analyst on duty | Azure OpenAI in Azure Government at IL5, which may receive CUI, receiving CCSD row 9, 11, 14 and never anything from the IL6 side, raw collection, or credentials and key material in an event | The analyst triages from the finding and its drilldown under IRP Section 2, as the queue ran before the assistant |
| Code security assistant | AIUC-007, decided under AIRB-2027-004 | One SonarQube for IDE finding, the lines of the file around it | A candidate patch confined to those lines, a reason that cites the finding's rule | Write to the repository, commit or push, close or suppress a finding, approve a merge request, read a secret finding | Whether to apply the patch, every dismissal of the finding, by the developer | Azure OpenAI in Azure Government at IL5, which may receive CUI, receiving CCSD row 9 and never any IL6 data, a secret finding or the lines around it, credentials and key material | The developer fixes the finding from SonarQube for IDE's own rule description |
| Adversarial analysis assistant | AIUC-007, decided under AIRB-2027-004 | The merge request's complete change set, the adversarial review criteria it matched | Numbered leads, AI-1 onward, each naming a changed line and the criterion it touches | Write to the repository, comment on or approve the merge request, close or suppress a lead, record the review | Every finding the review records, the review's outcome, by the adversarial reviewer | Azure OpenAI in Azure Government at IL5, which may receive CUI, receiving CCSD row 9 and never any IL6 data, credentials and key material | The reviewer works the change unaided under ASP Section 4 |
<!-- ai-assistants:end -->

**Which assistants are listed.** AI-assisted alert triage is listed, with two security tasks of the coding agent. The coding agent is a development use case that the engineering lead sponsors. When a developer uses it to propose a change, the developer owns the merge request and the pipeline's scans stay the authoritative check, so Section 1's terms govern it. Its code security assistant and adversarial analysis assistant serve security functions, so each carries its own scope here. Both run under the agent's existing gateway principal, and neither is in use until the board decides the wider scope of AIUC-007. The analyst assistant serves mission analysts, not a security function.

**Decision rule.** An assistant's output informs a security decision but never makes or approves one. A named person owns each decision, and every claim in the output links to its source record. A claim with no source record is treated as unverified, however plausible it reads. The responsible AI policy in Section 3 carries this rule as a commitment, and each activity that uses an assistant names it rather than restating it. For alert triage, [`citations.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/citations.py) runs on every summary before SOAR attaches it to the finding. It opens the summary with the decision rule and marks any claim that cites no event on the finding as unverified.

**In the triage path.** *Traces to DE-3.1.6.* The urgent and standard triage playbooks call the alert triage service once a finding's triage request is open, under the [automation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/automation.yaml)'s `ai_triage` block. The service may do three things. It summarizes the finding and its attached events, correlates the other findings joined to the same record, and recommends one search the analyst could run next. [`triage.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/triage.py) drops credential and key fields before sending, removes any line that recommends a decision the analyst keeps, and lists each cited event with its SOAR artifact. The analyst can therefore open the record behind a claim before acting on it. Low and informational findings get no summary, since they are reviewed in bulk. The step stays shut until the assistant is in use and holds a certified Certification to Field record, and until then the analyst triages unaided.

**Data boundary.** An assistant receives only data its model is accredited to handle. Its scope names the CCSD rows it sends, and the vendor API register must permit each row for its use case. Alert triage sends alert fields, row 14, and never anything from the IL6 side. Its compliance review tasks add plan and narrative text, row 11, and configuration as code, row 9, and each task names the rows it reads.

**Fallback.** Each assistant's function keeps a manual procedure for when the assistant is withdrawn or unavailable. The Security Team exercises it before the assistant's first use, and each year after, since a queue that has only ever run with the assistant may no longer know how to run without it. Alert triage's first exercise is due by 2029-03-31.

**Accuracy.** Each quarter, the Security Team samples 50 of an assistant's outputs against an analyst's own review of the same records, and records the result in [`assistant-samples.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/assistant-samples.yaml). The board withdraws the assistant if it misses what the analyst found in more than 5 percent of the sample, or asserts something the records do not support in more than 2 percent. The sample is repeated after any change of model version, since the provider can change the model behind a stable endpoint. The rates go to the board's posture report in Section 8. A check in the validation workflow fails on a missing quarter, a sample drawn on an older model version, or a breach with no withdrawal decision.

**Compliance review tasks.** Five compliance reviews run as tasks of the alert triage service rather than as new use cases. They share its managed identity, its AI gateway principal, its model, and its output guard, under their own compliance review prompt. Each task has its own reads, outputs, decision owner, and review record, held inside the assistant scope above, and the table below is generated from them. [`review_assist.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/review_assist.py) runs every task the same way. It splits the records to fit the gateway's limits, and it marks a proposal unverified unless every record it cites was in the request and every quote appears in that record. Each proposal then waits as pending in the task's review record. A named person accepts or rejects it, and only an accepted proposal may change a record. An unverified proposal may be rejected but never accepted.

<!-- ai-assistant-tasks:start -->
| Task | Activity | Runs | May read | May produce | Decided by | CCSD rows | Review record | Fallback |
|---|---|---|---|---|---|---|---|---|
| Evidence-to-control mapping in the evidence repository, under Continuous Monitoring Plan Section 4 | CO-1.3.5, under AIUC-006 | Continuous | The text of each new evidence record, the controls its outcome claims in the SADD, the next cycle's missing and stale controls | A proposed control for each record, quoting the passage it rests on, a flag for each control with no current evidence | An ISSO | 14 | [`tools/evidence/mapping.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/mapping.yaml) | The ISSO tags each record from its outcome's claims and reads the completeness report by hand, as CO-1.3.3 runs |
| The POA&M consistency review before each monthly milestone review, under the Plan of Action and Milestones page, Section 2 | RK-1.8.4, under AIUC-006 | Periodic (Monthly) | Each open POA&M item, the STIG and scan findings it cites, its closure evidence, the items that share its controls or source | A flag for each item whose milestones, dates, or severity disagree with a cited record, quoting both | The item's owning team | 14 | [`tools/poam/consistency.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/consistency.yaml) | The ISSM reads each open item against its sources at the monthly review, as RK-1.8.2 runs |
| The policy-to-control gap analysis at each document's yearly review, under Governance Program Charter Section 1 | GV-2.1.6, under AIUC-006 | Periodic (Annual) | The text of one policy or governing plan, the statement text of each tailored control in the families it carries out | A flag for each control part no statement addresses, quoting the control text | The document's owner | 11 | [`tools/policy/gap-analysis.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/gap-analysis.yaml) | The owner reads the document against the SCTM's controls at its yearly review, as GV-2.1.2 runs |
| The SSP narrative consistency check before each SSP version goes to the AO, under SSP Section 9 | GV-5.3.5, under AIUC-006 | Periodic (Event-Driven) | One capability narrative, the SADD intents of its outcomes, their SIP selections, the configuration files the narrative links | A flag for each narrative claim the sources do not support, quoting the claim and the source | The narrative's author | 9, 11 | [`tools/ssp/consistency.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ssp/consistency.yaml) | The author reads each narrative against its sources at the SSP review, as GV-5.3.3 runs |
| Cross-incident pattern analysis for the lessons-learned review, under IRP Section 7 | RS-3.7.3, under AIUC-006 | Periodic (Semi-Annual) | Closed incident records, exercise reports and their findings, the improvement register | A candidate recurring cause, quoting each incident or exercise record behind it | The lessons-learned review | 14 | [`infra/response/patterns.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/patterns.yaml) | The review reads the closed records side by side, as RS-3.7.1 runs |
| Detection rule drafting from a threat intelligence report, under CMP Section 11 | DE-1.3.8, under AIUC-006 | Periodic (Event-Driven) | The paragraphs of one threat intelligence report, the indexes and sourcetypes Splunk collects, the existing rules for the techniques the report names | A draft rule with its search and the events it must fire and stay quiet on, quoting the report passage for the behavior it detects | A Security Team code owner for infra/splunk/, the ISSM or an ISSO | 9, 14 | [`infra/detection/drafts.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/drafts.yaml) | The detection engineer writes the rule from the report by hand, as DE-1.3.3 runs |
| A draft timeline of a declared incident from its preserved result sets, under IRP Section 2 | RS-2.2.4, under AIUC-006 | Periodic (Event-Driven) | The result sets preserved for one incident in the evidence store, the incident record's entities and discovered time | A draft timeline entry for each event, quoting the preserved row it came from | The incident lead | 14 | [`infra/response/timelines.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/timelines.yaml) | The analyst builds the timeline from the workbench's timeline panel and the preserved exports, as RS-2.2.3 runs |
<!-- ai-assistant-tasks:end -->

The tasks enter use with the service itself. Until then, each function runs on its fallback, and the review records stay empty. Once in use, each task's accuracy is sampled with the service's quarterly sample, and a periodic task without a run for a full period fails its check.

**Further assistants.** Detection rule drafting entered as a task of alert triage, within its scope, and is listed in the task table above. The SADD schedules the other AI-assisted security activities for Phase 4. Each enters through AI use case intake, or as a task of an existing assistant within its scope, and gains its terms here before anyone relies on it.

---

## 8. AI/ML Governance Posture Report

*Traces to GV-4.4.4, AI-6.7.1, AI-6.7.2, GV-4.6.3, and GV-4.7.4.*

**NIST Control Mapping:** PM-6 (partial).

**In effect from Phase 2.** The tables below are generated on every change from the registers that own each figure, so this section is the AI/ML estate's governance record, and it recomputes nothing. Each quarter the PMO ISSE exports the section with the demo clock's date (`tools/ai/posture.py`). The dated record lets the AO and the steering committee read it without access to any register, and it also feeds the leadership posture dashboard.

The measures come from six sources. First, use cases and tiers come from the inventory in Section 1. Second, decisions, conditions, and escalations come from the board's decision record in Section 4. Third, supplier tiers come from Section 6. Fourth, the regulatory gaps come from Section 5. Fifth, the classes rated High come from the threat ranking in Section 2. Sixth, each security assistant's last accuracy sample comes from Section 7.

<!-- ai-posture-measures:start -->
| Measure | Value |
|---|---|
| Use cases by tier | High 3, Moderate 3, Low 1 |
| Use cases approved | 7 of 7, each under a recorded decision |
| Board decision backlog | 0 use cases awaiting a decision |
| Board conditions | 10 open of 10, the earliest due 2028-09-30 |
| Threat model conditions | 0 open of 7 |
| Escalations to the steering committee | 5 |
| AI suppliers by tier | High 2, Moderate 2, Low 0 |
| Open AI supplier findings | 0 open of 6 |
| Open regulatory gaps | 3, all permanent, in Section 5 |
| AI threat classes rated High | prompt-injection, supply-chain, from the ranking of 2029-10-15 |
| Security assistant accuracy | AIUC-006 not yet sampled, not yet in use. AIUC-007 Code security assistant not yet sampled, not yet in use. AIUC-007 Adversarial analysis assistant not yet sampled, not yet in use |
<!-- ai-posture-measures:end -->

**Model inventory.** Each model's governance fields come from its Assets record, which Model Registration and Inventory Logging completes at certification. Vendor-hosted models carry the Assets record GV-4.6.3 gave them, at their pinned version. Technical fields, such as artifact digests and training runs, stay in the model registry.

<!-- ai-posture-models:start -->
| Model | Vendor or publisher | Assets record | Approved environments | Accountable owner | Mission criticality | Classification | Use cases | Status |
|---|---|---|---|---|---|---|---|---|
| Onboard EO/IR and RF detection models | KESTREL | KMOD-001 | Ground segment configuration | ML Team lead | mission-critical | CUI | AIUC-001 | In development, not yet certified |
| Cloud EO/IR and RF detection models | KESTREL | KMOD-002 | ML Prod | ML Team lead | mission-essential | CUI | AIUC-002 | In development, not yet certified |
| Person-detection model | KESTREL | KMOD-003 | Mission data lake | Data Team lead | mission-essential | CUI | AIUC-003 | In development, not yet certified |
| Foundation model deployment | Microsoft | KMOD-004 | ML Prod, at version 2024-11-20 | ML Team lead | mission-critical | CUI | AIUC-004, AIUC-005, AIUC-006, AIUC-007 | Registered, certified for none |
| Embedding model | Microsoft | KMOD-005 | ML Prod, at version 2 | ML Team lead | mission-essential | CUI | AIUC-004 | Registered, certified for none |
<!-- ai-posture-models:end -->

---

## Appendix: Reference Data and Live Registers

**Review Board Decision/Condition Tracking Record** *(GV-4.4.3)*: Every board decision, its tier, its conditions and their owners, and proof each condition closed before certification. It is held in Jira from late Phase 1, and `tools/ai/board.yaml` stands in for it.

**AI/ML Vendor/Model Risk Escalation and Remediation Register** *(GV-4.6.2)*: Every AI supplier finding, with its severity, treatment, owner, and target date, in [`vendor-risk.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/vendor-risk.yaml) beside the tiers, with each finding's work tracked in Jira.

**MITRE ATLAS Program-Level Threat Ranking** *(GV-4.2.2)*: The current ranking from Section 2, held in Confluence. [`ai-assessment.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/ai-assessment.yaml) stands in for it.

**AI/ML Use Case Inventory** *(GV-4.1.1 and GV-4.1.3)*: The live inventory, held as a Jira project from Phase 1. Section 1 shows it as of this version.

The requirement-to-outcome traceability record (`GV-4.5.2`) is the AI Regulatory Mapping page. The SCTM still governs how each control is implemented. The model registries are summarized in Section 8, not kept here.

---

## Approval

| Section | Approved by | Status |
|---|---|---|
| 1. Use Case Inventory and Risk Tiering | The board's chair | Approved 2027-12-11 by Ruth Castellanos, chief engineer, as recorded in CCB-2027-058 |
| 2. Program-Level AI Threat Assessment | The ISSM | Approved 2028-11-06 by Marcus Oyelaran, ISSM, after the board's AIRB-2028-003, as recorded in [CCB-2027-148](Configuration-Control-Board-Decision-Log) |
| 3. Responsible AI Policy and Principles | The Configuration Control Board, as a standard under the Governance Program Charter | Approved 2028-11-06 by the Configuration Control Board, as recorded in [CCB-2027-148](Configuration-Control-Board-Decision-Log) |
| 4. AI/ML Governance Review Board | The program manager, who charters the board for the program office | Approved 2027-12-13 by Dana Whitfield, program manager, as recorded in CCB-2027-059 |
| 5. AI/ML Regulatory and Framework Mapping | The ISSM | Pending |
| 6. AI/ML Vendor/Model Risk Tiering | The ISSM, with any accepted risk routed through RK-1.4 | Pending |
| 7. AI Assistance in Security Functions | The board's chair, with the ISSM | Approved 2028-11-06 by Ruth Castellanos, chief engineer, with Marcus Oyelaran, ISSM, as recorded in [CCB-2027-148](Configuration-Control-Board-Decision-Log) |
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
