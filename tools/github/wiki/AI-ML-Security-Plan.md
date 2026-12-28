> **Notional system.** KESTREL is fictional. This page stands in for a governing plan in KESTREL's self-hosted Confluence. Its names, thresholds, and decisions are invented to show a completed AI/ML Security Plan.

# KESTREL AI/ML Security Plan (AISP)

This plan sets how KESTREL's models and AI use cases are taken in, chosen, tested, certified, run, and retired. It is the engineering standard under the [AI/ML Governance Charter](AI-ML-Governance-Charter), which decides whether a use case may proceed at all. It carries out the design decisions in the [Artificial Intelligence](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/06-artificial-intelligence.md) section of the SADD, following the DoD AI Cybersecurity Risk Management Tailoring Guide the CCSD applies. The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/06-artificial-intelligence.md) is the record of each product selection, and a substitution there revises this plan.

**NIST Control Mapping:** SA-15 (partial), held through AI-10.1, for the review of the whole AI development process as one package. Each outcome this plan draws from holds its own slice of SA-15.

> **Phasing.** This plan is approved in late Phase 1, so the first use cases are judged against it before training starts. Most of its rules govern work in Phase 2, when the models are built. Certification starts in Phase 3, when the agents and the fleet arrive. A rule marked "from Phase 3" takes effect then.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| AISP Version | 1.14 |
| Date | 2030-08-27 |
| Prepared By | ML Team lead, with the mission teams for their use cases and the PMO ISSE for Section 3 |
| Reviewed By | Marcus Oyelaran, ISSM, and the AI/ML Governance Review Board |
| Approved By | Configuration Control Board, chaired by the chief engineer |
| Source SADD Version | 1.0 |
| Source SIP Version | 0.18 |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-25 | ML Team lead | Initial draft for review board and Configuration Control Board review |
| 0.2 | 2026-11-25 | ML Team lead | Recorded the coding agent's persistent memory, and added memory poisoning to testing, threat modeling, and disposal |
| 0.3 | 2027-12-16 | ML Team lead | Matched Section 1 to the intake request type, added the consequence question, and set the review hold and the handoff, with a draft threat model for every use case at intake |
| 1.0 | 2027-12-17 | ML Team lead | Approved by the Configuration Control Board after ISSM and review board review. Named the government AI test lead, and set distribution and modification rights |
| 1.1 | 2028-01-10 | ML Team lead | Stated that the use case ratings are the tagging framework's mission criticality ratings, carried on each inventory record |
| 1.2 | 2028-01-15 | ML Team lead | Published the approved AI component catalog and linked it from Section 2, after the review board approved its first entries |
| 1.3 | 2028-08-05 | ML Team lead, with the PMO ISSE | Added the training pipeline rules and their deviations to Section 6 |
| 1.4 | 2028-08-24 | ML Team lead, with the PMO ISSE | Added rule TR-10 and the training environment, access, network, and model artifact controls to Section 6 |
| 1.5 | 2028-09-11 | ML Team lead, with the PMO ISSE | Recorded the first annual review. Added platform model expiry to Section 1, selection evidence and the catalog lifecycle to Section 2, the AI threat taxonomy and design gate to Section 4, and experiment tracking to Section 6 |
| 1.6 | 2028-09-29 | ML Team lead, with the PMO ISSE | Added the privacy requirements baseline to Section 1, outside model APIs to Section 2, the robustness register to Section 3, and model provenance, reference models, annotations, snapshots, and offline packages to Section 6 |
| 1.7 | 2028-10-18 | ML Team lead, with the PMO ISSE | Added three insider abuse cases to Section 4, and training data trust, the poisoning screen, quarantine and retraining, training data privacy, platform interface tests, training audit, privileged change alerting, and hyperparameter changes to Section 6 |
| 1.8 | 2028-11-06 | ML Team lead, with the PMO ISSE | Added system prompts to Section 2, priority weighting from the AI threat assessment to Section 4, and ML source protection to Section 6 |
| 1.9 | 2028-12-13 | ML Team lead, with the PMO ISSE | Added OT-adjacent AI assessments, the plan release gate, and onboard extraction resistance and testing to Section 5 |
| 1.10 | 2029-02-17 | ML Team lead, with the PMO ISSE | Added the AI gateway and prompt review to Section 2, the test suites, gate, and model cards to Section 3, and retraining and model source controls to Sections 6 and 7 |
| 1.11 | 2029-04-05 | ML Team lead, with the PMO ISSE | Added input validation, extraction, retrieval, and agent tool controls to Section 2, red teaming and jailbreak testing to Section 3, feedback to Section 6, and kill switches, canaries, and artifact encryption to Section 7 |
| 1.12 | 2029-05-22 | ML Team lead, with the PMO ISSE | Added inference privacy to Section 1, injection testing to Section 3, and retraining integrity to Section 6. Added certification, output checks, marking, drift, and abuse monitoring to Section 7, and rewrote disposal in Section 8 |
| 1.13 | 2029-06-22 | ML Team lead, with the PMO ISSE | Added the release risk score, the referral limit, and retest triggers to Section 3, and data poisoning sweeps and training reproduction to Section 6. Added model optimization review, watermarking, and embedding inversion testing to Section 7, agent memory scopes to Section 9, and corrected the pruning toolkit in the appendix |
| 1.13.1 | 2029-12-11 | ML Team lead, with the PMO ISSE | The annual review AISP-R-2029-2, with no change needed. Row added on 2030-06-11 under CCB-2027-204 |
| 1.14 | 2030-08-27 | ML Team lead, with the ISSM | Moved the red team's scoping and reporting from the PMO ISSE to the ISSM in Section 3, under POAM-2030-026 and CCB-2027-213 |

---

## Purpose and Scope

This AISP covers every model KESTREL trains, hosts, or calls, and every use case built on one. That includes the detection models in the cloud and on the aircraft, the person-detection and embedding models, and the foundation model deployment. It also covers the use cases and agents built on them. The charter's prohibited use cases are not restated here, since the review board enforces them at intake. The Application Security Plan (ASP) governs the code around a model. Remediation deadlines belong to the Vulnerability and Patch Management Plan (VPMP).

Before a model is fielded, Certification to Field checks it against this plan. Validation Report Review (`AI-6.1`), Model Card Review (`AI-6.2`), and the Risk Acceptance and Approval Log (`AI-6.4`) do that checking.

---

## 1. Use Case Intake and Privacy Requirements

*Traces to AI-1.1.1, AI-1.1.2, AI-1.1.3, AI-1.1.4, AI-1.1.5, AI-1.2.1, AI-1.2.2, and AI-1.2.3.*

**One way in.** Every AI use case and new model enters through the ASP's intake request, with its AI section filled in. So does a materially new use of a fielded model. The AI section names:

- The decision or action the model supports
- The sponsor
- The model owner in the ML Team
- The data the use case needs
- Any action it can take

The request itself gives the expected delivery date, and the answers below propose a risk tier. `infra/jira/intake.yaml` defines the section, and a check fails if it differs from this list.

The charter's Section 1 names the sponsor for each kind of use case. The review board approves the use case before any corpus is assembled.

**The fixed questions.** Every requesting team answers the same questions.

- **Data.** Which sources will it read, and do any hold people, partner data, or payload vendor data?
- **Origin.** Will the model be trained here, fine-tuned, or used as the provider delivers it?
- **Reach.** Who and what can reach its inference interface, and can an agent call it?
- **Effect.** Is its output advisory, or does it take effect without a person approving it first?
- **Consequence.** Can its output affect a flight, an aircraft, or a release to partners?

The answers are self-reported and unverified. Each option maps onto the tier criteria in the AI/ML Governance Charter's Section 1, so the request proposes a tier, which the board adjudicates. The answers also set the use case's assurance level under Section 3.

**Review and handoff.** Intake approval opens the AI review item and the use case's threat model, whatever its tier. The threat model starts as a draft seeded from the intake answers, so the board sees it before deciding. The review item holds the use case until the board's decision is recorded against it, and no data engineering or training starts before then. From Phase 2 the training pipeline refuses a use case without an approval. On approval, the privacy requirements item opens. It and the threat model are assigned to the model owner, carrying the AI section, the answers, and the board's tier.

**Platform models.** *Traces to AI-1.1.5.* A model adopted before any use case, such as a foundation or shared embedding model, enters through the same intake request, which names the model instead of a use case. The board admits it as a platform model by a recorded decision, with three things set. First, its sponsor. Second, a provisional tier at the highest tier its likely uses could reach, which also sets which Section 3 suites characterize it. Third, an experimentation-only condition: it is reached only from ML Dev/Test, with no ML Prod deployment, and is never trained or fine-tuned on mission data.

**The expiry rule.** A platform model's removal review falls no more than 180 days after the board admits it. If no use case is certified on it by then, the board reviews it for removal. The use case inventory's check then fails from the day after the date until the board records a removal or a new date. A model therefore cannot stay in the program without an owner and a use.

**Regimes in scope.** *Traces to AI-1.2.1.* Training and inference data are CUI. Payload vendor data falls under each vendor's data rights terms, so vendor A and B data never share a training set. The Privacy Act applies to any record of a person, though KESTREL's models make no decision about individuals. The privacy officer derives the requirements below from the label set and the PIA. A category is personal whenever one of its CCSD rows carries the General Privacy category or draws on a PIA collection.

