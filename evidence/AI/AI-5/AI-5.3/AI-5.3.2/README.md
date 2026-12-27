# AI-5.3.2: Robustness Threshold Validation Against Acceptance Criteria

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-5.3](https://github.com/jessestarkey/Kestrel/issues/816) |
| Issue | [#818](https://github.com/jessestarkey/Kestrel/issues/818) |
| Performed by | ML Team, with the PMO ISSE |
| Approved by | Configuration Control Board, [CCB-2027-163](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-9 (partial), SA-15(1) (partial) |

## What Was Done

The robustness gate decides each candidate's results against the thresholds for the model's assurance level, taken from Robustness Requirements Definition's baseline. It judges every attack, condition, and data category on its own, never as an average, so a weak white-box result cannot hide behind strong black-box ones.

Missing coverage and a suite below its minimum size count as shortfalls. A shortfall fails the candidate to Certification to Field. It passes only with a granted, unexpired risk acceptance or a criterion change the AI/ML Governance Review Board approved, and the report itself is never adjusted.

The register keeps each decision, and its check reruns the gate on every recorded result, so a record cannot claim a different decision. No result is recorded yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The robustness gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/robustness_gate.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_robustness_gate.py) | Real, in this repository |
| [The robustness register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/robustness.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_robustness.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_robustness.py) | Real, in this repository |
| The robustness job in [the training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| [AISP Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology) | Real, in this repository |

## How It Was Verified

- The gate's test builds complete passing results for each trained model from the register, then shows a missing class, an attack not run, an undersized suite, and a white-box result above the minimum each fail.
- It shows an approved criterion change disposes a shortfall, while an unknown decision does not.
