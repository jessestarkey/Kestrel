# AI-7.3.1: Isolated Evaluation Environment Provisioning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-7.3](https://github.com/jessestarkey/Kestrel/issues/869) |
| Issue | [#870](https://github.com/jessestarkey/Kestrel/issues/870) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-164](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-3(1) (partial), SC-39 (partial) |

## What Was Done

Candidates are evaluated on their own compute cluster, gpu-evaluation, in the training subnet, which reaches no production spoke beyond the shared services (AI-4.3.1). The cluster reuses the training runner machinery: whole nodes, the training image by digest, and the kestrel-train entry point, which refuses a used node and wipes scratch storage at the end. It scales to zero within two minutes of its last job.

[The evaluation gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/evaluation_gate.py) applies the training job gate with the evaluation values, so a job on any other cluster or image is refused. It also refuses a job that mounts a training snapshot, writes a model, or names its candidate other than by digest.

The cluster runs as its own identity, ml-evaluation, entered in the workload register.

Items to confirm on a live system:
- That the evaluation cluster is created with the training cluster under provider item gpu-quota, with the plan rules TR-01 to TR-10 applied to it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The retraining register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/retraining.yaml), evaluation | Real, in this repository |
| [The evaluation gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/evaluation_gate.py) and `.evaluate` in [the retraining template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/retraining.gitlab-ci.yml) | Real, in this repository |
| [The workload register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), ml-evaluation | Real, in this repository |
| [AISP Section 6](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#6-training-infrastructure-configuration), evaluation environment | Real, in this repository |
| The gpu-evaluation cluster | Notional, until the GPU quota arrives |

## How It Was Verified

- The check confirms its own cluster and identity, training images only, the training subnet, scale to zero, whole nodes, and the training entry point.
- The script test passes a sound evaluation job and refuses one on the training cluster, one reading a training snapshot, one writing a model, and one naming its candidate by tag.