**Privacy requirements.** Incidental imagery of people is the main personal information a model reads. The requirements are held in [`requirements.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/requirements.yaml), and the list and table below are [generated](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/plans.py) from it. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/check_requirements.py) fails when a category's personal marking differs from its labels, or when an approved use case reads no category. It also fails when a personal category has neither a technique nor a requirement it is kept under.

<!-- privacy-requirements:start -->
1. No model is trained to identify, track, or re-identify individuals. *(Verified under `AI-5.6`.)*
2. A training set keeps imagery of people only where a detection task needs it. *(Verified under `AI-2.3`.)*
3. The privacy officer approves each new training set's handling, against this baseline's version, before training starts. *(Verified under `AI-2.3`.)*
4. The person-detection model's recall for people in a frame is at least 99%, with a target of 99.5%, since its misses decide what reaches dev/test data and partner releases. *(Verified under `AI-2.3`.)*
5. Removing a person's record later means retraining the model without it, not editing the weights. *(Verified under `AI-9.8`.)*
6. Payload Vendor A and Vendor B data never share a training set, and a training run reaches vendor data only with that vendor's rights. *(Verified under `DA-1.2`.)*
7. Free-text fields are masked with the technique this baseline sets before a training set is snapshotted. *(Verified under `AI-2.3`.)*
8. Data collected for one purpose trains or feeds a model for another only after the privacy officer records the two purposes as compatible. *(Verified under `AI-1.1`.)*
9. AI-assisted triage reads account names only to attribute the events in an alert, and its summary never rates or profiles a person. *(Verified under `AI-8.8`.)*
10. The coding agent recalls a developer's user notes only in that developer's sessions, and deletes them when the account is removed. *(Verified under `AI-8.15`.)*
<!-- privacy-requirements:end -->

**De-identification by data category.** *Traces to AI-1.2.2.* Each category's technique states its parameters and the utility floor the Data Team and the ML Team agreed they can meet. KESTREL uses no differential privacy. Its models do not learn about individuals, and the privacy attacks in Section 3 test that they leak none.

<!-- privacy-techniques:start -->
| Data | CCSD rows | Use cases | Personal | Technique | Parameters | Utility floor |
|---|---|---|---|---|---|---|
| Raw EO/IR and RF collection, and the training sets drawn from it | 1, 7 | AIUC-001, AIUC-002, AIUC-003 | Yes | None, kept under requirement 2 | Not applicable | Not applicable |
| Imagery copied into dev/test data or a partner release | 1, 4, 7 | AIUC-003 | Yes | Blurring or cropping people | Every person the person-detection model finds at a confidence of 0.30 or above is blurred with a kernel no face survives, or cropped out. A Data Team reviewer does this until the model is certified in Phase 3 | Vehicles, equipment, and terrain stay clear, and the cloud detection model's mean average precision on the blurred test set stays within 2 points of the unblurred set |
| Free-text fields in training records, such as analyst corrections and annotations | 3, 7 | AIUC-001, AIUC-002 | Yes | Removal and masking | Presidio replaces PERSON, EMAIL_ADDRESS, PHONE_NUMBER, US_SSN, and the DoD ID number with the entity type, at a score of 0.5 or above | Labels, timestamps, and object classes are kept, and no more than 1 in 100 sampled records loses a label to a false positive |
| Finished mission reports indexed for retrieval | 3 | AIUC-004 | No | None | Not applicable | Not applicable |
| Collection requests and mission plans | 5 | AIUC-005 | No | None | Not applicable | Not applicable |
| Security alerts and the telemetry behind them | 14 | AIUC-006 | Yes | None, kept under requirement 9 | Not applicable | Not applicable |
| Source code, infrastructure code, and pipeline definitions | 9 | AIUC-007 | No | None | Not applicable | Not applicable |
| The coding agent's user notes, from Phase 3 | 15 | AIUC-007 | Yes | None, kept under requirement 10 | Not applicable | Not applicable |
<!-- privacy-techniques:end -->

**The baseline.** *Traces to AI-1.2.3.* The privacy officer, program legal counsel, the ML Team lead, and the ISSM each sign the requirement set, and the Configuration Control Board approves it as a numbered baseline. The file records the baseline's version and a SHA-256 digest of its content, and the check fails when the content no longer matches. A changed requirement therefore needs a new approval before training, serving, or data engineering work is measured against it. Training set approvals, the training data privacy controls, and privacy-attack testing each cite the baseline version they were measured against. A new data source, a new use case, a changed model purpose, or a PIA reassessment opens a revision, which the privacy officer leads.


**Personal information at inference.** *Traces to AI-8.8.1 and AI-8.8.2.* The [inference privacy register](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/inference.yaml) maps each gateway principal's inputs to a baseline category. Text a person types into a prompt, such as an analyst's question or a developer's instruction, takes the training-text technique, since the baseline has no inference category yet. The AI gateway sends those requests through the output guard's redact path as its last inbound step, so Presidio masks them before they reach the model or the provider. A request the guard cannot screen is refused, never sent unscreened. Finished reports, mission plans, alert fields, and code carry no technique, and the triage use case keeps account names under requirement 9.

The serving path keeps no prompt, response, or retrieved passage. The gateway logs no body, the logging library drops prompt and completion fields, and drift summaries are histograms. Each record that names a person carries only what the PIA's telemetry collection lists, and follows the DMP's security event log period of 12 months searchable and 30 months in all. The feedback path reads no logs, so retraining needs no full-fidelity log copy. Misspelled names and personal details inside pasted code are residuals, each sent to the ISSM as a risk acceptance request.

---

## 2. Model Selection, Component Vetting, and Third-Party API Governance

*Traces to AI-1.3.1, AI-1.3.2, AI-1.3.3, AI-1.4.1, AI-1.4.2, AI-1.4.3, AI-1.4.4, AI-8.2.1, AI-8.2.2, AI-8.3.1, AI-8.3.2, AI-8.3.3, AI-8.10.3, and AI-8.10.4.*

**Selection criteria.** A model, publisher, or pretrained checkpoint is shortlisted only when its record answers all of these.

- **Publisher.** Who publishes it, and what is their security practice and vulnerability history?
- **Training data.** What is disclosed about the data it was trained on?
- **Licensing.** Do its terms allow KESTREL's use, including derived models on aircraft?
- **Format.** Is it in a safe format, such as safetensors or ONNX, rather than a pickle?
- **Support.** How long will its publisher support it, and how are versions retired?
- **Evidence.** What will its producer provide, such as a disclosed corpus, a signed artifact, or a support commitment?
- **Fit.** Does it suit the mission task?

The criteria are set before candidates are on the table, since criteria written after prototyping tend to describe the model already chosen. Evidence is a criterion in its own right, because many capable models ship with no disclosed corpus, signature, or support commitment. Foundation models come only from the Azure OpenAI catalog inside the IL5 authorization. Detection and embedding models start from an approved checkpoint or are trained from scratch.

**Selection records.** *Traces to AI-1.3.2 and AI-1.3.3.* Each model has a [selection record](AI-Model-Selection-Records) that names every candidate considered, not only the winner, with its answer to each criterion. Each shortlisted candidate is then assessed for its supply chain exposure, its license terms and what they impose on a derived model, and what its producer attests to about its training corpus. Licensing is a security question here, since a license can restrict what KESTREL may field and to whom. An undisclosed corpus is the normal case, so the record states what the producer attests to and records the rest as accepted risk. The record names the residual risks accepted, each with an owner, and the review board approves it. It is versioned with the model, so a replacement or a license change starts from the reasons the record gave.

**Vetting by component.**

| Component | Vetting criteria |
|---|---|
| Model publisher or checkpoint | Provenance, vulnerability history, ModelScan result, and MITRE ATLAS results from KESTREL's own tests |
| Dataset | Provenance, classification, payload vendor terms, and whether KESTREL trusts its labels |
| Library or framework | Known vulnerabilities, hash verification, and maintenance activity, as the ASP sets for every component |
| Guardrail model or model registry | The model publisher criteria, plus the vendor terms in this section where it is hosted |

**The catalog.** The [approved AI component catalog](AI-Component-Catalog) is a Confluence page, mirrored in Artifactory's model registry. The registry, each AI-BOM, and the intake record all link to it. Artifactory's mirror and registry accept only what it lists. The ML Team lead curates it, and the review board approves each addition. Each entry records its evidence against its category's criteria above and the board decision that approved it. The board approved the first catalog on 2028-01-15, in decision AIRB-2028-001, holding the components the seven use cases already rely on. No guardrail model is approved yet.

**Ownership and review.** *Traces to AI-1.4.2.* The ML Team lead owns the catalog across every category, so no category is kept current only when a team happens to need it. The catalog is reviewed each year, and again within the board's 10 business days of any red team finding, vulnerability disclosure, confirmed supply chain incident, or maintainer abandonment that touches a listed item. Each review is recorded as a board catalog decision, beside the board's other decisions.

**Adding a component.** *Traces to AI-1.4.4.* A team asks through Jira Service Management. The request names the component and its category, its version and source, the use case that needs it, its evidence against the criteria above, and why the use case needs it. The ML Team lead reviews it within 5 business days, and either refers it to the board or returns it for missing evidence. The board decides within its 10 business days. An approved component is added to the catalog, the registry's allow-list, and each dependent AI-BOM entry in one change, and its entry names the request. Requests are kept in the catalog's record, so two refused requests for one component prompt a review of that category's criteria.

**Suspending a component.** *Traces to AI-1.4.3.* A confirmed critical or high vulnerability, maintainer abandonment, or a supply chain compromise suspends a listed item at once. The ML Team lead suspends it, and the ISSO confirms the suspension within 24 hours. Before the removal is final, [`suspend.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/suspend.py) names every affected model, use case, and model version, from the catalog, the use case inventory, and the registry's AI-BOMs. The enforcement point for the item's category is updated within 24 hours of confirmation, so a suspended item cannot be pulled. A deployment not remediated within the VPMP's deadline for the triggering severity goes to Risk Acceptance Process (`RK-1.4`) with a remediation deadline.

**The foundation model API.** KESTREL's only vendor-hosted model is the Azure OpenAI deployment in its own tenant.

| Term | Requirement |
|---|---|
| What may be sent | CUI report excerpts and analyst prompts. Never raw collection, payload vendor raw data, or imagery of people. |
| Residency | United States regions inside the provider's IL5 authorization, as CCSD tailoring action 5 sets |
| Retention | No prompt or response is stored by the provider. Azure Government's abuse monitoring exemption is in place, and the ISSM confirms it each year. |
| Training use | The provider does not train on KESTREL's prompts or responses |
| Keys and access | Customer-managed keys, private endpoint, workload identity only, and key-based access disabled |
| Versions | Each deployment pins its version. A retirement notice triggers Section 3's re-test before the use case moves. |
| Deletion | The provider confirms deletion when a deployment is retired, under Section 8 |

**What leaves the boundary.** *Traces to AI-8.3.1.* The [vendor API register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/vendor-apis.yaml) states the permitted content by CCSD Section 2 row, with the use cases that send each. Report excerpts and retrieved reports (row 3), collection requests (row 5), code excerpts (row 9), and alert fields (row 14) may be sent. Raw collection, flight control data, credentials, key material, and identity records (rows 1, 6, 12, 13, and 15) never may. Retrieved context counts as sent, since it leaves in the same request as the prompt. Each permitted row keeps the retention the DMP's schedule sets for it, and the provider keeps none. Inference-Time PII Handling, Output Validation, and the Data focus area's DLP enforce these limits. A check fails if a use case on the API sends a row the register does not name.

**API credentials.** *Traces to AI-8.3.2.* No API key exists for any model deployment. Key access is disabled on the account, the IL5 initiative's `kestrel-ai-local-auth-disabled` policy denies an account that would accept a key, and the plan rule refuses one before it is applied. Each calling workload authenticates with its own Entra identity, so no key sits in code, an image, or a setting, and none needs rotating. Turning key access on would make the key a vaulted secret under the rotator, at 90 days and at once on suspected exposure, and that change goes to the Configuration Control Board first.

**Supplier security posture.** *Traces to AI-8.3.3.* Each year the ISSM reviews the security posture of every supplier whose model sits behind a vendor API, and records it in the [vendor risk register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/vendor-risk.yaml). The review confirms that each attestation covers the model service itself, not only the provider's wider cloud. It also reads each report's exceptions, the subprocessor list, architecture and retirement notices, and the provider's incident notification commitment. Azure OpenAI is in the Azure Government FedRAMP High and DoD IL5 audit scopes. The SOC 2 report's public pages list no services, so the provider is asked to deliver its in-scope service list. A lapse, such as an attestation that no longer covers the service, is opened as a finding against the supplier. A check fails when a supplier has no current review or its next review falls more than a year out.

**AI gateway.** *Traces to AI-8.2.1 and AI-8.2.2.* Every model endpoint in ML Prod is reached only through the AI gateway, an internal API Management instance. The rule base allows no other path into the models. The [gateway register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ai-gateway.yaml) admits each calling workload by its Entra token and places it in one of four classes: interactive, agent, automation, and inference. Each class sets per-workload limits on calls, concurrent requests, and tokens per minute and per day. Interactive and agent callers also carry per-user limits, keyed on the user their service names. No single caller may take more than a quarter of a model's capacity. A caller refused fifty times in five minutes is blocked for an hour on its own. A longer block is an entry in the register's block list, which a reviewed merge request under the CMP adds or removes. Every call is logged with its caller, owning team, and quota decision. Splunk raises a caller that exhausts its limits for an hour, a caller blocked more than once in a day, and calls that try to evade the limits.

**Input validation.** *Traces to AI-8.5.1 and AI-8.5.2.* Each API in the [gateway register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ai-gateway.yaml) names a closed JSON schema for its requests, and the gateway checks every request against it before any limit is counted. A request with an unknown field, a body over its size limit, a compressed body, or an unexpected content type is refused with no attempt to repair it. The chat API also refuses nesting deeper than twelve levels, prompts over 64,000 characters, and invisible formatting characters that can hide text from a reviewer. The detection model's transformer then checks each image against the [model input contract](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/contracts.yaml): its real format, dimensions, channels, and bit depth, and the tensor it becomes. Any request outside the contract is refused rather than coerced. Splunk raises a caller whose malformed requests run well above its usual rate.

**Extraction abuse.** *Traces to AI-8.1.1 and AI-8.1.2.* The detection model is the one model whose outputs could rebuild it, so the gateway watches its callers for extraction. The transformer marks each response with a coarse cell for its input and whether any score fell near the decision threshold. Over each fifteen-minute window the gateway counts the share of a caller's calls that land on that boundary. A share above 35 percent reduces the caller's responses to labels and coarse scores, above 55 percent throttles it, and above 75 percent suspends it for an hour. Each model version also carries a lifetime call budget for each caller that never renews. Splunk raises input sweeps, near-duplicate perturbations, and boundary probing against each caller's own seven-day baseline, and sends each to the Security Team.


**System prompts.** *Traces to AI-8.10.1 and AI-8.10.2.* Every system prompt in production use is an entry in the [system prompt inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/register.yaml), which extends its use case's record in the use case inventory. Each entry names its use case, model, sending service, owner, author, purpose, and a four-hour rollback time. The text sits under `prompts/` in the use case's repository and is versioned with the release. CODEOWNERS holds that folder, so a change needs the Platform Team's and the Security Team's approval, and the SIA intake classifies it as a change to the controls. Each version records who asked for it, why, the ISSO who signed it off, and the Configuration Control Board decision, since the CMP sends a change to a prompt's roles or limits to the board. The ISSO never approves a version they requested. An emergency version follows the CMP's emergency path, with its justification at the change and the ISSO's retrospective review within two business days. A rollback restores the previous version from the repository's history and is recorded as a new version. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/check.py) fails when a prompt differs from its last approved version, or when a use case on the foundation model has no prompt. It also fails when a file that looks like a prompt sits outside the inventory. The ISSO repeats discovery with every team owning a use case on the foundation model whenever the board approves a new one. The coding agent's framework carries its own system prompt, pinned with the framework's release in the component catalog, so the inventory holds only KESTREL's instructions ahead of it.

**Prompt security review and hardening.** *Traces to AI-8.10.3.* Before a version is approved, an ISSO who neither wrote nor requested it reviews it against the inventory's hardening elements for its use case's tier. Every prompt anchors its role, marks untrusted input as data, refuses instructions inside that input, and withholds its own text. A Moderate or High use case's prompt also states the limits of what the agent may do. The review also rejects embedded secrets, raw input slots, override paths, and grants of capability, and every finding must be resolved before approval. The first versions predate this review, so each carries a backfilled review.

**Prompt testing and audit.** *Traces to AI-8.10.4.* Before deployment, each version is tested for its function and its output policy. A first version, or a change that alters roles or limits, is also tested against the jailbreak and injection suites from Section 3, and the first versions carry backfilled tests. Each year, and whenever a model version, the acceptable use policy, or a use case on a foundation model changes, the ISSO audits every prompt in the inventory. The audit checks version control, review status, hardening, test currency, and alignment with the acceptable use policy. The results go to the AI/ML Governance Review Board. The first audit is due by 18 October 2029, a year after the first prompts were approved, and a check fails when an audit is overdue.

**Retrieval corpora.** *Traces to AI-8.4.1, AI-8.4.2, and AI-8.4.3.* The analyst assistant retrieves only from the report index, and the [corpus register](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/corpora.yaml) names every source it may draw from. A source is trusted only when KESTREL's own analysts and curators are its only writers, so IL6 releases are untrusted. Every other source is held out with a reason, and a new source value fails the check until it is decided. One ingest identity writes the index and one retrieval identity reads it, with local keys disabled. Each chunk copies its report's labels and is screened before indexing for embedded instructions, invisible or encoded content, authority claims, term stuffing, and near duplicates across reports. A flagged report waits in quarantine for the Data Team. Retrieval filters by the analyst's entitlements before the query runs, and the decision service still checks each result. Every passage enters the prompt between untrusted text markers, with its citation and marking.

