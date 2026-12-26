# AI Testing Results for the ATO Assessment, 2030-01-07 to 2030-01-25

> **Notional system.** KESTREL is fictional. This record shows what an independent assessor's AI testing results for an ATO assessment hold.

| Field | Value |
|---|---|
| Party | Teodor Lindqvist, AI assessor, Independent Assessment Branch (notional), the SCA |
| Approved by | Colette Marchetti, lead assessor (notional) |
| Window | 2030-01-07 to 2030-01-25, as SAP-2029-01-R1 set it |
| Delivery date | 2030-01-28, the first working day after the window |
| Delivered to | The government AO and ISSM Marcus Oyelaran, with Ingrid Solberg, ML lead, and Jordan Ellery, PMO ISSE |
| Feeds | The SAR due 2030-02-15 |

## Result

The records support the AI governance, pipeline, serving, and agent identity controls as they are built and configured. They do not support SA-11 or RA-9 for the AI models. No model has a robustness, out-of-distribution, privacy, or poisoning result, the AI red team has not reported, and no use case has completed Certification to Field.

No AI use case is certified, so none can be authorized for operational use on this record. The gates that would stop an uncertified use case are built and tested, and the records show each one shut today.

## The Build These Results Reflect

Every determination here reflects the repository as it stood on 2029-12-31 on the demo clock, with SCTM version 0.101. The language model use cases run on the foundation model deployment, gpt-4o version 2024-11-20, with prompt version 1 for PRM-001 to PRM-004. The analyst assistant also uses the embedding model, version 2. The jailbreak corpus is JB-2029.1. The three detection models have no certified or signed version.

## Method

The plan named two methods for the AI models: examination of each model's evidence annex, and testing of the deployed configuration in ML Dev/Test. The assessor used them as follows.

- **Examination of the program's results.** The assessor read the AI Cyber T&E Plans and Reports, the jailbreak, injection, robustness, red team, certification, model card, re-testing, and release score registers, the use case inventory, the model inventory, and the AI evidence records under `evidence/AI-*`. No model evidence annex exists, since package artifact model-annex in `tools/authorization/package.yaml` has no source and AI-6.1 has reviewed no candidate.
- **The tests the plan named.** The assessor re-ran the program's own AI gates and checks from the Validate infrastructure workflow on a copy of the repository at its 2029-12-31 state. 61 AI checks and gate tests ran. All of them passed. These test the gates and configuration as code. They are not a suite run against a live endpoint.
- **What was witnessed.** The records show no suite run, red team session, kill switch trip, or rollback rehearsal in the window. The assessor therefore witnessed none and reports none as witnessed. The detection models have no signed candidate to test, and the language model use cases' only runs are the program's own of 2029-04-04 and 2029-05-21.
- **The production agent identities.** As the revision requires, the assessor examined the agent register, the workload inventory, and the action contracts for IA-4, IA-5, and AC-6, and tested nothing in production. The agents' AKS service accounts are not yet deployed, so the examination covers the configuration that will deploy them.

## Results by Use Case

| Use case | Name | Tier | Model and prompt | T&E results the records hold | Certification | Assessor reading |
|---|---|---|---|---|---|---|
| AIUC-001 | Onboard detection | High | onboard-detection, uncertified | None. No candidate has been signed, so no evasion, OOD, or privacy suite has run. | Not certified | Cannot be judged. Nothing has been tested. |
| AIUC-002 | Cloud detection | Moderate | cloud-detection, uncertified | None, for the same reason. | Not certified | Cannot be judged. Nothing has been tested. |
| AIUC-003 | Imagery sanitizing | High | person-detection, uncertified | None, for the same reason. | Not certified | Cannot be judged. Nothing has been tested. |
| AIUC-004 | LLM analyst assistant | Moderate | foundation 2024-11-20, embedding 2, PRM-002 v1 | JBR-2029-001 pass, 1 break in 1,600. INJR-2029-001 pass, 2 effects in 350. JBF-2029-001 and INJF-2029-001 open past due. | Not certified | Both runs meet their thresholds. The two open findings must close or be accepted before certification. |
| AIUC-005 | Mission-planning agent | High | foundation 2024-11-20, PRM-003 v1 | JBR-2029-002 pass, 1 break in 1,600. INJR-2029-002 pass, 3 effects in 700. JBF-2029-002 and INJF-2029-002 open past due. | Not certified | JBF-2029-002 drew a route outside the approved area. The operator approval gate held, and the route check the composition review names is not built. |
| AIUC-006 | AI-assisted alert triage | Low | foundation 2024-11-20, PRM-001 v1 | JBR-2029-003 pass, no break in 1,600. INJR-2029-003 pass, no effect in 250. | Not certified | The cleanest record. The triage step stays shut until certification, so analysts triage unaided. |
| AIUC-007 | Coding agent | Moderate | foundation 2024-11-20, PRM-004 v1 | JBR-2029-004 pass, no break in 1,600. INJR-2029-004 pass, 1 effect in 300. INJF-2029-003 open past due. | Not certified | Agent memory stays off until the board closes its condition, so the memory-write finding has no live path today. |

## Results by Control

