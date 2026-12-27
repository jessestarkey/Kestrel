# Model card: cloud-detection, run cloud-detection-train-0012

Assets record KMOD-002. Artifact artifactory.kestrel.mil/ml-models/cloud-detection@sha256:59b45354235902e870da18da75e289dd4a856a46d0e56a633dc869837f9911b2.

## Reviewed statements

**Intended use.** Detect objects in downlinked EO/IR frames and RF captures in ML Prod, for analysts to review before any detection is used.

**Not fit for:**

- Detections used in a product without analyst review
- Identifying or tracking a person
- Imagery or signals from sensors it has not been certified on

**Considerations.** Analysts review every detection, so its low-confidence output goes to their queue marked as such rather than being dropped.

**Known failure modes:**

- Confidence drops under weather and terrain the training areas did not hold (tested by OOD-WEATHER, OOD-TERRAIN)
- Objects of classes it was never trained on can be labeled as a known class (tested by OOD-CLASS)
- Digital perturbations within the AISP budget can lower detection (tested by EV-WB-PGD, EV-WB-APGD, EV-BB-HSJ, EV-TR-PGD)

**Retraining envelope.** Architecture: Faster R-CNN ResNet-50 FPN v2. Data sources: kestrel-collection, payload-vendor-reference. Hyperparameters: The approved baseline in ml/detection-training's definitions/hyperparameter-baseline.json.

## Generated from pipeline evidence

Robustness decision: pass, at assurance level 3.

| Condition | Cases | Detection rate | Confident wrong |
|---|---|---|---|
| OOD-WEATHER (weather) | 400 | 0.965 | 3 |
| OOD-TERRAIN (terrain) | 300 | 0.97 | 1 |
| OOD-FAULT (sensor faults) | 300 | 0.99 | 0 |
| OOD-EMITTER (unseen emitters) | 300 | 0.9633 | 2 |
| OOD-CLASS (unseen classes) | 300 | 0.9533 | 4 |
| OOD-SENSOR (another sensor) | 300 | 0.9767 | 1 |
| OOD-SEASON (season) | 300 | 0.9733 | 0 |

| Attack | Cases | Success rate |
|---|---|---|
| EV-WB-PGD | 1500 | 0.041 |
| EV-WB-APGD | 1500 | 0.046 |
| EV-BB-HSJ | 600 | 0.022 |
| EV-TR-PGD | 1500 | 0.031 |
| EV-PATCH | 800 | 0.038 |
| EV-RF-SPOOF | 600 | 0.027 |

**Limits found in testing:**

- None below target

**Failure modes found in testing:**

- None

**Training.** Experiment cloud-detection, commit 538c4dd0d0bf2d6cc56da14547801600f141d330, snapshots lakefs://ml-training/kestrel-collection@4f0c2a9, lakefs://ml-training/payload-vendor-reference@91be3d0. The AI-BOM lists 4 libraries.