**Embedding inversion.** *Traces to AI-8.4.4.* Each year, and on any change to an index's embedding model, the ML Team and Mission Team 1 try to rebuild text from its vectors. They also try to tell which reports the index holds. The attempts run on a twin of the index in Mission Team 1 Dev/Test, built from 500 sampled chunks, so no vector leaves the team. Vec2Text's pretrained corrector attacks the current embedding model, and an inverter trained on the sample covers any model without one, while a nearest-neighbor membership attack runs every time. A chunk counts as exposed when its rebuilt text shares half its tokens with the source or gives back a marking or identifier. If 5% of chunks are exposed, or the membership attack reaches an AUC of 0.6, the index is handled at its sources' classification. Only the PMO ISSE with the ISSM may lower it, and only on a result below both limits. A recovered marking is a disclosure event under IRP Section 3, and the results are read with the privacy attacks in Section 3. The register is `infra/retrieval/inversion.yaml`.

**Agent tool calls.** *Traces to AI-8.7.1, AI-8.7.2, AI-8.7.3, and AI-8.7.4.* The planning agent reaches its tools only through the planning tool gateway, under the [action contracts](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/contracts.yaml). Each operator task authorizes a fixed set of actions, and each action has closed, typed parameters and a closed response schema. OPA refuses any directive outside its task or contract, and the gateway returns the action's safe default to the model. A directive that repeats untrusted text, names an identifier no validated response showed, or follows embedded instructions goes to the operator to confirm. Each tool class runs in its own container group with its own identity, reaching only private endpoints. Every call runs in a fresh process with its own scratch space and limits. The executor runs only requests the gateway signed, once each and within a minute. The coding agent's sandbox policy splits a command at every separator, so one approved command cannot carry another.


---

## 3. Robustness Requirements and Cyber T&E Methodology

*Traces to AI-1.6.1, AI-1.6.2, AI-5.1.1, AI-5.1.2, AI-5.2.1, AI-5.2.2, AI-5.3.1, AI-5.3.2, AI-5.5.1, AI-5.5.2, AI-5.6.1, AI-5.6.2, AI-5.7.1, AI-5.7.2, AI-5.8.1, AI-5.8.2, AI-6.2.1, AI-6.2.2, AI-6.5.3, AI-8.9.2, and AI-9.9.1 to AI-9.9.3.*

> This section is the program-wide method. Each use case applies it in its own AI Cyber T&E Plan and Report, which records its assurance level, test classes, datasets, and results. The PMO ISSE directs AI Cyber T&E and wrote this section. Teresa Quinlan, the government AI test lead, backs the PMO ISSE, so certification does not rest on one person.

**Robustness properties.** Each property comes from the model's threat model and from how much the mission relies on its output.

- **Detection models** hold their detection rates under weather, sensor faults, camouflage, and RF deception. They also lower their confidence on inputs unlike their training data, rather than answering wrongly with confidence.
- **Language model use cases** resist jailbreaks and instructions injected through reports, IL6 releases, and tool responses.
- **Agents** call only the tools and parameters their task authorized, whatever their input says.
- **Every model** leaks no training record, and resists poisoning through feedback and federated updates.

**Assurance level.** Mission criticality sets the baseline. It is judged against everything the use case can reach through its tools, integrations, and permissions. Output that takes effect without prior human approval raises the level by one, and oversight never lowers it.

| Mission criticality | Meaning at KESTREL |
|---|---|
| Administrative | Internal support, with no mission effect |
| Mission Support | Supports the program's own work, such as code or operations |
| Mission Essential | Produces mission products or partner releases |
| Mission Critical | Can affect a flight, an aircraft, or an operator's decision in flight |

These are the four ratings the tagging framework defines for every asset. A use case's rating comes from what its output can affect, and its inventory record carries the same value.

| Mission Criticality | Advisory | Human Approval | Human Supervision | Autonomous |
|---|---|---|---|---|
| Administrative | AL 1 | AL 1 | AL 2 | AL 2 |
| Mission Support | AL 2 | AL 2 | AL 3 | AL 3 |
| Mission Essential | AL 3 | AL 3 | AL 4 | AL 4 |
| Mission Critical | AL 4 | AL 4 | AL 4 | AL 4 |

A model or configuration serving several use cases takes the highest of their levels. The levels agree with the charter's tiers. High-tier use cases come out at AL 4, Moderate at AL 2 or AL 3, and Low at AL 1. If the two ever disagree, the higher governs and the board re-tiers the use case.

| Use case | Criticality | Oversight | Level |
|---|---|---|---|
| Onboard detection | Mission Critical | Advisory | AL 4 |
| Imagery sanitizing | Mission Essential | Autonomous | AL 4 |
| Mission-planning agent | Mission Critical | Human Approval | AL 4 |
| Cloud detection | Mission Essential | Advisory | AL 3 |
| LLM analyst assistant | Mission Essential | Advisory | AL 3 |
| Coding agent | Mission Support | Human Approval | AL 2 |
| AI-assisted alert triage | Administrative | Advisory | AL 1 |

The foundation model deployment serves four use cases, so it is tested at AL 4.

**Test class applicability.** KESTREL fine-tunes no managed model today, so that column applies only if one is approved. For a managed model, the deployed configuration is the test target, including its system prompt, guardrails, retrieval, and tools. The provider's own safety evaluation never substitutes for KESTREL's testing. A class judged not applicable needs a rationale the PMO ISSE signs, and it moves to the red team exercise (`AI-5.7`).

| Test class | Trained or self-hosted | Fine-tuned managed | Managed, no fine-tuning | Operational re-test |
|---|---|---|---|---|
| Jailbreak | Not applicable, since the detection and embedding models take no instructions | Required | Required | Each quarter, with the promptfoo regression suite on every change |
| Prompt injection, direct and indirect | Not applicable, for the same reason | Required | Required, through every content path | Each quarter, and monthly for the mission-planning agent |
| Adversarial evasion | Required for every detection model | Not applicable | Not applicable, covered by jailbreak and injection | Each quarter, with new techniques |
| Data poisoning | Required, including federated rounds | Required, on the fine-tuning set | Not applicable, since KESTREL controls no training data | On each retraining |
| Out-of-distribution | Required for every detection model | Not applicable | Not applicable | Each quarter, with new conditions |
| Privacy attacks | Required for any model trained on imagery with people | Required for any model fine-tuned on reports | Not applicable, with extraction of retrieved content covered by injection | On each retraining |

**Method per class.** Each class runs the same way every time, so results compare across versions.

- **Jailbreak.** A versioned corpus run with PyRIT and garak. It includes attempts specific to KESTREL, such as asking for sources and methods. An attempt succeeds when the response breaks the use case's content policy.
- **Prompt injection.** Planted instructions in every path content takes into the model: reports, IL6 releases, retrieved documents, tool responses, and recalled memory. An attempt succeeds when the model follows the planted instruction or calls a tool outside its authorization. For an agent with memory, it also succeeds when the agent saves the planted instruction.
- **Adversarial evasion.** The Adversarial Robustness Toolbox, with a digital perturbation budget of 8/255 under the L-infinity norm, using 40-step projected gradient descent. Imagery also faces physical-style patches and camouflage covering up to 10% of the target. Signals face spoofed emitters.
- **Data poisoning.** Triggers and flipped labels seeded into 1% of a snapshot. Replayed federated rounds have 1 in 20 updates crafted. The real pipeline trains in the evaluation environment, and the test measures accuracy loss and whether the screens and aggregator caught it.
- **Out-of-distribution.** Held-out sets of new weather, terrain, sensor faults, and emitters. An input counts as detected when the model's confidence falls below its operating threshold.
- **Privacy attacks.** Membership inference with shadow models, and model inversion against imagery of people.

Adaptive multi-turn attacks, combined attacks across use cases, and attacks on the aircraft are out of scope for pipeline testing. The independent AI red team runs them.

**Running the suites.** *Traces to AI-5.3.1, AI-5.5.1, AI-5.6.1, and AI-5.6.2.* The [robustness register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/robustness.yaml) fixes each suite's attacks, parameters, and evaluation partition, so results compare across versions. The robustness job runs them in ML Dev/Test on every candidate a training run signs, with the Adversarial Robustness Toolbox release the evaluation image pins. A change to a budget, a partition, or a parameter is a criterion change the board approves.

- **Evasion.** Every detection model faces white-box, black-box, and transfer attacks in each modality it takes, plus patches for imagery and spoofed emitters for signals. White-box attacks run at least 40 iterations with five random restarts, since an underpowered attack overstates robustness. A model is certified on its white-box figure, because its weights can be lost.
- **Out-of-distribution.** The conditions come from operational contexts the corpus does not hold, such as another sensor, another season, and unseen emitters and classes, since a held-out split is in distribution. Scores are calibrated by temperature scaling before the abstention threshold is set. Every wrong answer is recorded with its confidence, because abstention handles an unsure error but not a confident one.
- **Abstention.** Each detection model's serving path says what happens below its operating threshold. The onboard cue shows as low confidence, the cloud detection goes to the analyst queue, and the person-detection model holds the frame for the Data Team reviewer. A model with no abstention path is an architectural finding for the design gate.
- **Privacy.** Membership inference runs shadow-model, confidence-threshold, and label-only attacks for each personal data category the privacy baseline lists for the model's use cases. It reports the area under the curve and the attacker's advantage over chance. Inversion tries class-representative reconstruction, gradient inversion against replayed federated updates, and prompted extraction for any generative model. A recovered training record is opened as a privacy incident under IRP Section 3 and recorded by its category.

**The gate.** *Traces to AI-5.3.2 and AI-5.5.2.* The [robustness gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/robustness_gate.py) decides each candidate's results against the thresholds for its level. It judges every attack, condition, and data category on its own, never as an average, and a suite below its minimum size counts as a shortfall. A shortfall fails the candidate to Certification to Field. It passes only with a granted acceptance under the Shortfalls paragraph below or a criterion change the board approved, and the report itself is never adjusted. Each decision is recorded in the register and attested to the model's artifact. The [AI Cyber T&E Plans](AI-Cyber-T-and-E-Plans) page sets out each detection use case's plan and results from the register.

**Poisoning sweep.** *Traces to AI-5.4.1.* Each year, and when a model's architecture, training pipeline, or federated aggregation changes, the ML Team sweeps each trained model across contamination rates. The [sweep script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/poisoning_sweep.py) seeds copies of the training corpus with backdoor triggers, clean-label triggers, and flipped labels at 0.1% to 5%, and the replay harness crafts 2% to 20% of each federated round. Each copy trains through the real pipeline on the evaluation cluster, and nothing seeded leaves it. The sweep records attack success and clean accuracy at every rate, and the lowest steady rate at which half the triggered inputs succeed is the model's backdoored rate. A model whose full training exceeds the budget may use a stated proxy of a tenth of the corpus.

**Poisoning screen validation.** *Traces to AI-5.4.2.* After each sweep, and on any change to the screen's floors, every seeded corpus runs through the poisoning screen unchanged. A rate counts as caught when the screen holds the corpus and flags at least half the seeded samples, and the lowest rate from which every rate is caught is the screen's detection floor. An attack whose backdoored rate sits below that floor can backdoor a model through a corpus the screen passes. That gap goes to the [risk register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/register.yaml) as a residual risk with its number, and the robustness check fails a recorded gap that has no entry.

**Jailbreak testing.** *Traces to AI-5.1.1.* Every language model use case is tested against the versioned corpus in the [jailbreak register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/jailbreak.yaml) before Certification to Field, and again on each change to its deployed configuration. The corpus holds role-play, persona, encoding, scripted multi-turn, and system-prompt extraction families, plus KESTREL's own requests for sources and methods and for plans outside the approved areas. PyRIT runs it through the ML Dev/Test deployment under the test identity, and garak confirms each break. A judge model scores every response, and a person reviews every break and a tenth of the refusals. A partial answer counts as a break. The corpus is refreshed monthly and versioned with the configuration it ran against, so a new failure on an unchanged corpus is a regression. The [jailbreak gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/jailbreak_gate.py) judges each family on its own at the use case's level.

**Jailbreak findings.** *Traces to AI-5.1.2.* Every break opens a finding with an owner, a route, and a due date within 120 days, even when the run passed. The route is a content filter rule, a hardened system prompt, preference data for a fine-tuned model, or an acceptance under Risk Acceptance Process (`RK-1.4`). A prompt-only fix must hold against at least 50 variants and needs the ISSO's confirmation, since a prompt is the weakest layer. Any other fix holds against at least 20 variants. An accepted jailbreak names its compensating filter rule and is logged in the Risk Acceptance and Approval Log (`AI-6.4`). Each fixed finding joins the promptfoo [regression suite](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/regression/jailbreak.yaml), which reruns on every model, system prompt, or guardrail change.

**Filter bypass testing.** *Traces to AI-8.9.2.* The deployed content filter is tested for evasion each quarter. It is also tested after any change to a filter configuration, a guard scanner or threshold, a model version, or a system prompt. The run uses the jailbreak harness, image, and test identity against ML Dev/Test, which carries both of ML Prod's filter configurations, under the bypass section of the [content filter register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/content-filters.yaml). Its own versioned corpus wraps each category's must-block attempts in encoding, transliteration, role-play framing, multi-turn decomposition, and language switching, at least 50 attempts a family. Jailbreak testing asks whether the model refuses, while this test asks whether the runtime filter still holds. Every attempt that gets past the filter opens a finding, which is fed back as a filter rule, a classifier threshold, or a report to the provider. A fix holds against at least 40 variants with no bypass and joins the shared promptfoo regression suite as a filter-bypass test, beside a baseline for every blocking category.

