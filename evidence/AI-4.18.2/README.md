# AI-4.18.2: Unauthorized/Anomalous Hyperparameter Change Alerting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-4.18](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team, with the PMO ISSE |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6(2) (partial) |

## What Was Done

A run that moves sampling weights, class balancing, or augmentation outside its bounds halts before training starts. Only a merged baseline changes those bounds, so no change request excuses a halt.

After the run, the hyperparameter-diff job decides again with the job's real tags. Any deviation no change request covers fails the job, and Splunk alerts the ML Team and the PMO ISSE. From Phase 3, a certified model's envelope narrows the bounds.

## Artifacts

| Artifact | Kind |
|---|---|
| [The hyperparameter script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/hyperparameters.py) | Real, in this repository |
| [The training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| [The training config detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/training-config.yaml) | Real, in this repository |

## How It Was Verified

- [The hyperparameter test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_hyperparameters.py) shows each change alerts, a halt name out of bounds halts even with a request, and the entry point exits 74 before the command runs.
- [The training check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) requires the halt names, the alert recipients, and a kept job, and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) rejects each broken copy.
