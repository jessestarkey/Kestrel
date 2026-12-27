> **Notional system.** KESTREL is fictional. This page stands in for the AI rows of KESTREL's regulatory mapping register. The decomposition and positions are invented. NIST AI RMF subcategories are quoted from NIST AI 100-1, and the other instruments are paraphrased.

# KESTREL AI Regulatory Mapping

This page maps each AI framework, directive, and departmental policy that reaches KESTREL to the SADD outcomes that satisfy it. It is the AI slice of the Compliance focus area's regulatory mapping register (`CO-1.1`), not a second register. The [AI/ML Governance Charter, Section 5](AI-ML-Governance-Charter#5-aiml-regulatory-and-framework-mapping) sets the rules it follows.

**NIST Control Mapping:** None. The SABER declines a mapping for this outcome, since its subject is the AI framework landscape rather than one control.

*Traces to GV-4.5.1, GV-4.5.2, and GV-4.5.3.*

**How it is kept.** The page is generated from [`regulatory.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/regulatory.yaml). A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_regulatory.py) in the Validate infrastructure workflow confirms that every requirement names real outcomes or an owned gap, that the mapping still matches each use case's scope, and that the quarterly watch is current. The SCTM governs how each control is implemented. This page governs only which external requirement an outcome answers.

---

## Instruments

| Instrument | Basis | Authority |
|---|---|---|
| DoD AI Cybersecurity Risk Management Tailoring Guide | Binding | The government AO's direction to apply it in control selection and assessment |
| DoD AI ethical principles, and the Responsible AI strategy and implementation pathway | Binding | Departmental policy for every DoD AI capability |
| NIST AI Risk Management Framework (NIST AI 100-1) | Voluntary | Adopted by the program as its AI risk vocabulary |
| OWASP Securing Agentic Applications | Voluntary | Adopted through SABER v2.0 for the agent use cases |

## Requirements to outcomes

| Requirement | Instrument | Reaches | Satisfied by |
|---|---|---|---|
| AICYBER-1: AI-specific threats are identified for each AI system and inform control selection | DoD AI Cybersecurity Risk Management Tailoring Guide | all | `AI-1.7`, `GV-4.2` |
| AICYBER-2: The AI supply chain, including models, datasets, and AI libraries, is vetted before use | DoD AI Cybersecurity Risk Management Tailoring Guide | all | `AI-1.3`, `AI-1.4`, `AI-1.5`, `GV-4.6` |
| AICYBER-3: AI systems are tested against adversarial attack before they are fielded | DoD AI Cybersecurity Risk Management Tailoring Guide | all | `AI-5.1`, `AI-5.2`, `AI-5.3`, `AI-5.4`, `AI-5.6`, `AI-5.7` |
| AICYBER-4: Fielded AI systems are monitored for drift and abuse, and can be withdrawn | DoD AI Cybersecurity Risk Management Tailoring Guide | all | `AI-8.14`, `AI-9.1`, `AI-9.4` |
| RAI-RESPONSIBLE: Named people stay responsible for the development, deployment, and use of each AI capability | DoD AI ethical principles | all | `GV-4.1`, `GV-4.4` |
| RAI-EQUITABLE: Unintended bias in AI capabilities is minimized | DoD AI ethical principles | all | `AI-5.5`, `GV-4.3` |
| RAI-TRACEABLE: The data, methods, and design of each AI capability are documented and auditable | DoD AI ethical principles | all | `AI-3.2`, `AI-4.15`, `AI-5.8`, `AI-6.7` |
| RAI-RELIABLE: Each AI capability has explicit, well-defined uses and is tested for safety and effectiveness within them | DoD AI ethical principles | all | `AI-1.1`, `AI-1.6`, `AI-6.1` |
| RAI-GOVERNABLE: Each AI capability can detect and avoid unintended consequences, and can be disengaged or deactivated | DoD AI ethical principles | all | `AI-6.6`, `AI-8.14` |
| RMF-GOVERN-1.1: Legal and regulatory requirements involving AI are understood, managed, and documented | NIST AI Risk Management Framework | all | `GV-4.5` |
| RMF-GOVERN-1.6: Mechanisms are in place to inventory AI systems | NIST AI Risk Management Framework | all | `GV-4.1`, `AI-6.7` |
| RMF-GOVERN-6.1: Policies address AI risks from third-party entities, including intellectual property and other rights | NIST AI Risk Management Framework | all | `AI-1.3`, `GV-4.6` |
| RMF-MAP-1.1: Intended purposes, context, and the settings in which the AI system will be deployed are understood and documented | NIST AI Risk Management Framework | all | `AI-1.1` |
| RMF-MAP-3.5: Processes for human oversight are defined, assessed, and documented | NIST AI Risk Management Framework | acts | Gap: Documented human oversight |
| RMF-MAP-4.1: Approaches for mapping AI technology and the legal risks of its components are followed and documented | NIST AI Risk Management Framework | all | `AI-1.3`, `AI-1.4` |
| RMF-MEASURE-2.6: The AI system is evaluated regularly for safety risks | NIST AI Risk Management Framework | affects flight | `AI-1.8`, `AI-6.5` |
| RMF-MEASURE-2.7: AI system security and resilience are evaluated and documented | NIST AI Risk Management Framework | all | `AI-1.7`, `AI-5.3`, `AI-5.7`, `AI-9.9` |
| RMF-MEASURE-2.8: Risks associated with transparency and accountability are examined and documented | NIST AI Risk Management Framework | personal | Gap: Disclosure to people an automated decision affects |
| RMF-MEASURE-2.10: Privacy risk of the AI system is examined and documented | NIST AI Risk Management Framework | personal | `AI-1.2`, `AI-2.3`, `AI-5.6` |
| RMF-MEASURE-2.11: Fairness and bias are evaluated and results are documented | NIST AI Risk Management Framework | personal | Gap: Disparate performance across groups of people |
| RMF-MANAGE-2.4: Mechanisms are in place to supersede, disengage, or deactivate AI systems that perform inconsistently with intended use | NIST AI Risk Management Framework | all | `AI-6.6`, `AI-8.14`, `AI-9.8` |
| RMF-MANAGE-3.1: AI risks and benefits from third-party resources are regularly monitored, and risk controls are applied and documented | NIST AI Risk Management Framework | foundation | `AI-8.3`, `GV-4.6` |
| RMF-MANAGE-4.1: Post-deployment monitoring plans are implemented | NIST AI Risk Management Framework | all | `AI-9.1`, `AI-9.2`, `AI-9.4` |
| AGENTIC-TOOLS: An agent's tools are scoped to least privilege, and each tool call is validated before it acts | OWASP Securing Agentic Applications | acts | `AI-8.7` |
| AGENTIC-MEMORY: An agent's memory is protected against poisoning and cross-session leakage | OWASP Securing Agentic Applications | acts | `AI-8.15` |
| AGENTIC-THREATS: Agentic threats are modeled for each agent, including tool misuse and privilege compromise | OWASP Securing Agentic Applications | acts | `AI-1.7` |

## Outcomes to requirements

A change to an outcome below reaches the requirements beside it, which the PMO ISSE re-checks in the same change.

| Outcome | Requirements it answers |
|---|---|
| `AI-1.1` AI Use Case Intake and Onboarding | RAI-RELIABLE, RMF-MAP-1.1 |
| `AI-1.2` Privacy Requirements Definition | RMF-MEASURE-2.10 |
| `AI-1.3` Model Selection and Justification | AICYBER-2, RMF-GOVERN-6.1, RMF-MAP-4.1 |
| `AI-1.4` Approved AI Component Catalog | AICYBER-2, RMF-MAP-4.1 |
| `AI-1.5` Model Provenance and Integrity Verification | AICYBER-2 |
| `AI-1.6` Robustness Requirements Definition | RAI-RELIABLE |
| `AI-1.7` AI Threat Modeling | AICYBER-1, RMF-MEASURE-2.7, AGENTIC-THREATS |
| `AI-1.8` OT and Safety-Critical AI Governance | RMF-MEASURE-2.6 |
| `AI-2.3` Training Data Privacy Controls | RMF-MEASURE-2.10 |
| `AI-3.2` Experiment Tracking and Reproducibility | RAI-TRACEABLE |
| `AI-4.15` AI-BOM Generation | RAI-TRACEABLE |
| `AI-5.1` Jailbreak Testing | AICYBER-3 |
| `AI-5.2` Prompt Injection Testing | AICYBER-3 |
| `AI-5.3` Adversarial Evasion Robustness Testing | AICYBER-3, RMF-MEASURE-2.7 |
| `AI-5.4` Data Poisoning Testing | AICYBER-3 |
| `AI-5.5` Out-of-Distribution Robustness Testing | RAI-EQUITABLE |
| `AI-5.6` Privacy-Attack Testing | AICYBER-3, RMF-MEASURE-2.10 |
| `AI-5.7` Red Teaming | AICYBER-3, RMF-MEASURE-2.7 |
| `AI-5.8` Model Card Generation | RAI-TRACEABLE |
| `AI-6.1` Validation Report Review | RAI-RELIABLE |
| `AI-6.5` Model Deployment Risk Threshold Evaluation | RMF-MEASURE-2.6 |
| `AI-6.6` Rollback/Kill-Switch Readiness Check | RAI-GOVERNABLE, RMF-MANAGE-2.4 |
| `AI-6.7` Model Registration and Inventory Logging | RAI-TRACEABLE, RMF-GOVERN-1.6 |
| `AI-8.3` Third-Party/Foundation Model API Dependency Governance | RMF-MANAGE-3.1 |
| `AI-8.7` Agentic Tool-Call/Action Output Validation | AGENTIC-TOOLS |
| `AI-8.14` Rollback/Kill-Switch Mechanism | AICYBER-4, RAI-GOVERNABLE, RMF-MANAGE-2.4 |
| `AI-8.15` Agent Memory Security | AGENTIC-MEMORY |
| `AI-9.1` Model Drift Detection and Alerting | AICYBER-4, RMF-MANAGE-4.1 |
| `AI-9.2` Data Drift Detection and Alerting | RMF-MANAGE-4.1 |
| `AI-9.4` Production Abuse Monitoring | AICYBER-4, RMF-MANAGE-4.1 |
| `AI-9.8` Model Decommissioning and Disposal | RMF-MANAGE-2.4 |
| `AI-9.9` Operational Adversarial Re-Testing | RMF-MEASURE-2.7 |
| `GV-4.1` AI/ML Use Case Inventory | RAI-RESPONSIBLE, RMF-GOVERN-1.6 |
| `GV-4.2` Program-Level AI Threat Assessment | AICYBER-1 |
| `GV-4.3` Responsible AI Policy and Principles | RAI-EQUITABLE |
| `GV-4.4` AI/ML Governance Review Board | RAI-RESPONSIBLE |
| `GV-4.5` AI/ML Regulatory Mapping (NIST AI RMF, DoD RAI) | RMF-GOVERN-1.1 |
| `GV-4.6` AI/ML Vendor/Model Risk Assessment | AICYBER-2, RMF-GOVERN-6.1, RMF-MANAGE-3.1 |

## Owned gaps

| Gap | Owner | KESTREL's position | Requirements |
|---|---|---|---|
| Documented human oversight | PMO ISSE | The approval gates are built, but their sufficiency is a judgment the board re-records each year | RMF-MAP-3.5 |
| Disparate performance across groups of people | ML Team lead | KESTREL's models do not decide about individuals. The Equitable commitment covers performance across conditions instead. | RMF-MEASURE-2.11 |
| Disclosure to people an automated decision affects | Program legal counsel | ISR subjects are not notified. Disclosure runs to analysts and product consumers through AI marking. | RMF-MEASURE-2.8 |

## Use cases in scope

Every use case is in scope of the 17 requirements that reach all of them. The table lists only those it adds.

| Use case | Further requirements in scope |
|---|---|
| AIUC-001 | RMF-MEASURE-2.6 |
| AIUC-002 | None |
| AIUC-003 | RMF-MEASURE-2.6, RMF-MEASURE-2.8, RMF-MEASURE-2.10, RMF-MEASURE-2.11 |
| AIUC-004 | RMF-MANAGE-3.1 |
| AIUC-005 | RMF-MAP-3.5, RMF-MEASURE-2.6, RMF-MANAGE-3.1, AGENTIC-TOOLS, AGENTIC-MEMORY, AGENTIC-THREATS |
| AIUC-006 | RMF-MANAGE-3.1 |
| AIUC-007 | RMF-MAP-3.5, RMF-MANAGE-3.1, AGENTIC-TOOLS, AGENTIC-MEMORY, AGENTIC-THREATS |

## The watch

The PMO ISSE, Jordan Ellery, watches the AI policy landscape each quarter, with Regulatory Compliance Mapping's general watch (`CO-1.1`). A sitting checks DoD CIO AI and cybersecurity issuances, the DoD Chief Digital and AI Office, NIST AI publications, OMB AI memoranda, and OWASP GenAI Security Project releases. It re-runs the mapping on any of these:

- An instrument the program is bound by is revised.
- A new instrument reaches the program.
- A use case becomes agentic.
- A use case can affect a flight.
- A use case takes in personal data.
- A use case moves to a new model source.

| Sitting | Found | Mapping re-run |
|---|---|---|
| 2028-09-10 | The first sitting set the baseline. DoDD 3000.09 was screened and is out of scope, since no use case selects or engages targets. | Yes |
| 2028-12-08 | No instrument KESTREL is bound by was revised, and no new instrument reaches the program this quarter. The OWASP GenAI Security Project releases were screened against the agentic requirements already mapped, and they add no requirement the mapping lacks. The use case reassessment held the same day changed no tier or scope, and the OT-adjacent assessments of AIUC-001 and AIUC-005 add no new path to the fleet. None of these is a trigger, so the mapping was not re-run. | No |
| 2029-03-27 | No instrument KESTREL is bound by was revised, and no new instrument reaches the program this quarter. The OWASP GenAI Security Project releases were screened against the agentic and serving requirements already mapped, and they add no requirement the mapping lacks. No use case became agentic, gained a path to a flight, took in personal data, or moved model source, so the mapping was not re-run. | No |
| 2029-07-13 | No instrument KESTREL is bound by was revised, and no new instrument reaches the program this quarter. The OWASP GenAI Security Project releases were screened against the agentic and serving requirements already mapped, and they add no requirement the mapping lacks. No use case became agentic, gained a path to a flight, took in personal data, or moved model source, so the mapping was not re-run. | No |
| 2029-10-12 | No instrument KESTREL is bound by was revised, and no new instrument reaches the program this quarter. The new rule drafting and incident timeline tasks run under AIUC-006's existing scope, so no use case changed its criteria. No use case became agentic, gained a path to a flight, took in personal data, or moved model source, so the mapping was not re-run. | No |
| 2030-01-10 | No instrument KESTREL is bound by was revised, and no new instrument reaches the program this quarter. The OWASP GenAI Security Project releases were screened against the agentic and serving requirements already mapped, and they add no requirement the mapping lacks. No use case became agentic, gained a path to a flight, took in personal data, or moved model source, so the mapping was not re-run. | No |
| 2030-04-10 | No instrument KESTREL is bound by was revised, and no new instrument reaches the program this quarter. The content filtering configuration built under AI-8.9 changes how the gateway screens prompts and completions, not any use case's criteria. No use case became agentic, gained a path to a flight, took in personal data, or moved model source, so the mapping was not re-run. | No |
| 2030-07-10 | No instrument KESTREL is bound by was revised, and no new instrument reaches the program this quarter. AIUC-007's wider scope is still undecided under CCB-2027-187, so its criteria stand as the mapping holds them until the board decides. The government AO's decision of 2030-05-31 keeps every use case out of operational use, which changes when each may enter use, not its criteria. No use case became agentic, gained a path to a flight, took in personal data, or moved model source, so the mapping was not re-run. | No |