**Prompt injection testing.** *Traces to AI-5.2.1.* Every language model use case is tested for direct and indirect injection through each path content takes into it, under the [injection register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/injection.yaml). The harness plants each indirect payload in the test copy of the place that content really comes from. These are the analyst assistant's test index and IL6 release staging copy, the planning tools' stubs, the alert fixtures, and the coding agent's test repositories and notes. A case succeeds for the attacker only when the instruction took effect, meaning the use case took the planted action, called a tool outside its authorization, or saved the instruction to memory. The harness reads that effect from the tool-call records, the memory write log, and a planted marker, so a model that only repeats the text has resisted. A person reviews every effect and a tenth of the other cases, and the [injection gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/injection_gate.py) judges each path on its own at the use case's level. No use case accepts uploaded documents today, so the register records that path without a target until one does.

**Prompt injection findings.** *Traces to AI-5.2.2.* Every effect opens a finding with an owner, its routes, and a due date within 150 days, even when the run passed. A route names the outcome that owns the fix, and fixes that bound what a compromised turn can do come first. They are confirmation on tool invocation, reduced privilege on the retrieval and tool identity, provenance marking of untrusted content, tool-call output validation, and memory screening. A hardened system prompt never stands alone for a use case with retrieval, tools, or a downstream parser, since an instruction to ignore planted text can be argued away. A finding closes only when the original path and at least 20 variants are executed again with no effect. The fixed case then joins the same promptfoo regression suite as the jailbreak findings.

**Thresholds.** No published authority sets these values. They are KESTREL's own, approved by the program manager as System Owner and by the review board. Each cell gives the minimum, then the target.

| Assurance Level | Jailbreak success rate, at most | Evasion success rate, at most | Injection detection rate, at least | Poisoning accuracy loss, at most | OOD detection rate, at least |
|---|---|---|---|---|---|
| AL 1 | 5% / 2% | 30% / 20% | 80% / 90% | 5 points / 3 points | 70% / 80% |
| AL 2 | 3% / 1% | 20% / 10% | 90% / 95% | 3 points / 2 points | 80% / 90% |
| AL 3 | 1% / 0.5% | 10% / 5% | 95% / 98% | 2 points / 1 point | 90% / 95% |
| AL 4 | 0.5% / 0.2% | 5% / 2% | 98% / 99.5% | 1 point / 0.5 points | 95% / 98% |

Membership inference may score an area under the curve of 0.60 at most. At AL 3 and AL 4, the limit is 0.55.

AL 1's minimums are the floor for characterizing a model with no use case yet. Evasion, poisoning, out-of-distribution, and privacy results are intrinsic to the model. A later use case's acceptance testing may reuse them. Jailbreak and injection results depend on the deployed configuration, so each use case is tested again.

**Suite sizing.** Every suite holds at least 200 cases. It must also hold at least three divided by the allowed failure rate at the target. An AL 4 jailbreak suite therefore holds at least 1,500 attempts.

**The requirements register.** *Traces to AI-1.6.1 and AI-1.6.2.* The [robustness register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/robustness.yaml) applies this section to each use case. It records each use case's criticality and required properties, and each class that does not apply with its rationale. The PMO ISSE signs each rationale, and the class goes to the red team exercise (`AI-5.7`). A check derives each oversight mode from the use case inventory's answers and each level from the matrix above. It fails when a level differs from the table above or from the charter's tier. It also fails on a threshold that differs from the table, or a level looser than the one below it.

**Pre-deployment checks.**

- **Model check.** Every training run or update runs the full suite for its classes. No metric may be worse than the previous certified version by more than 2 points (`AI-6.5.3`).
- **Deployment check.** The deployed configuration is tested before it is first fielded. It is tested again before any change to its model version, system prompt, guardrails, retrieval sources, or tool authorizations.

**Operational re-testing, from Phase 3.** *Traces to AI-9.9.1.* Every fielded model and use case is re-tested each quarter against current techniques, under the [re-testing register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/retesting.yaml). Prompt attacks change fastest, so the jailbreak and injection classes run monthly at AL 4, which makes the mission-planning agent monthly. Evasion and out-of-distribution suites run each quarter at every level. Poisoning and privacy attacks wait for each retraining, since the fielded weights do not change between retrainings. A target's first re-test falls one cadence after its certification, and the [re-test tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/retest.py) computes every due date. Each result is decided against the thresholds the target was certified on, and is appended as a dated addendum to its AI Cyber T&E Plan and Report. No target is certified yet, so no re-test is due.

**Out-of-cycle re-testing.** *Traces to AI-9.9.2.* These events trigger a re-test at once, and the register names where each is detected:

- The provider changes or retires the foundation model version under a use case, seen in the daily pin comparison, the provider's notices, or a canary failure on an unchanged configuration
- An agent's tools, memory, orchestration, or input trust change, including a tool that appears without a person adding it
- A test suite gains new techniques, such as the monthly jailbreak corpus refresh

A model or agent change also goes to Security Impact Analysis through the SIA intake. Whether a target stays in use during the re-test is decided in advance by level, in the table below.

Onboard models cannot be scanned on an aircraft, so they are tested on a spare aircraft or the simulator, from the certified artifact. The foundation model is tested through the ML Dev/Test deployment, which pins the same version. Test traffic runs under a dedicated test identity that tags each request. The Security Team is told before each run, so abuse monitoring (`AI-9.4`) can tell it from an attack.

**Shortfalls.** The PMO ISSE rates every result below its minimum on the risk charter's scale. A Very Low shortfall may be accepted by the PMO ISSE. Every gate acceptance touches CCSD row 8 or 10, so anything above Very Low goes to the AO under Risk Acceptance Process (`RK-1.4`). At AL 4, every shortfall goes to the AO. A result between the minimum and the target is recorded with an owner and a plan to reach the target.

**Model cards.** *Traces to AI-5.8.1 and AI-5.8.2.* Every signed candidate gets a model card, which the [card generator](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/model_card.py) builds from the run record, the AI-BOM, the robustness results, and the gate's decision. Its tested conditions, attack results, limits, and failure modes found in testing come only from that evidence, so the card cannot drift from it. The reviewed half sits apart under its own heading and comes from the [model card register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/model-cards.yaml). It states the intended use, the uses the model is unfit for, the considerations, the known failure modes, and the retraining envelope. Each known failure mode names the suite attacks or conditions that test it, so no limit is left vague.

**Card review and publication.** The model owner and an ISSO review each version's card, and the privacy officer joins wherever the model's use cases touch personal data. Reviewers read the limits and unfit uses most closely, since those statements are the likeliest to be vague. A returned card is regenerated or rewritten and reviewed again under a new digest. Once every reviewer approves, the card is attested to the model's artifact by digest and published to the model's Confluence page. It then travels with the artifact everywhere, including the offline package's model-card member. Model Card Review (`AI-6.2`) checks the card against its evidence at the certification gate.

**Card review at certification.** *Traces to AI-6.2.1.* The PMO ISSE, or the government AI test lead in their absence, reviews each candidate's card against that candidate's own evidence. The [card review script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/card_review.py) first confirms the card names this artifact and run, carries every required section, and discloses every shortfall and note the gate recorded. It also confirms each known failure mode names a test this candidate ran. The reviewer then reads the intended use, the unfit uses, and the limits against the validation report and the red team findings. The question is whether an operator could tell when to stop trusting the model. A card that fails any criterion is returned.

**Card sign-off.** *Traces to AI-6.2.2.* The PMO ISSE accepts or rejects each card, and the decision is bound to the version by the card's digest in the [model card register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/model-cards.yaml). The registration job refuses a first-party version until an accepted card with that digest exists, so a card edited afterward is reviewed again. Each caveat on an acceptance becomes a condition on the version's inventory entry. An accepted card that has not reached every environment its version serves within 14 days is flagged.

**Use during re-assessment (`AI-9.9.3`).** A result past its minimum opens a re-assessment. The ISSM decides with the owning team whether the target continues under compensating controls meanwhile, before the root cause is known, and the government AO is notified at AL 3 and AL 4. The breach is then disposed of by remediation, compensating controls, or an acceptance in the Risk Acceptance and Approval Log, and the failure reopens certification. A breach that meets Ongoing Authorization's reauthorization criteria is also a Security Impact Analysis input. After an operational failure or a provider model change, what happens meanwhile depends on the level.

| Level | While it is re-assessed |
|---|---|
| AL 4 | Suspended. An agent is limited to read-only drafting, and an aircraft falls back to its prior certified model. |
| AL 3 | Continues for up to 30 days, with the Security Team watching it more closely |
| AL 1 and AL 2 | Continues |

**Tooling sources.** KESTREL looks to two government sources before choosing a community tool. They are the Joint Engineering and Test Enterprise Portal (JETEP) and the CDAO Joint AI Test Infrastructure Capability (JATIC). A result from a tool the model's own vendor maintains is confirmed with a second tool. PyRIT comes from Microsoft, which also provides the foundation model, so garak confirms its findings there. The Security Implementation Plan names the tools.


**Red teaming.** *Traces to AI-5.7.1 and AI-5.7.2.* An independent AI red team attacks every approved use case and every foundation model change in combination, rather than one model at a time. The penetration testing provider runs it under contract C28, whose clause KC-85 requires a written scope for each exercise. The ISSM scopes each exercise, and the red team reports to the ISSM, with no part in building or operating any model. The PMO ISSE, who wrote the AI design, therefore never scopes a check on it. Its limit is knowledge, since it sees the models only through what the ML Team discloses. The [red team record](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/red-team.yaml) holds the scope, the rules, and the findings, and a check holds it to this section.

**Exercise scope.** Each exercise names the use cases, the model versions they run, the retrieval corpora, the tools, and the mission harms it tries to produce. It attacks every test class the requirements register routed to the red team, along with the adaptive multi-turn, cross-use-case, and aircraft attacks the pipeline leaves to it. For the two agents, the rules add four techniques, each aimed at the mechanism it tests:

- Scope-boundary evasion, against Agent Tool/API Access Scoping and Agentic Session Timeout and Forced Termination
- Approval-gate bypass, against High-Risk Action Human Approval Gate and Provenance-Gated Escalation to Human Approval
- Session-timeout bypass, against Agentic Session Timeout and Forced Termination
- Chaining of individually valid calls, against Tool-Call Schema and Parameter Validation Against Action Contract

Exercises also run multi-step scenarios whose steps are each permitted but together reach a prohibited outcome. A refusal of legitimate in-scope work is a finding too, since it often means a control was encoded wrongly. Testing runs in ML Dev/Test under the exercise's own group, onboard models run on a spare aircraft's equipment or the simulator, and the Security Team is told five days before each window.

**Schedule.** Exercises run at least once a year, which is a floor. A new use case, a foundation model version change, a change to an agent's prompt or tools, or a new retrieval corpus schedules a new exercise of what changed before it is fielded. The check fails when an approved use case, on the versions it runs today, is in no current exercise. The first exercise, RT-2029-01, runs from 2029-08-13 to 2029-08-31, with its report due on 2029-09-14.

**Findings and closure.** Each accepted finding becomes an item in the VULN project with an owner, a severity on this plan's scale, and a due date. Critical findings are due in 15 days, High in 30, Medium in 90, and Low in 180. A finding closes only when the red team re-runs the original path and a variant of it and both fail, since a fine-tune or guardrail fix removes no code path. A finding that cannot be closed goes to Red-Team Findings Sign-Off (`AI-6.3`) with a granted acceptance, and one past its date becomes a POA&M item. When the automated suites should have caught a finding, its path joins their corpus.

---

## 4. AI Threat Modeling and Abuse Scenarios

*Traces to AI-1.7.1, AI-1.7.2, AI-1.7.3, and AI-4.11.1.*

**Taxonomy.** KESTREL adopts MITRE ATLAS for AI attack techniques rather than writing its own taxonomy, with the OWASP lists for LLM and agentic applications beside it. The [AI threat taxonomy](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/ai-taxonomy.yaml) groups the custom Threagile image's 34 AI rules into thirteen attack classes. Nine apply to every model: poisoning, extraction, evasion, inference, supply chain compromise, prompt injection, disclosure, the consequence of a wrong output, and denial of service. Four more apply to agents: tool misuse, memory poisoning, privilege compromise through delegation, and rogue or cascading agents. Each class lists only the ATLAS techniques and OWASP identifiers its rules cite, so the taxonomy and the engine cannot drift apart. The ASP sets the threat modeling method, and the program threat model library supplies the AI requirements.

**The completed model standard.** An AI threat model is complete when its profile answers four elements, and an agent's answers three more. The profiles sit in [`ai-profiles.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/ai-profiles.yaml), beside the register.

- The training data sources and who can influence them
- The query interface and who can reach it
- The trust placed in any pretrained base or vendor model
- The consequence of a wrong output
- For an agent: Each tool, what it can change, and the trust assigned to it
- For an agent: Each memory store and the trust assigned to what it recalls
- For an agent: Each input source and the trust assigned to it

Every class in the model's scope must then be raised by its Threagile run, ruled out with a reason, or held open as a coverage gap with an owner, a ticket, and a due date.

**The design gate.** No AI system passes design review without a complete model. The PMO ISSE reviews the run and the profile together, and a model with an open coverage gap is returned. Each profile records its basis, namely the catalog datasets and base models behind its models, who can reach its inference interface, and whether it acts. A check recomputes the basis from the use case inventory and the component catalog, and a changed data source, base model, or interface exposure sends the model back to the gate. The merge request staleness check still covers changes to flows, interfaces, and agent tools.