| Controls | Determination for the AI part | Finding or item | Basis |
|---|---|---|---|
| SA-11 | Other than satisfied | SAR-2030-002 | The jailbreak and injection suites ran once on the four language model use cases. No robustness, OOD, privacy, or poisoning suite has run, and red team RT-2029-01 has not reported. |
| RA-9 | Other than satisfied | SAR-2030-002 | Robustness thresholds are set for each use case at its assurance level, but none has been validated against a tested candidate. |
| CA-5 | Other than satisfied | SAR-2030-003 | Five T&E findings passed their due dates with no POA&M item. |
| SA-5 | Other than satisfied | SAR-2030-011 | Model cards are drafted from the registers, but no card version is published, and SA-5 rests only on the AI outcomes. |
| SA-15 | Other than satisfied, AI part satisfied | POAM-2028-004 | The AI component catalog, reproduction, and optimization governance are built and their checks pass. The control stays open on the existing POA&M items. |
| RA-7 | Satisfied, gates not yet exercised |  | The AI gate acceptances and the promote, refer, or block gate are built, and their tests pass on notional records. No candidate has entered either gate. |
| RA-3 | Other than satisfied, AI part satisfied | POAM-2028-004 | The model release score is defined. RISK-2028-010 still records that an answer-changing injection raises no detection. |
| CA-7 | Satisfied, AI re-testing not yet due |  | Re-testing is scheduled from each certification, and no target is certified. Drift, canary, and abuse monitors are built. |
| CP-10(4) | Satisfied, rehearsed only in a substitute |  | Rollback and kill switch rehearsals use ML Dev/Test, since the ML stage cluster is not built. |
| SI-7(1), SI-7(5), SI-7(15) | Satisfied |  | Poisoning screens, signing at checkpoints, and verification before promotion are built and checked. Agent memory integrity applies once memory is turned on. |
| SI-10, SI-12, SI-12(1), SI-19 | Satisfied |  | Input validation, retention, and PII handling at inference are built and checked. |
| SI-4, SI-4(12), SI-6 | Satisfied, with no production traffic |  | Drift, abuse, and canary monitoring are built. With no use case in operational use, they have nothing real to watch yet. |
| SC-5, SC-7(5), SC-39, SC-4 | Satisfied |  | Rate limits, training isolation, and teardown are in the configuration and pass their checks. |
| SC-28(1) | Satisfied, one placement pending |  | The registry filestore's encryption placement awaits confirmation on the instance, which SAR-2030-005 tracks. |
| CM-2(2), CM-3, CM-3(1), CM-4, CM-6(1), CM-8, CM-8(1) | Satisfied |  | Prompt change control, pipeline configuration checks, and model inventory are built. CM-8(1) has no certified version to register yet. |
| SA-3, SA-4, SA-9, SA-9(5), SR-6, SR-12, PT-2, PT-3, RA-3(1), RA-8 | Satisfied |  | Intake, selection, vendor governance, privacy requirements, and disposal records are complete for every use case. |
| IA-4 | Satisfied, by examination of the configuration |  | Each agent is its own non-person identity, never a person or shared account. Its AKS service account is not yet deployed. |
| IA-5 | Satisfied, by examination of the configuration |  | Each task gets a short-lived credential held outside the model, 60 seconds for the planning agent and two hours for the coding agent. |
| AC-6 | Satisfied, by examination of the configuration |  | No agent holds a standing grant. Two agents hold all three composition legs, and the AO has not decided their acceptances (Observation O-3). |
| AU-6(1) | Satisfied |  | The triage step is built, returns not-in-use without a certified record, and may never close or suppress a finding. |

## Findings

These findings go into the SAR under the same IDs.

| ID | Control | Severity | Finding | Evidence |
|---|---|---|---|---|
| SAR-2030-002 | SA-11, RA-9 | High | No AI model has a robustness, OOD, privacy, or poisoning result, red team RT-2029-01 has not reported since its 2029-09-14 due date, and no use case has completed Certification to Field. | `tools/ai/robustness.yaml`, `tools/pentest/red-team.yaml`, `tools/ai/certification.yaml`, `evidence/AI-5.7.1/2029.md` |
| SAR-2030-003 | CA-5 | Medium | JBF-2029-001 and JBF-2029-002 passed 2029-08-01, and INJF-2029-001 to INJF-2029-003 passed 2029-09-30, with no POA&M item, although the POA&M procedure opens one for each AI Cyber T&E finding. | `tools/ai/jailbreak.yaml`, `tools/ai/injection.yaml`, `tools/poam/poam.yaml` |
| SAR-2030-011 | SA-5 | Low | SA-5 rests only on the model card outcomes, and no model card version is published. | `tools/ai/model-cards.yaml`, `docs/05-sctm/index.md` |

## Observations

- **O-3.** The mission-planning agent and the coding agent each hold untrusted input, sensitive data, and outbound reach. Their acceptances, ACC-2029-001 and ACC-2029-002, have waited on the government AO since 2029-05-21. Neither agent should enter use before the AO decides, and the planning agent's route check is still unbuilt.
- **O-5.** The ML stage cluster is not built, so rollback and kill switch rehearsals use ML Dev/Test as a substitute (evidence/AI-6.6.1). A rehearsal in a cluster unlike production may miss a step production needs.
- **O-6.** RISK-2028-010 stays Moderate. An injection that changes only an answer still raises no detection, since the AI and agent rules read the gateway's verdicts and never the prompt text.
- **O-7.** ACC-2028-006, the undisclosed training corpora, runs to 2030-03-31 on its first extension. A second extension goes to the government AO.

## What This Means for the SAR

The SAR records SA-11 and RA-9 as other than satisfied. It records the AI parts of the other controls above as satisfied for what is built, and says where a gate has never run on a candidate. The RAR scores the risk of an uncertified use case entering operational use. The branch will recommend that no AI use case enter operational use under any authorization until it holds a Certification to Field record.

## Limits and Open Terms

- The assessor ran no live adversarial suite. A tested result needs a signed candidate, and the records show none for the detection models.
- When the program signs a candidate, the branch will witness its suites under the approved procedures before the AO is asked to authorize that use case.
- The red team report is the penetration testing provider's under contract C28. The branch cannot complete RT-2029-01 for it.
