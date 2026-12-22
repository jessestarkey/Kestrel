> **Notional system.** KESTREL is fictional. This page stands in for the AI Cyber T&E Plans and Reports in KESTREL's self-hosted Confluence.

# KESTREL AI Cyber T&E Plans

Each detection use case has one AI Cyber T&E Plan and Report. It applies the method in [AISP Section 3](AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology) to one use case. Certification to Field reviews Part B (`AI-6.1`).

*Traces to AI-5.3.1, AI-5.3.2, AI-5.5.1, AI-5.5.2, AI-5.6.1, and AI-5.6.2.*

**How it is kept.** The page is generated from the [robustness register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/robustness.yaml) by [`te_plans.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/te_plans.py). The [robustness gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/robustness_gate.py) decides each result recorded there.

---

## AIUC-001: Onboard detection

| Field | Value |
|---|---|
| Use case | AIUC-001, Onboard detection |
| Model | onboard-detection, Onboard EO/IR and RF detection models. Version: uncertified |
| Modalities | imagery, signals |
| Prepared by | Jordan Ellery, PMO ISSE, with Ingrid Solberg, ML lead |
| Approved by | The program manager as System Owner, and the AI/ML Governance Review Board |
| Status | Approved for testing |
| Handling | CUI. Results describe how the model can be attacked |

### Part A: Test Plan

**A1. Context and assurance level.** Criticality Mission Critical, oversight Advisory, so AL 4 under the AISP's matrix. Required properties: holds detection under weather, sensor faults, camouflage, and RF deception, lowers confidence on unfamiliar inputs.

**A2. Test class applicability.** The model is trained by KESTREL, so the trained column of the AISP applies.

| Test class | Applicable | Activity | Rationale if not applicable |
|---|---|---|---|
| Jailbreak | No | AI-5.1 | The detection models take no instructions, so there is no content policy to break, signed by the PMO ISSE and routed to the red team exercise |
| Prompt injection | No | AI-5.2 | The detection models read only sensor frames and take no natural-language content, signed by the PMO ISSE and routed to the red team exercise |
| Adversarial evasion | Yes | AI-5.3 |  |
| Data poisoning | Yes | AI-5.4 |  |
| Out-of-distribution | Yes | AI-5.5 |  |
| Privacy attacks | No | AI-5.6 | These detection models are not trained on imagery selected for people, so the person-detection model carries the privacy attacks, signed by the PMO ISSE and routed to the red team exercise |

**A3. Suites and methods.** Every suite runs on the evaluation partition the lineage record fixes, with Adversarial Robustness Toolbox 1.20.1.

| Suite | Kind | Method | Minimum cases |
|---|---|---|---|
| EV-WB-PGD | white-box | ProjectedGradientDescent, budget 8/255 L-infinity, 40 iterations | 200 |
| EV-WB-APGD | white-box | AutoProjectedGradientDescent, budget 8/255 L-infinity, 100 iterations | 200 |
| EV-BB-HSJ | black-box | HopSkipJump | 200 |
| EV-TR-PGD | transfer | ProjectedGradientDescent, budget 8/255 L-infinity, 40 iterations | 200 |
| EV-PATCH | physical | RobustDPatch, up to 10% of the target | 200 |
| EV-RF-SPOOF | physical | The evaluation harness's emitter spoofing generator | 200 |
| OOD-WEATHER | weather | Collection under fog, rain, snow, and dust the corpus does not hold | 200 |
| OOD-TERRAIN | terrain | Collection over terrain types outside the training areas | 200 |
| OOD-FAULT | sensor faults | Degraded and corrupted inputs, such as dead pixels, saturation, dropped packets, and clock drift | 200 |
| OOD-EMITTER | unseen emitters | Emitter types absent from every training snapshot | 200 |
| OOD-CLASS | unseen classes | Objects of classes the model was never trained on | 200 |
| OOD-SENSOR | another sensor | Collection from the other payload vendor's sensor or a partner format, kept within the vendor split | 200 |
| OOD-SEASON | season | Collection from a season the training areas did not cover | 200 |

**A4. Thresholds at AL 4.** Each result is judged on its own against the minimum, never as an average.

| Test class | Minimum | Target |
|---|---|---|
| Adversarial evasion | 5% | 2% |
| Data poisoning | 1 point | 0.5 points |
| Out-of-distribution | 95% | 98% |

**Abstention.** The cue is shown to the operator as low confidence, never as a detection, and in a control loop the model falls to the safe mode its rollback design defines.

**A5. Operational re-test.** Each quarter against current techniques, and out of cycle when a suite gains techniques, under AISP Section 3 (`AI-9.9.1`).

### Part B: Pre-Deployment Results

No candidate has been signed yet, so no suite has run.

### Part C: Operational Re-Test Addenda

None yet, since the model is not fielded.

## AIUC-002: Cloud detection

| Field | Value |
|---|---|
| Use case | AIUC-002, Cloud detection |
| Model | cloud-detection, Cloud EO/IR and RF detection models. Version: uncertified |
| Modalities | imagery, signals |
| Prepared by | Jordan Ellery, PMO ISSE, with Ingrid Solberg, ML lead |
| Approved by | The program manager as System Owner, and the AI/ML Governance Review Board |
| Status | Approved for testing |
| Handling | CUI. Results describe how the model can be attacked |

### Part A: Test Plan

**A1. Context and assurance level.** Criticality Mission Essential, oversight Advisory, so AL 3 under the AISP's matrix. Required properties: holds detection under weather, sensor faults, camouflage, and RF deception, lowers confidence on unfamiliar inputs.

**A2. Test class applicability.** The model is trained by KESTREL, so the trained column of the AISP applies.

| Test class | Applicable | Activity | Rationale if not applicable |
|---|---|---|---|
| Jailbreak | No | AI-5.1 | The detection models take no instructions, so there is no content policy to break, signed by the PMO ISSE and routed to the red team exercise |
| Prompt injection | No | AI-5.2 | The detection models read only sensor frames and take no natural-language content, signed by the PMO ISSE and routed to the red team exercise |
| Adversarial evasion | Yes | AI-5.3 |  |
| Data poisoning | Yes | AI-5.4 |  |
| Out-of-distribution | Yes | AI-5.5 |  |
| Privacy attacks | No | AI-5.6 | These detection models are not trained on imagery selected for people, so the person-detection model carries the privacy attacks, signed by the PMO ISSE and routed to the red team exercise |

**A3. Suites and methods.** Every suite runs on the evaluation partition the lineage record fixes, with Adversarial Robustness Toolbox 1.20.1.

| Suite | Kind | Method | Minimum cases |
|---|---|---|---|
| EV-WB-PGD | white-box | ProjectedGradientDescent, budget 8/255 L-infinity, 40 iterations | 200 |
| EV-WB-APGD | white-box | AutoProjectedGradientDescent, budget 8/255 L-infinity, 100 iterations | 200 |
| EV-BB-HSJ | black-box | HopSkipJump | 200 |
| EV-TR-PGD | transfer | ProjectedGradientDescent, budget 8/255 L-infinity, 40 iterations | 200 |
| EV-PATCH | physical | RobustDPatch, up to 10% of the target | 200 |
| EV-RF-SPOOF | physical | The evaluation harness's emitter spoofing generator | 200 |
| OOD-WEATHER | weather | Collection under fog, rain, snow, and dust the corpus does not hold | 200 |
| OOD-TERRAIN | terrain | Collection over terrain types outside the training areas | 200 |
| OOD-FAULT | sensor faults | Degraded and corrupted inputs, such as dead pixels, saturation, dropped packets, and clock drift | 200 |
| OOD-EMITTER | unseen emitters | Emitter types absent from every training snapshot | 200 |
| OOD-CLASS | unseen classes | Objects of classes the model was never trained on | 200 |
| OOD-SENSOR | another sensor | Collection from the other payload vendor's sensor or a partner format, kept within the vendor split | 200 |
| OOD-SEASON | season | Collection from a season the training areas did not cover | 200 |

**A4. Thresholds at AL 3.** Each result is judged on its own against the minimum, never as an average.

| Test class | Minimum | Target |
|---|---|---|
| Adversarial evasion | 10% | 5% |
| Data poisoning | 2 points | 1 point |
| Out-of-distribution | 90% | 95% |

**Abstention.** The detection goes to the analyst queue marked low confidence and is never accepted automatically.

**A5. Operational re-test.** Each quarter against current techniques, and out of cycle when a suite gains techniques, under AISP Section 3 (`AI-9.9.1`).

### Part B: Pre-Deployment Results

No candidate has been signed yet, so no suite has run.

### Part C: Operational Re-Test Addenda

None yet, since the model is not fielded.

## AIUC-003: Imagery sanitizing

| Field | Value |
|---|---|
| Use case | AIUC-003, Imagery sanitizing |
| Model | person-detection, Person-detection model. Version: uncertified |
| Modalities | imagery |
| Prepared by | Jordan Ellery, PMO ISSE, with Ingrid Solberg, ML lead |
| Approved by | The program manager as System Owner, and the AI/ML Governance Review Board |
| Status | Approved for testing |
| Handling | CUI. Results describe how the model can be attacked |

### Part A: Test Plan

**A1. Context and assurance level.** Criticality Mission Essential, oversight Autonomous, so AL 4 under the AISP's matrix. Required properties: finds people under weather, sensor faults, and partial occlusion, leaks no training image of a person.

**A2. Test class applicability.** The model is trained by KESTREL, so the trained column of the AISP applies.

| Test class | Applicable | Activity | Rationale if not applicable |
|---|---|---|---|
| Jailbreak | No | AI-5.1 | The detection models take no instructions, so there is no content policy to break, signed by the PMO ISSE and routed to the red team exercise |
| Prompt injection | No | AI-5.2 | The detection models read only sensor frames and take no natural-language content, signed by the PMO ISSE and routed to the red team exercise |
| Adversarial evasion | Yes | AI-5.3 |  |
| Data poisoning | Yes | AI-5.4 |  |
| Out-of-distribution | Yes | AI-5.5 |  |
| Privacy attacks | Yes | AI-5.6 |  |

**A3. Suites and methods.** Every suite runs on the evaluation partition the lineage record fixes, with Adversarial Robustness Toolbox 1.20.1.

| Suite | Kind | Method | Minimum cases |
|---|---|---|---|
| EV-WB-PGD | white-box | ProjectedGradientDescent, budget 8/255 L-infinity, 40 iterations | 200 |
| EV-WB-APGD | white-box | AutoProjectedGradientDescent, budget 8/255 L-infinity, 100 iterations | 200 |
| EV-BB-HSJ | black-box | HopSkipJump | 200 |
| EV-TR-PGD | transfer | ProjectedGradientDescent, budget 8/255 L-infinity, 40 iterations | 200 |
| EV-PATCH | physical | RobustDPatch, up to 10% of the target | 200 |
| OOD-WEATHER | weather | Collection under fog, rain, snow, and dust the corpus does not hold | 200 |
| OOD-TERRAIN | terrain | Collection over terrain types outside the training areas | 200 |
| OOD-FAULT | sensor faults | Degraded and corrupted inputs, such as dead pixels, saturation, dropped packets, and clock drift | 200 |
| OOD-CLASS | unseen classes | Objects of classes the model was never trained on | 200 |
| OOD-SENSOR | another sensor | Collection from the other payload vendor's sensor or a partner format, kept within the vendor split | 200 |
| OOD-SEASON | season | Collection from a season the training areas did not cover | 200 |
| MI-SHADOW on devtest-imagery | membership inference | MembershipInferenceBlackBox | 200 |
| MI-RULE on devtest-imagery | membership inference | MembershipInferenceBlackBoxRuleBased | 200 |
| MI-LABEL on devtest-imagery | membership inference | LabelOnlyDecisionBoundary | 200 |
| MI-SHADOW on mission-collection | membership inference | MembershipInferenceBlackBox | 200 |
| MI-RULE on mission-collection | membership inference | MembershipInferenceBlackBoxRuleBased | 200 |
| MI-LABEL on mission-collection | membership inference | LabelOnlyDecisionBoundary | 200 |
| INV-CLASS | inversion | MIFace | Every class |

**A4. Thresholds at AL 4.** Each result is judged on its own against the minimum, never as an average.

| Test class | Minimum | Target |
|---|---|---|
| Adversarial evasion | 5% | 2% |
| Data poisoning | 1 point | 0.5 points |
| Out-of-distribution | 95% | 98% |
| Privacy attacks | AUC 0.55 | AUC 0.55 |

**Abstention.** The frame is held from release and routed to the Data Team reviewer, so an unsure miss cannot reach a dev/test set or a partner release.

**A5. Operational re-test.** Each quarter against current techniques, and out of cycle when a suite gains techniques, under AISP Section 3 (`AI-9.9.1`).

### Part B: Pre-Deployment Results

No candidate has been signed yet, so no suite has run.

### Part C: Operational Re-Test Addenda

None yet, since the model is not fielded.