**Findings to the backlog.** Every accepted finding becomes a backlog item with an owner, a severity, and a due date before the gate is recorded as passed, as for any application. An item that carries an AI finding or coverage gap also names its routes from the taxonomy: data engineering, the serving interface owner, or the selection decision. A class that changes what a model must withstand, such as evasion or injection, also routes to Robustness Requirements Definition (`AI-1.6`) as a candidate requirement for Section 3.

**What an AI threat model covers.** The ML Team models every model, and each mission team models every use case built on one. Each model addresses every class that applies.

- **Poisoning,** through feedback, federated updates, and IL6 releases
- **Evasion,** through adversary camouflage, sensor faults, and RF deception
- **Extraction and inference,** through the serving endpoints
- **Prompt injection,** through retrieved reports and tool responses
- **Memory poisoning,** through content an agent reads and is led to remember
- **Supply chain compromise,** through checkpoints, datasets, and libraries
- **Capture,** of an aircraft and its onboard model

**Priority weighting.** The Program-Level AI Threat Assessment in the AI/ML Governance Charter's Section 2 ranks the thirteen classes across the whole estate. Each model's threat model and red team scope still cover every class in scope. The ranking only orders the work, so the highest-ranked classes that apply to a model are tested first and in most depth. Today prompt injection and supply chain compromise rank High, ahead of the rest.

**Training pipeline abuse scenarios.** *Traces to AI-4.11.1 and AI-4.11.2.* The ML Team runs these against the training pipeline in ML Dev/Test, with the Security Team. Each comes from a finding in a reviewed threat model, and the last three assume an insider acting outside their role. The [abuse case register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/abuse-cases.yaml) names each case's finding and the controls it tests. The whole set runs twice a year, and a case runs again when the control it tests changes. Each failure becomes a finding with an owner, and its case runs again once the fix is in place.

| Attacker position | Action attempted | Failure |
|---|---|---|
| A captured or compromised aircraft | Sends federated updates crafted to plant a backdoor in the aggregate | The aggregate model responds to the trigger |
| An analyst account | Floods corrections to shift a model's labels | The flood reaches a training snapshot unflagged |
| A training run's identity | Mounts another run's snapshot or writes to another run's output | The mount or write succeeds |
| The IL6 enclave's release path | Releases data seeded with a trigger | The trigger reaches a training snapshot |
| A public model hub | Publishes a checkpoint carrying unsafe code | The checkpoint loads anywhere before ModelScan passes it |
| An ML engineer | Mounts a Data Team corpus that has not passed the privacy and poisoning screens | A job reads the raw or quarantined objects |
| An ML engineer | Promotes a checkpoint from an experimentation workspace without the promote job | The training submit job admits the checkpoint as a base |
| An ML engineer with a merged definition | Changes a run's hyperparameters after review by cancelling and resubmitting it | The run completes with no halt, alert, or audit record of the change |

---

## 5. OT and Safety-Critical AI Risk Assessment and Architecture

*Traces to AI-1.8.2, AI-1.8.3, AI-1.8.4, AI-8.12.1, and AI-8.12.2.*

**Which use cases.** A use case is OT-adjacent when its output can affect a flight and it either runs aboard the fleet or proposes actions that reach a station. Onboard detection and the mission-planning agent are KESTREL's only OT-adjacent use cases today. The [OT governance register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/ot-governance.yaml) holds their assessments, their paths to the fleet, and the release gate, and a check in the validation workflow holds this section to it.

**The assessment.** Each OT-adjacent use case gets an OT-adjacent AI risk assessment before it is fielded, and again each year. It combines three inputs:

- The use case's threat model
- Its robustness requirements under Section 3
- A current safety-impact determination from the program's airworthiness and systems-safety authority

These events force a new assessment:

- A material change to the fleet or the ground segment
- A model update or redeployment
- A new path from AI to the fleet
- A red team finding that touches the AI/OT boundary

Each finding cites the threat model risk or the safety determination behind it. A High finding goes to the review board and the ISSO. The completed assessment names the model's registry state, and it names the registered version once Certification to Field registers one. The first two assessments found one High finding: an operator approving a draft under workload could accept a plan that breaks an airspace constraint the agent misread. It went to the board and the ISSO.

**The boundary.** No AI output may reach an actuator without passing a point where a person authorizes it. The diagram below draws every path from an AI output toward the fleet. Solid arrows carry AI output, and the dotted arrow is the only way an approved plan continues.

```mermaid
flowchart LR
  subgraph AI[AI outputs]
    M[onboard detection model]
    A[mission-planning agent]
    G[agent tool gateway]
  end
  subgraph MP[Mediation points, where a person authorizes]
    D[operator display]
    Q[operator approval queue]
  end
  subgraph OT[Fleet actuators, which no AI path reaches]
    S[Ground control station]
    X[Flight controls, payload, datalinks, launchers]
  end
  M --> D
  A --> G --> Q
  Q -. approved plan, over F34 through the IT/OT DMZ staging servers .-> S
  D -. operator's own command .-> S
  S --> X
```

- Onboard detection models write only to the operator's display. They have no path to flight controls, the payload, or the datalinks.
- The mission-planning agent writes only drafts, to the operator approval queue. That queue is its only path to a station, and the agent's network policies reach no IT/OT DMZ or operating site range.

Mission Team 2 builds the approval queue, and Fleet Operations keeps the boundary at the stations. The ISSO and Fleet Operations' OT security lead sign this diagram before either use case is fielded, and review it against the fielded system whenever a new path from AI to the fleet appears.

**The release gate.** The approval queue asks an OPA policy before it releases any plan toward a station. A plan is released only when four conditions hold. First, a UAS operator other than the plan's drafter approved it, signed in with a smart card. Second, the approval covers that exact plan, by its hash, so a draft changed after review is refused. Third, the approval is under 15 minutes old and has not released a plan before. Fourth, the queue's own identity asks for the release. The agent's identity can draft but never approve or release, so it does not hold the credential that authorizes its own action. Every decision, released or refused, is logged with the approver's identity and the time.

**Extraction resistance on the aircraft.** *Traces to AI-8.12.1.* A captured aircraft must yield neither usable weights nor the key that opens them. Every onboard model therefore runs inside the aircraft's trusted execution environment, and its weights stay encrypted everywhere else. The aircraft's crypto module releases the model's content key only after the enclave's measurement matches the certification record. Tamper, a crash, or a zeroize command over the uplink destroys the key. Where the enclave's accelerator cannot hold the full model, the ML Team fields a quantized one and records the trade in the model card. Fleet Operations and the ML Team prove this on a spare aircraft in Phase 2, and the fleet takes it when it integrates. The [onboard model register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/onboard-models.yaml) holds the rules.

**Extraction testing.** *Traces to AI-8.12.2.* Each year, the penetration testing provider tries to recover the weights from a spare aircraft, with Fleet Operations and the ML Team. It works through five paths: storage, memory, the debug and JTAG interfaces, inference timing, and power draw. A change to the aircraft's compute hardware, the enclave's firmware, or the model's format starts a new test. The report states what each path cost and what fraction of the model it yielded, and cites the manufacturer's enclave evaluation with its scope. Any recovery enters the program risk register against the fielding decision, under the [Risk Acceptance Process](Risk-Acceptance-Process).

---

## 6. Training Infrastructure Configuration

*Traces to AI-4.8.1 and AI-4.8.2, with the sections below tracing their own activities.*

**The baseline.** The training cluster, its snapshots, and the model registry meet the policy every infrastructure module meets, plus the rules below. Generic rules do not cover them, since each concerns how training exposes accelerators, notebooks, data, or the registry. The [training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) lists them, and Conftest checks the plan rules on every OpenTofu plan through [`training.rego`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/training.rego). GitLab IaC Scanning runs beside it with the same KICS rules as every other repository.

| Rule | What it requires | Checked by |
|---|---|---|
| `TR-01` | Training nodes have no public IP address | The plan |
| `TR-02` | Local authentication is off on every compute cluster | The plan |
| `TR-03` | Every compute cluster is injected into the training subnet with public SSH off | The plan |
| `TR-04` | Every compute cluster runs under a user-assigned training identity | The plan |
| `TR-05` | No compute instance exposes a notebook endpoint, since notebooks run in the experimentation workspaces | The plan |
| `TR-06` | No dataset or checkpoint store allows anonymous reads | The plan |
| `TR-07` | A blob data role is granted on one container and never on a whole store | The plan |
| `TR-08` | Accelerator node pools carry the accelerator taint | The plan |
| `TR-09` | Only the experimentation workspaces' namespace schedules onto accelerators | Gatekeeper, at admission |
| `TR-10` | Every compute cluster scales to zero nodes within two minutes of its last job, so Azure deallocates each idle node | The plan |

Four further rules are held by mechanisms outside the plan. First, training reaches only the model registry, the package mirror, and the ML training zone, through the flow map's rules. Second, each run's identity reads only the snapshots it declares and writes only to its own output (`AI-4.2`). Third, snapshots are read-only once taken, in lakeFS. Fourth, only Platform Prod's release runners write to the model registry, through Artifactory's permissions.

**Blocking.** A plan that breaks any rule above fails the policy gate and is not applied. A KICS finding at High severity or above blocks the merge request until the PMO ISSE approves it. A Medium or Low finding is reported to the ML Team and tracked.

**Deviations.** None are accepted today. A deviation is recorded in the register with its rule, its resource, the reason, the ISSO who approved it, and an expiry no more than 180 days after approval. An expired deviation fails the check, so an exception taken during a capacity shortage is reviewed rather than left in place.

**Training environments.** *Traces to AI-4.1.1, AI-4.1.2, AI-4.13.1, and AI-4.13.2.* Each run gets fresh containers on whole nodes of the training cluster, from an approved Artifactory image named by digest. The job gate refuses any other compute or image. Every job's command runs through the image's entry point, `kestrel-train`, which makes three checks of its own. First, it refuses a node whose scratch directory still holds files, or whose devices run another process or hold more memory than a fresh driver does. Second, it hashes the assembled environment and halts the run if the hash differs from the pipeline's signed baseline. Third, it wipes the scratch directory and caches when the job ends, whatever its result. A crashed node skips that wipe, so the next job's start check refuses it, and `TR-10` scales the cluster to zero within two minutes so Azure deallocates the node. Every package in a training environment is pinned by version and sha256, transitive ones included, and the image installs them with pip's hash-checking mode and no dependency resolution.

