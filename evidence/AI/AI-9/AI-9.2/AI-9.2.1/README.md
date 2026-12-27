# AI-9.2.1: Input Data Distribution Drift Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-9.2](https://github.com/jessestarkey/Kestrel/issues/929) |
| Issue | [#930](https://github.com/jessestarkey/Kestrel/issues/930) |
| Performed by | ML Team |
| Approved by | Configuration Control Board, [CCB-2027-177](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

The [input drift register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/input-drift.yaml) watches the three first-party models and the four language model use cases. Structured inputs are compared per feature, such as altitude, sun elevation, sensor temperature, saturation, and emitter band. Imagery, signals, and text are compared in embedding space, as histograms of each principal component.

Each window is compared with the reference recorded with the serving version, stored as a referrer of its artifact by digest. The job keeps summaries rather than raw inputs, consistent with Inference-Time PII Handling, and excludes canary and test traffic. Expected seasons are declared in advance, each with its own reference.

The [drift decision](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/input_drift.py) computes the Jensen-Shannon distance, the method Evidently names jensenshannon, so a reported score means one thing. It refuses a reference from another version, a window with too few samples, and a declared season with no recorded reference. The input-drift job in the model monitoring template runs daily and fails on a finding. Monitoring starts with each model's first certified version.

Items to confirm on a live system:
- Evidently's handling of embedding drift in the pinned release, since the docs read list only tabular methods, so the job reduces embeddings to components itself.

## Artifacts

| Artifact | Kind |
|---|---|
| [The input drift register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/input-drift.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/check.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/test_check.py) | Real, in this repository |
| [The drift decision](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/input_drift.py) | Real, in this repository |
| [The model monitoring template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/model-monitoring.gitlab-ci.yml), input-drift job | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), input drift | Real, in this repository |
| The summarizer in the evidently-monitor image and each certified reference | Notional, at each first certification |

## How It Was Verified

- The test finds no drift in an unchanged window, a finding naming a shifted feature, and a finding when enough embedding components move. It compares a declared winter window with its own reference.
- The test refuses to decide on a reference from another version, a window counting canaries, too few samples, or a missing feature.
- Evidently's drift presets and method names were checked against its metric documentation.