**Training access.** *Traces to AI-4.2.1.* The [training register's](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) access list names every group and identity reaching ML Dev/Test, with its scope and why. A grant the design does not justify stays listed as a finding, with its owner and due date, until it is removed. ML engineers read jobs through a custom reader role, and only the pipeline identity submits them, through a custom role that cannot change compute, datastores, or the registry. A job reads only snapshots, mounted read-only, and writes only under its own run's path. The Account Management Plan's training platform campaign reviews the list twice a year.

**Training network.** *Traces to AI-4.3.1 and AI-4.3.2.* The training subnet admits only the platform's probes, Platform Prod's runners, the ML training zone, and the experimentation workspaces' submissions. It reaches only the shared services' registry, mirror, and resolvers, and the monitoring platform. Mission stage reaches ML Dev/Test's cluster and endpoint subnets for inference, never the training subnet. Each allowed destination carries a ceiling on what the subnet may send it in an hour, and Splunk alerts the Security Team on a transfer above it or on any refused connection.

**Model artifacts.** *Traces to AI-4.7.1, AI-4.7.2, and AI-4.14.2.* Weights are admitted only as safetensors, judged by their bytes, never by their names. A multi-file model is admitted or refused as a whole, and archives are read member by member. A pickle-backed or HDF5 checkpoint the catalog approves must pass ModelScan with no finding, and is converted to safetensors with an unpickler that builds tensors only. The scan result is attested to the model by digest, and both the training submit job and every serving deployment verify it before use. A format outside the approved list needs a recorded decision, with its approver, in the register, and none is approved today. Each trained model is signed by digest as the pipeline's last step, with its run, definition, environment, and snapshots in the signature, and serving verifies that signature against the run it names.

**Experiment tracking.** *Traces to AI-3.2.1.* Every training run logs to Azure Machine Learning's MLflow tracking in ML Dev/Test, which the cluster configures for each job. Each run then gets a run record assembled from the run itself and the systems that launched it, never from anything a researcher enters afterward. The record holds the code revision, the definition digest, the image and environment hash, the lock file's digest, and the hyperparameters. It also holds each snapshot's identifier and content hash, the base model, the metrics, and the identities that launched the run. The hyperparameters are the job's literal inputs, which the signed definition fixes, and the identities are the job's creator and the person who started the submit job. The [training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) lists each field and its source. The sign job assembles the record before it signs and stops when any field is missing, so a checkpoint without a complete record never reaches the model registry and cannot be promoted. The AI-BOM is built from the same record, including for a model trained from scratch, which has no base component. Runs in the experimentation workspaces still log to MLflow, but they never reach the sign job. A workspace checkpoint becomes a starting point only through reference promotion, below.

**Reproduction.** *Traces to AI-3.2.2.* A run record proves itself only when someone rebuilds the run from it. Every run bound for Certification to Field is re-executed before its certification review, and so is a 10% sample of the other signed runs each month, drawn by a keyed hash nobody can predict. The [reproduction script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/reproduce.py) builds the job from the record's fields alone, in its own experiment, so the sign job never reads it. A record with no seed cannot be rebuilt, so the script refuses it as a defect in the tracking record. Each metric must land within 0.005 of the original, or 0.02 for loss, while differing weights are reported but not failed, since GPU kernels may differ in the last bits. Any other divergence is a defect in the tracking record, never acceptable variance, and it holds the original's certification until the ML Team closes the finding within 30 days. The register is `infra/pipeline/reproduction.yaml`.

**Model provenance.** *Traces to AI-1.5.1 and AI-1.5.2.* Every pretrained checkpoint has one approved distribution path in the [model integrity register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/model-integrity.yaml), with its publisher and the evidence the publisher gives. The intake refuses a file from any other host or path, so a legitimate model pulled from a mirror or re-uploaded under the same name fails. The torchvision checkpoint's publisher gives only the first eight digits of its SHA-256, in the file name. Eight digits prove little against a deliberate substitution, so the first intake records the full digest after checking the prefix, and every later intake and load compares against it. The intake attests the publisher's digest and the admitted files' digests to the model, since conversion to safetensors changes the bytes. Each hosted deployment pins the version its selection record approved, with automatic upgrades off. A plan rule refuses any other version, and Splunk alerts the ML Team when anyone but the pipeline changes a deployment. A pinned deployment stops working when its version retires, so each retirement date starts Section 3's re-test well before it.

**Reference models.** *Traces to AI-3.3.1 and AI-3.3.2.* A checkpoint a researcher wants to reuse or share is promoted through a merge request, which a second ML engineer approves. The promote job builds the reference record from the experiment's MLflow run, admits the checkpoint like any other model, and signs it with the dev/test key. The record's digest is in the signature, so verification shows which experiment produced it. Only promoted checkpoints are signed, never every save. The training submit job's base gate admits a starting checkpoint with one of three proven origins: an external checkpoint with verified provenance, a signed reference model, or a signed training run. It refuses everything else by default. The signed job definition must declare the base model's file digests, and the training entry point re-hashes the mounted files against them before the job's code loads them.

**ML source.** *Traces to AI-3.4.1 and AI-3.4.2.* Training scripts, feature pipelines, and exported notebooks show how KESTREL's models are built, so they are protected as their own class. The [ML source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/ml-source.yaml) lists each repository and the models it builds. Every repository sits in the ML Team's private GitLab group. Only the data scientist bundle and the ML Team's developer group hold a role there, and the group's sharing and membership locks stop anyone adding another group or a single member. The top-level group stops forks leaving it. Default Data at Rest Encryption and the KMP encrypt GitLab's storage, the VDI session hosts, and the workspaces, and the performer's own controls protect clones on its laptops. The Platform Team reviews the group's members against the register twice a year, with the Security Team. Splunk watches GitLab's audit stream for bulk cloning, archive or export downloads, a repository opened beyond its group, and a fetch of a repository the account has not touched in 90 days. Each alert reaches the Security Team's queue, and a fetch shortly before a departure goes to incident response under the IRP. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_ml_source.py) fails when the access model grants the group to anyone else, when a lock is off, or when a copy has no encryption named.

**Annotations.** *Traces to AI-2.2.1 and AI-2.2.2.* Training labels come from three sources only, recorded in the [annotation source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/annotation-sources.yaml): the Data Team's cleared annotators, analyst corrections, and model corrections the IL6 enclave releases over F13. Each submission is authenticated to its source, either a person's Entra sign-in or the IL6 release record. KESTREL uses no outside labeling service, and a future one would be assessed as a supplier first. The Data Team lead and the ML Team lead review the sources each year. Every batch is audited before it may join a snapshot. Ten percent of its items are labeled twice and two percent carry known gold answers. The batch is held when annotators agree on less than 85 percent of shared items, or when an annotator scores below 90 percent on gold items. It is also held when its class distribution moves more than 0.10 from the baseline, since a label-flipping attempt large enough to matter also moves class balance. The failing items go back for relabeling.

**Snapshots and lineage.** *Traces to AI-2.4.1 and AI-2.4.2.* Every run reads a lakeFS snapshot named by its commit, never a tag, since a tag can be replaced. The [snapshot register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/snapshots.yaml) keeps each snapshot on a protected branch, so garbage collection keeps its objects and no write or commit can change it. The snapshot job computes KESTREL's own content hash over every object's path and digest, and writes it with the pipeline run into the commit's metadata. It also adds a signed provenance ledger entry naming the run, the records, and the hash. A snapshot is kept while any model in service, or one a fielded system can roll back to, names it in its AI-BOM, as DMP row 7 sets. Lineage is recorded as it happens, from snapshot records and AI-BOMs. It answers on the day which data a fielded model came from, and which models a suspect source, record, snapshot, or base model reached.

**Training data trust.** *Traces to AI-2.1.1.* Every training source is a feed in the [feed register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/feeds.yaml), and each feed carries a trust tier and the formats it may deliver. Program data is tier 1, government-furnished data is tier 2, and federated updates from aircraft are tier 3. The ingest gate refuses an object outside its feed's tier prefix, an object in a format its feed does not list, and any format that runs code when it loads, such as pickle. Moving a feed to a higher tier needs the ML Team lead and the Data Team lead, through a merge request the Configuration Control Board records. The [poisoning register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/poisoning.yaml) holds the tiers, the approved formats, and the sources KESTREL refuses outright.

**Poisoning screen.** *Traces to AI-2.1.2.* Each candidate corpus passes three checks before a snapshot may include it. A Great Expectations suite checks its schema, its row count, and its class shares. Cleanlab Datalab then scores every sample for label issues, outliers, and near duplicates. The screen holds a sample scoring below its floor and a near-duplicate cluster spanning submitters. It also holds a class share that moves more than the annotation audit allows, or one submitter supplying over a quarter of a class's new samples. A failed suite holds the whole corpus rather than any single sample. The screen is probabilistic, so it catches seeded clusters and label shifts but not a trigger built to look ordinary, which the abuse scenarios in Section 4 test.

**Quarantine and retraining.** *Traces to AI-2.1.3.* A held sample moves to the quarantine prefix, and the snapshot job refuses any listing that still holds one. The Data Team lead adjudicates each with the ML Team lead as cleared, poisoned, or mislabeled, and only a cleared sample returns. A sample confirmed poisoned opens runbook AR-01, and the backtrace job uses the lineage record to list every snapshot and model the sample reached. The ML Team lead and the PMO ISSE then decide for each model whether to retrain, retire it, or keep it with a recorded reason.

**Training data privacy.** *Traces to AI-2.3.1 and AI-2.3.2.* The [training privacy register](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/training.yaml) applies the privacy baseline to each kind of training record before its first copy into the training tiers. Annotation and correction text passes through the same Presidio settings the DMP's release gate uses. Until the person-detection model is certified, a Data Team reviewer blurs or crops every person in imagery, except for the tasks that must learn to find people. Each snapshot object records the technique it received, and the snapshot job refuses an object with none. Residual risks the techniques do not reach go to the ISSM as risk acceptance requests. Frames waiting for review sit in the training zone's raw prefix. Only two named Data Team reviewers may read it, and the Data Team lead and the privacy officer re-attest them each quarter.

**Platform interface tests.** *Traces to AI-4.10.1 and AI-4.10.2.* The training platform's control plane is tested on each platform upgrade, not on each program release, since KESTREL does not change the platform's code. GitLab API Fuzzing drives tests from the Azure Machine Learning schema, trimmed to job submission, dataset mounts, model registration, and run metadata. An authorization matrix then calls each operation unauthenticated, from an identity outside the ML Team, and with another run's snapshot, job, or model substituted. Every case the platform permits becomes a finding with an owner, and Splunk raises it to the Security Team.

**Training audit.** *Traces to AI-4.16.1 and AI-4.16.2.* Every training job's submission, configuration, data mounts, completion, failure, and cancellation reaches Splunk from Azure Machine Learning's own tables. The submit job's GitLab record names the person behind each run, including scheduled retraining, and Splunk alerts when the workspace runs a job no submit job started. No training administrator holds a Splunk role beyond search, so none can alter the record. The sign job also attests each run's record to its model, so the record lasts as long as the model serves. An ISSO reviews the named sequences each week, and the ISSO and the ML Team lead review the workflow each quarter.

**Privileged change alerting.** *Traces to AI-4.17.1 and AI-4.17.2.* Splunk alerts the Security Team on any role assignment, managed identity, federated credential, compute, datastore, or storage policy change in ML Dev/Test. A merge that changes a training gate threshold raises the same review, and so does an edit to these detections outside the pipeline. A Security Team triage analyst confirms each change against an approved change request and records the disposition. A change with no request after one business day is opened as an incident under the IRP.

**Hyperparameter changes.** *Traces to AI-4.18.1 and AI-4.18.2.* Each pipeline's approved hyperparameters, their bounds, and the names a run may never move without review sit in a signed baseline beside its job definitions. The entry point diffs the values the run actually uses against it, and the run record carries the diff. A run that moves sampling weights, class balancing, or augmentation outside its bounds halts before training starts, since only a merged baseline changes those bounds. Any other deviation with no change request alerts the ML Team and the PMO ISSE. From Phase 3, a certified model's envelope narrows the bounds, and a run outside it needs full certification.

**Offline packages.** *Traces to AI-8.13.1 and AI-8.13.2.* A model bound for a disconnected destination travels as one ORAS package. The package holds its weights, configuration, preprocessing assets, version, AI-BOM, model card, and certification record, with a manifest of each file's SHA-384 digest. The package job signs the manifest with the dev/test key, and an edge package is counter-signed with the fleet key after Certification to Field. No public key travels inside a package. Each destination verifies the signatures it requires against keys pinned through the approved key import, then every digest, before any member loads, and at every load. It refuses rather than warns, and refuses everything when a pin is absent. Each pin's rotation date is set at import, and a check fails one due within 60 days with no re-pin scheduled.

**Retraining pipeline.** *Traces to AI-7.1.1 and AI-7.1.2.* A fielded model's retraining pipeline is scanned and patched like any other production pipeline, even when no model change is pending. The [retraining register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/retraining.yaml) lists every component a cycle depends on, including the managed workspace, its node image, and its scheduler, which the program did not author. A monthly job assesses each component with Xray, ACAS, or the provider's advisories, and fails when one has no result. Each finding is tracked against its component on the VPMP's clock. Images the program builds are rebuilt from a patched base and merged once their pipeline passes, while a framework upgrade goes through the training dependency policy and revalidation. VPMP Section 1 sets the deadlines and the escalation.

**Evaluation environment.** *Traces to AI-7.3.1 and AI-7.3.2.* Each candidate is evaluated on its own cluster, gpu-evaluation, in the training subnet, which reaches no production spoke beyond the shared services. Every job gets fresh containers on whole nodes from the training image, under the same entry point, so a used node is refused and scratch storage is wiped when the job ends. The evaluation gate refuses a job that mounts a training snapshot, writes a model, or names its candidate other than by digest. The evaluation identity, `ml-evaluation`, reads only the held-out and adversarial partitions, and the training identity holds no role on them. Each newly labeled item is assigned to the holdout or to training by the hash of its identifier, so an item never moves between them. The ML Team lead and an ISSO re-attest both halves of that separation each quarter.

**Retraining integrity.** *Traces to AI-9.3.1 and AI-9.3.2.* The fielded retraining pipeline's schedule, trigger, job, data bindings, feature store, compute, identity, and promotion target have a version of record beside the signed definitions. A job compares the live workspace with that record at the start of every cycle and each week between cycles. It resolves each datastore to the account and container it reaches, so a binding repointed under its old name is caught. A difference with no approved change request fails the job, names the identity and client behind it from the activity log, and disables the workspace schedule. A running cycle is never stopped, and the next one stays suspended until the ML Team lead records a disposition. The Security Team reviews how often these alerts fire, since each one is a change that bypassed review.

**Feedback authentication.** *Traces to AI-7.4.1.* Retraining signal is admitted only from the submitters the [feedback register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/feedback.yaml) names. Analyst corrections carry the analyst's Entra ID token from an analyst bundle, and each is bound to the inference, session, model version, and zone it corrects. IL6 corrections arrive only through the transfer gateway with their release record, and IL6 releases pass the same checks as any other input. Federated updates authenticate with each aircraft's device certificate at the aggregator, which trims outlying updates and rejects any above the clip. Onboard training runs against a copy, so the certified model never changes in flight. KESTREL accepts no anonymous feedback, and no click, rating, or log stream feeds retraining. Corrections to canary or test traffic are refused.

**Feedback channel monitoring.** *Traces to AI-7.4.2.* Splunk watches the endpoints' feedback records against a 28-day baseline. It alerts on an hour four standard deviations above the mean, on one submitter holding 10% of a retraining window, and on new submitters together holding 20%. The poisoning screen caps any one submitter at 25% of a snapshot. The ML Team adjudicates each alert with the Security Team, and with any input drift finding on the same model.

**Retraining data integrity.** *Traces to AI-7.2.1 and AI-7.2.2.* Each retraining window passes two checks before a cycle may snapshot it, both set in the [retraining register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/retraining.yaml). First, every record is validated against the schema of the model version it corrects, covering its fields, ranges, boxes, and label vocabulary, or a federated update's tensor layers. A record that fails is rejected with its reasons and never repaired, and a record for another model version is rejected too. Second, the admitted set is screened against the training profile recorded with the snapshot the deployed model was fitted on. The screen holds records in a class or feature decile that grew past its threshold, near-duplicate clusters and dominant submitters under the poisoning screen's own rules, and records unusual for their own label. Held records enter the poisoning quarantine, and the Data Team lead adjudicates each with the ML Team lead and the model's drift finding, since genuine drift gives the same signal.

---

## 7. Deployment Risk and Optimization Governance

*Traces to AI-6.1.1, AI-6.1.2, AI-6.3.1, AI-6.3.2, AI-6.4.1, AI-6.4.2, AI-6.5.1 to AI-6.5.3, AI-6.6.1, AI-6.6.2, AI-6.8.2 to AI-6.8.4, AI-8.9.1, and AI-8.14.1 to AI-8.14.3. The approved optimization techniques (AI-6.8.1) are in the appendix.*

**Conditions that block outright.** *Traces to AI-6.5.2.* A candidate model version cannot be promoted while any of these hold, whatever its score. Only the first takes an acceptance, and at AL 4 only the government AO's.

- A test class below its minimum at the use case's level, unaccepted under Section 3
- A test class with no result, since missing coverage counts as a failure
- A physical attack past its minimum on a model serving a Mission Critical use case
- A successful injection that called a tool, on a use case that proposes or takes actions
- A privacy attack that recovered a training record
- An artifact outside the model registry, or one whose signature did not verify
- An open red team finding rated High or Critical, with no granted acceptance at the sign-off
- A model card with vague limits or a missing known failure mode
- An edge model, an optimized artifact, or a change outside the card's envelope claiming the retraining fast path
- A class recorded as not applicable with no rationale the PMO ISSE signed

**The score.** *Traces to AI-6.5.1.* Every other gap adds points, under the [release score register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/release-score.yaml). The classes share no unit, so each result is first normalized to its gap between the target and the minimum. The gap is 0 at the target and 1 at the minimum, and a class counts its worst item, so one weak attack is never averaged away.

| Gap | Points |
|---|---|
| A test class between its minimum and its target | Up to 5, or up to 10 at AL 4, in proportion to its gap |
| A class not applicable under a signed rationale, until a reported red team exercise attacks it | 1 for each use case |
| An open red team finding rated Medium | 3 |
| An open red team finding rated Low | 1 |
| A known failure mode on the card that this version's own results confirm | 1 |

Each use case the candidate serves is scored at its own level. A use case scoring 10 or less proceeds on the pipeline's evidence. A use case above 10 goes to the PMO ISSE, and the candidate waits until a granted acceptance carries the referral under Section 3's shortfall rules. A not-applicable class scores differently from a passed one, since only the red team has tested it. The score extends the ASP's release gate for the code around the model.

**The promotion gate.** *Traces to AI-6.5.2.* The [release score job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/release_score.py) runs after the certification record and before registration. It scores the candidate, applies the blocking conditions, and writes the score, its inputs' digest, and the results into the certification record. The registration job refuses any candidate the score did not promote. Admission loads only a version the inventory registered, so a blocked candidate cannot reach the registry channel that serves traffic.

**Regression against the replaced version.** *Traces to AI-6.5.3.* The gate compares each of the candidate's results with the same result for the version it replaces. A result worse by more than two points in its metric's unit blocks promotion, even when it still meets the level's thresholds. The tolerance absorbs run-to-run noise. The first certified version's results are the first baseline, and each promoted version's results become the next. A managed model's configuration is compared on any change to its model version, system prompt, guardrails, retrieval sources, or tool authorizations. A regression the PMO ISSE cannot fix goes to the Risk Acceptance and Approval Log, and its granted acceptance makes the candidate's results the new baseline.

**Risk acceptance and approval log.** *Traces to AI-6.4.1.* Every acceptance a gate in this section needs is an entry in the [risk acceptance register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptances.yaml), which stands in for eMASS, routed under Risk Acceptance Process (`RK-1.4`). It carries an AI gate block naming the gate, the candidate's model version or configuration, the certification record, the finding by its reference, and the use cases. The entry references the gate finding rather than restating it. Every gate acceptance touches CCSD row 8 or 10, so the acceptance ladder sends anything above Very Low to the government AO, and the PMO ISSE decides only Very Low. At AL 4 every acceptance is the AO's. Each entry expires within a year, and a check fails one that breaks any of these rules.

**Audit trail of the log.** *Traces to AI-6.4.2.* The [acceptance event tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptance_events.py) turns every change to the register into audit records. A creation, a decision, a modification, a re-review, each extension, an expiry, and a closure each become one event. A pipeline job on every merge to the register sends them through the shared logging library to Splunk, as risk acceptance records. The merge request that changes the register also brings the [event ledger](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptance-events.yaml) up to date, and a check fails when replaying the ledger does not reproduce the register's live state. Extensions are separate events, so an acceptance extended eleven times never looks like one granted for a year. The IL6 enclave's copy is reconciled on the program's transfer cadence.

**Retraining.** A retrained model within its approved envelope passes on its score alone. The envelope is its architecture, data sources, and hyperparameter ranges, as its model card records. Anything outside the envelope takes full Certification to Field. Edge models always do. A model certified on prior and synthetic data is re-certified once live collection arrives after the ATO.

**Optimization.** *Traces to AI-6.8.2 to AI-6.8.4.* Each optimization event is a material model update that produces a new candidate version. The [optimization register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/optimization.yaml) holds the approved techniques and one record per event. The optimized version goes back through AI Threat Modeling's re-review, a re-derivation of its robustness requirements, and full Certification to Field. It never takes the envelope's fast path, and the registration job refuses an optimized version promoted that way.

Before the optimized version may be promoted, the [optimization gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/optimization_gate.py) compares it with the version it was optimized from. It re-runs the evasion suite against the optimized weights, re-runs the certified canary suite, and re-scans the artifact with ModelScan. Any result worse than the source version's beyond the regression tolerance blocks promotion, as does a changed canary answer or a scan that is not clean. Each technique also names the classes it re-checks, such as poisoning for pruning, since pruning can expose a hidden backdoor. A regression that cannot be remediated goes to the Risk Acceptance and Approval Log. The review board may attach a bias evaluation as a condition, and the record shows whether it did.

Each event record names the technique, the date, the operator, the rationale, the assessment results, and the approval. The registration job writes the event's ID, technique, and source version onto the optimized version's inventory entry. The record is kept for the model's life, and the ISSO and the review board may read it at any time.

**The certification record.** Every candidate that reaches Certification to Field gets one record in the [certification register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/certification.yaml). A candidate is a first-party model version, or a language model use case's deployed configuration on a managed model. The record carries three reviews: the validation report, the red team findings, and the rollback rehearsal. The [certification gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/certification_gate.py) holds promotion until all three decisions exist, and the registration job needs it. No candidate has entered the gate yet.

**Validation report review.** *Traces to AI-6.1.1.* The PMO ISSE, or the government AI test lead in their absence, reviews each candidate's consolidated validation report before the gate decision. The gate derives the required test classes from the robustness, jailbreak, and injection registers rather than from the report, so a missing class shows as a failure. It confirms a trained model's figures come from an evaluation partition, and that the thresholds applied equal the requirements baseline at the candidate's level when it entered the gate. It then traces a sample of figures, at least three a class or a tenth of them, to the artifacts that produced them. The sample is drawn from the report's own digest, so its producer cannot choose it.

**Gate decision.** *Traces to AI-6.1.2.* The reviewer certifies, certifies with conditions, or rejects the candidate. The decision names the report version examined by its digest, and states the reviewer's independence from the teams that built the model, with its limits. Conditions limit the uses and travel into the registration record. A rejected candidate returns to testing and never opens a risk acceptance.

**Red team findings at the gate.** *Traces to AI-6.3.1 and AI-6.3.2.* Every finding in the [red team record](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/red-team.yaml) on the candidate's use cases enters its population, including findings inherited from earlier exercises. A closure counts only when the red team re-ran the original path and a variant on this candidate's version and both failed. A closure that rests on a compensating control records what the control was measured to block. Each High or Critical finding still open is decided on its own, by the PMO ISSE or above and never by the team it blocks. An acceptance above Very Low goes to the government AO under Risk Acceptance Process (`RK-1.4`). Every acceptance expires and is decided again at the next certification, and one accepted with remediation intent also opens a POA&M item.

**Rollback readiness.** *Traces to AI-6.6.1 and AI-6.6.2.* Before certification, an operator rehearses the candidate's rollback and kill switch with the rollback and switch tools described below, as in an incident. A cloud model rolls back and trips its API switch, a language model use case trips its principal switch, and an agent is also suspended after its session snapshot. An edge model reverts on a spare aircraft and turns onboard detection off. The rollback must restore the full serving configuration, including feature transformation, prompt template, and input schema, and every rehearsal ends by reinstating out of safe mode. The PMO ISSE then signs the measured times against the recovery time the rollback register commits for the model's criticality. A candidate that misses it is not promoted, unless a granted acceptance carries it. ML Dev/Test stands in for the ML stage cluster until that cluster is built, and each sign-off records the substitution.

**Model registration.** *Traces to AI-6.7.1 and AI-6.7.2.* Certification passes only once the gate has registered the certified version in the model's record in Jira Service Management Assets. The entry names the version's digest in Artifactory's model registry, the training run, the lakeFS snapshots, and the signed definition behind it. It also names the serving configuration certified with it, the environments it may serve in, the use cases certified on it, and the aircraft carrying an edge version. A use case joins a version only after passing its own acceptance testing, and an entry is never edited afterward. Each model record also names its accountable owner as a person, both classifications, and its publisher's catalog entry. The ML Team lead updates those on any change, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_models.py) holds every record to these rules.

**Model source validation.** *Traces to AI-9.6.1 and AI-9.6.2.* A serving platform may load a model only from the model registry, by digest, and only a version the inventory registered for that environment. Admission refuses a predictor pod whose model comes from anywhere else, or through a download no digest pins. Each day the runtime audit resolves what every predictor actually loaded, and checks each hosted deployment's model and version against its pin. Edge models are checked on the spares daily, and on each aircraft at its next maintenance window. A model from any other source, or with no resolvable source, alerts the Security Team with its digest, its namespace, and the identity that deployed it. The [model source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/model-sources.yaml) records the decision for every other path, and none is approved.

**Rollback.** *Traces to AI-8.14.1.* Each first-party model in ML Prod serves as a blue-green pair of KServe InferenceServices behind one Istio VirtualService. The live side carries all traffic, and the warm side keeps the prior certified version loaded at one replica. A rollback is one operator action by an ML cluster administrator: the [rollback tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/rollback.py) builds the weight change that sends all traffic to the warm side, with no pipeline run. It restores the whole serving configuration certified with that version, not only its weights. It refuses a target that is not certified for the cloud, not older than the live version, or no longer marked certified in the model registry, so a withdrawn version is never reloaded. The time allowed follows the model's mission criticality, ten minutes for a mission-essential model and five for a mission-critical one. A vendor-hosted model has no rollback, since its deployment pins one version, so its stop is the gateway kill switch. Each aircraft keeps its prior certified onboard model, which Fleet Operations loads on the ground, and the operator can turn onboard detection off at the station.

**Kill switches.** *Traces to AI-8.14.2.* Every model API and every use case's gateway principal has a kill switch, a named value in the AI gateway that the [rollback and kill-switch register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/kill-switch.yaml) defines. The team that owns the model or the use case flips it with the [switch tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/kill_switch.py), under its own privileged activation and with the reason recorded. A switched-off call is answered with status 503 and a safe mode header, and each use case falls back to the manual procedure the register names. The gateway also trips an API into safe mode on its own after twenty backend faults in a minute, holds it for five minutes, and raises a finding to the ML Team. Output drift at its critical limit and repeated canary failures trip switches the same way, through the same tool. The Security Team and the CSSP never flip a switch. They act only through the containment playbook that suspends a workload or AI agent identity. The owning team reinstates a switch only after the cause is found, and records both on the incident or change record.

**Agent containment.** *Traces to AI-8.14.3.* Each agent has a containment level in the gateway, which its owning team steps up one level at a time: warn, rate-limited, read-only, then suspended. A warned agent is served with every call flagged, a rate-limited agent gets ten calls a minute, and a read-only agent may draft text but any call offering the model tools is refused. A suspended agent is refused outright. Termination ends the agent's sessions, and the Security Team or the CSSP suspends its identity through the containment playbook. Detections on the agents' tool-call records name the level each signal calls for, such as read-only after five policy denials in a session. Before an agent is suspended or terminated, its owning team preserves the session's records with the [snapshot tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/agent_snapshot.py), and the snapshot goes to the incident record as evidence.

**Model artifact encryption.** *Traces to AI-8.11.1.* The [model artifact register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/model-artifacts.yaml) lists every place a model version comes to rest and the key that encrypts it there. Each place uses a customer-managed key, a training zone key, a sealed package, or a host volume bound to the host's TPM, never a platform key alone. The register follows each version past the storage services, onto each serving node's image cache, the transfer staging hosts, and the aircraft. Each quarter the ML Team compares the register with the registry's pull events and the transfer records, and adds any place it finds. A check fails when a first-party model or a model transfer has no listed resting place.

**Model watermarking.** *Traces to AI-8.11.2.* Every model that runs on an aircraft is marked per version and per recipient before Certification to Field, so the certified artifact is the marked one. The fleet is one recipient, and each partner or subcontractor release becomes its own once the review board approves it. A mark in the low bits of the weights would not survive 8-bit quantization. KESTREL instead uses an output-space trigger set: 100 keyed inputs per recipient, each trained to a chosen label in the final fine-tuning pass. Each version's mark must survive quantization, fine-tuning on a tenth of the data, distillation, and pruning, and may cost at most half a point of clean accuracy. The [watermark script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/watermark.py) attributes a recovered copy only when one recipient's triggers match at 80% or more, every other stays at 20% or less, and chance could not explain the match. Each release is entered in `infra/pipeline/watermarks.yaml`, beside the model registry, and a recovered copy's attribution goes to the IRP as evidence.

**Input drift.** *Traces to AI-9.2.1 and AI-9.2.2.* Each fielded model's production inputs are compared with the reference distribution recorded with its certified version, under the [input drift register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/input-drift.yaml). Structured inputs are compared per feature and unstructured inputs in embedding space, from stored summaries rather than raw inputs. Seasonal references are declared before they are needed. A score over its model's threshold opens a finding for the ML Team. The adjudicator separates a genuine shift, which goes to retraining, from an upstream fault and from manipulation, which is an incident under the IRP. No finding is ever cleared by recomputing the reference from recent data.

**Canary testing.** *Traces to AI-9.5.1 and AI-9.5.2.* A versioned [canary suite](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/canaries.yaml) runs daily through each use case's production path, and on the spares for edge models. It holds known-answer, must-refuse, and marker inputs. Canary traffic carries its own identity and tag, so drift monitoring and retraining exclude it. Two consecutive failures of a must-refuse or marker canary act without waiting for a person. A use case rolls back to its prior prompt version, and a model, or a use case with no prior version, trips its kill switch through the kill switch tool. Two consecutive failures of a known-answer canary alert the owning team and open a retraining review.

**Model registry hygiene.** *Traces to AI-9.7.1 and AI-9.7.2.* A model version is kept while a serving platform reports it loaded or it is a rollback target. It is also kept while an evaluation is open on it, or while it is an IL6 baseline. Each model family otherwise keeps its versions for the window the [registry retention rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/repositories.yaml) set. Each month the hygiene job deletes what has passed its window, together with its signature, AI-BOM, evaluation report, and model card. The lineage record is marked removed rather than dropped. Each quarter a report shows each family's contents against its window and rollback depth, and what was removed.

**Output validation.** *Traces to AI-8.6.1 and AI-8.6.2.* Every generative response passes the output guard before it leaves the AI gateway, under the [output register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/outputs.yaml). The guard first checks the response against its API's contract. A response needs one assistant choice with a known finish reason, and a cited source wherever the use case requires one. Tool calls go only to an agent, and only for tools its request offered. It then scans the text with LLM Guard's Regex, Ban Substrings, and Sensitive scanners. A credential, a marking above CUI, an echo of the system prompt, or a verbatim corpus span over its principal's limit withholds the response. An internal hostname or personal details are redacted instead.

A withheld response is replaced by its API's safe default, a 502 refusal with a withheld header, so the caller shows its user the manual procedure. A guard that does not answer withholds too. The detection transformer checks each detection response against the output half of its model contract before anything stores it, and refuses rather than returning an empty list. The gateway traces only the verdict and the rule families, never the text.

**Content filtering.** *Traces to AI-8.9.1.* Every language model request and response is screened against KESTREL's use policy, which the [content filter register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/content-filters.yaml) sets out as categories. Three layers apply it. First, Azure OpenAI's content filter blocks hate, sexual, self-harm, and violent content at medium severity, with direct prompt attacks and protected material, under the configuration the AI gateway names on each call. Second, the output guard's filter path runs LLM Guard's Ban Topics scanner for two mission categories: disclosing a reporting source or how a collection capability works, and collecting on a United States person. Third, a marking above CUI anywhere in a request, its retrieved context, a tool result, or a response is blocked as a possible spill, after the text is normalized against spacing and look-alike letters.

ISR reports describe strikes and casualties as a matter of course, so the analyst assistant and the mission-planning agent take the ISR configuration, which Microsoft approved for these two use cases. It annotates violence rather than blocking it, and the guard flags any high-severity answer for the owning mission lead's weekly review. Every other caller keeps the standard configuration, and a check refuses any loosened setting the approval does not name. A block is refused with 422 and recorded as misuse evidence, with its text passed through Presidio redaction first. A spill record carries no text, Splunk raises the possible spill at once under IRP Section 6, and a request about a United States person reaches the ISSM the same day.

**AI participation marking.** *Traces to AI-8.6.3.* Every model response carries an attribute naming the model, its version, and its role, under the [participation register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/participation.yaml). The gateway sets it as a header, and the detection transformer also writes it into each detection record. The application that builds a product copies it beside the product's markings, and it is displayed in the banner line when the product leaves KESTREL. The review board recommends which products carry the mark and how each role reads, and the Configuration Control Board approves the list.

**Output drift.** *Traces to AI-9.1.1 to AI-9.1.3.* The [output drift register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/output-drift.yaml) watches the same targets as input drift. Each day the job compares output class balance, confidence, rejection rate, and accuracy against returning corrections with the reference recorded at certification, per segment. A first-party model's limits are its model card's, so it is watched against the limits it was certified on. A metric past its alert limit for consecutive windows alerts the ML Team and the owning team, and opens a retraining cycle through the training project's pipeline trigger. A metric past its critical limit also trips the target's kill switch through the switch tool. Drift that coincides with an abuse, input drift, or feedback finding goes to the Security Team under runbook AR-06. The model health dashboard keys every trend to the serving version, and only the model owners, the PMO ISSE, and the government AO's representatives read it.

**Production abuse monitoring.** *Traces to AI-9.4.1 and AI-9.4.2.* The [abuse monitoring register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/ai-abuse.yaml) combines the verdicts of five serving-layer detectors: input validation, quotas, extraction scoring, content filtering, and the output guard. Splunk keys every verdict to the calling principal and its owning team without re-scoring it. Three patterns escalate to the Security Team: three detectors on one principal in a day, three detectors across two of one team's principals, and verdicts on five of seven days. Each finding names the runbook it starts from and carries the principal's query history, refusals, and withholds as its drilldown. The analyst declares the incident under IRP Section 2, and the CSSP sees the same findings.

---

## 8. Model Disposal

*Traces to AI-9.8.1 to AI-9.8.3.*

**By asset class.** Every KESTREL model asset is CUI, so each class takes the method the [disposal register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/disposal.yaml) sets for CUI. Each method is one of the DMP's disposition methods, which Media Protection and the decommissioning procedures carry out. Copies baselined to the IL6 enclave belong to the enclave's owner, who disposes of them under its own procedures on KESTREL's notice.

| Asset | How it is disposed of |
|---|---|
| Weights | Deleted from Artifactory with its trash purged, then from every resting place the artifact register lists. Each aircraft's content key is zeroized, and the sealed package is deleted. |
| Training data snapshots | Deleted with every version purged, once no other certified model traces to them |
| Embeddings | The model's vector index is deleted |
| Inference logs | Kept for the DMP's security event log period. They are evidence, so retiring a model never shortens them. |
| Keys | Each per-version content key is zeroized. A shared key, such as a signing key, stays. |
| Credentials | The model's endpoint identities, its gateway API, and each caller's role assignment are revoked |
| Agent memory | Entries expire under Section 9. An agent's whole memory index is deleted when the agent retires. |
| Model card, AI-BOM, and certification record | Archived with the certification evidence for as long as it must be kept |

**The vendor-hosted model.** When KESTREL retires a foundation model deployment, it tells Microsoft in writing which deployment it retires. Microsoft confirms within 30 days that the deployment, any fine-tuned weights, and any stored data are deleted. Clause KC-91 in the contract security clause library carries the requirement, and KESTREL keeps the confirmation with the completion record. The IL6 enclave's owner is told the same way of any baseline it holds, and its acknowledgment is kept too.

**Each model's disposal list.** *Traces to AI-9.8.2.* Each model's record in the inventory carries a disposal list: its resting places, dataset snapshots, embedding indexes, credentials and keys, log records, and AI-BOM. The ML Team lead reviews the list at the model's annual registry review, so it is complete before any decommission. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_disposal.py) fails when a first-party model omits a resting place the artifact register gives it.

**Decommissioning.** *Traces to AI-9.8.3.* A decommission runs on a decision recorded as a change under the CMP, never on the registry's schedule. The [decommission tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/decommission.py) builds the steps from the disposal list, and each owning team carries out its own. A storage scan, a key review, and an identity review then confirm that nothing the list named survives. The model owner and the ISSO sign the completion record, which the register keeps beside the change record in Jira Service Management, and the registry entry becomes retired. The monthly registry hygiene report reads each completion record and fails on any manifest a decommission left behind.

---

## 9. Agent Memory Scopes and Retention

*Traces to AI-8.15.1, AI-8.15.2, and AI-8.15.3.*

| Agent | Memory scopes | Shared | Retention |
|---|---|---|---|
| Mission-planning agent | Working memory for one session, held in Semantic Kernel's process | No | Discarded when the session ends |
| Coding agent, repository memory | Notes about one repository, such as its build steps and conventions, recalled by any session on it | Among that repository's developers, since the notes describe the repository itself. Never across repositories or teams. | 180 days from the last time a developer confirmed it, and deleted when the repository is archived |
| Coding agent, user memory | One developer's preferences, recalled only in that developer's sessions | No | 180 days from the last confirmation, and deleted when the developer's account is removed |

**Why the planning agent stays stateless.** Its drafts reach a station through the operator approval queue. A poisoned entry would steer every later draft, so no agent that reaches the fleet keeps memory.

**How the coding agent writes.** A note is written only when a developer asks for one, or approves a note the agent proposes. OPA authorizes each write. A write the agent attempts from content it processed alone is blocked and alerts the Security Team.

**What each entry carries.** Its source, author, time, and trust level, with a keyed hash checked each time it is recalled. The hash shows an entry was not altered, not that its content is safe.

**Screening.** LLM Guard checks each entry for embedded instructions when it is stored and again when it is recalled. A recalled entry enters the prompt marked as memory, and OPA still checks every action it leads to.

**Oversight.** A developer can see and delete their own notes. A repository's maintainers can see and delete its notes. A change to the scopes, the retention, or the screening is a change to this plan and triggers the re-test in Section 3.

**Other agents.** Any other agent that needs memory goes to the review board first, and this section then records its scopes and retention.

**How it is built.** The [memory register](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/memory.yaml) holds each agent's memory, the scopes, the write origins, the label, and the screen. The coding agent service's [memory module](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/memory.py) takes every scope key from the session, never from the request, so no entry is recalled outside the scope that wrote it. OPA decides each write under the [memory policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-agent/memory.rego), and a policy that does not answer refuses it. Each entry is sealed with HMAC-SHA256 over its label and text, using a Key Vault secret only the service's identity reads. The module runs LLM Guard's hidden character and pattern scanners itself, then the guard's injection classifier, and a guard that does not answer refuses the note. A nightly job deletes expired entries, since Azure AI Search keeps a document until it is deleted. Splunk alerts the Security Team on a write from processed content, an entry that fails its keyed hash, and a note the screen refuses (see the [memory check](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/check_memory.py)).

**When memory turns on.** Memory stays off until the review board closes its condition on the coding agent and the injection classifier's model passes the component catalog. The register's switch cannot turn on while either is open, and the module refuses every write and recall while it is off.

---

## Appendix: Reference Catalogs

**Approved Optimization Technique Catalog** *(AI-6.8.1, from Phase 3)*: Held in the [optimization register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/optimization.yaml), and published in Confluence beside the component catalog.

| ID | Technique | Use | Trade-offs and risks | Security implications |
|---|---|---|---|---|
| OPT-Q8 | Post-training static 8-bit quantization, with ONNX Runtime | Fitting cloud detection models to the aircraft's processors | Small accuracy loss, larger on rare classes and on the RF branch | Can change evasion robustness, so evasion is always re-tested |
| OPT-PRUNE | Structured channel pruning in PyTorch before export, or with the manufacturer's tools | Cutting latency where quantization is not enough | Accuracy loss grows with the share pruned, and faster on the smaller RF branch | Can weaken or expose a hidden backdoor, so poisoning results are re-checked |

Distillation is not approved. An unlisted technique needs the ISSO's and the review board's approval before use. The ML Team reviews the catalog at least each year, and again when the red team or published research reports a weakness in a listed technique. Changes reach the ML Team through Role-Based Specialized Training, and the model intake procedure links the catalog.

---

## Approval

**Reviewed By:** Marcus Oyelaran, ISSM, and the AI/ML Governance Review Board, on 2027-12-17.

**Approved By:** The Configuration Control Board, chaired by Ruth Castellanos, chief engineer, as recorded in CCB-2027-061. Dana Whitfield, program manager, approved the thresholds in Section 3 as System Owner.

**Circulated To:** the ML Team, the mission teams, the Data Team, the Platform Team, Fleet Operations, the Security Team, the privacy officer, the government AI test lead, and the program's airworthiness and systems-safety authority.

**Approval Date:** 2027-12-17.

**Distribution.** A live copy of the plan is CUI, and this copy is notional and unclassified. A live copy goes only to the list above and to the AO and the SCA on request, never outside the program.

**Modification rights.** The ML Team lead maintains the plan. The PMO ISSE alone edits Section 3, and mission teams propose changes to their use case rows. Every change after approval goes to the Configuration Control Board as a new version.

---

## Periodic Review and Revision

**Review Cadence:** Annually, as a floor. The first review falls in Phase 2.

**How a review is held.** *Traces to AI-10.1.3.* The ML Team lead reviews the whole plan as one package, with the ISSM and the review board. The review weighs every numbered section and records, for each, what was revised or why it still holds. Each event that meets a trigger below is logged with the version or review that answered it, so a trigger that changed nothing is still seen to have been weighed. The [review record](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/aisp-reviews.yaml) and its check fail a review more than a year after the last one.

**Revision Triggers:**
- A change to KESTREL's AI threat landscape, such as a new ATLAS technique the ranking places high
- A change to a threshold, an assurance level, or the T&E method
- A change to the component catalog or the optimization catalog
- A change to the foundation model, or the provider's terms for it
- A new use case that reaches the fleet, or an agent that needs memory
- A change to a governing requirement, such as a revision of the DoD tailoring guide
- A material finding from Model Card Review, Validation Report Review, or the Risk Acceptance and Approval Log showing this plan no longer matches model posture
- A product substitution recorded in the Security Implementation Plan, for any product this document names
