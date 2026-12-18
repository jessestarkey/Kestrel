# AI-4.1.1: Ephemeral, Containerized Training Runner Provisioning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-24, on the demo clock |
| Story | [AI-4.1](https://github.com/jessestarkey/Kestrel/issues/752) |
| Issue | [#753](https://github.com/jessestarkey/Kestrel/issues/753) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-132](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-3(1) (partial), SC-39 (partial) |

## What Was Done

Every training job runs in fresh containers on whole nodes of the training cluster, gpu-training. [The training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) names the cluster and the approved image repository. It also holds the rule that a run takes whole nodes rather than a share of a device.

The job gate now refuses a job that targets any other compute, names its image by tag or from another repository, or does not tell the entry point its image digest. A device the hardware cannot partition is assigned to one run for its duration, so no isolation is claimed that the platform does not provide.

Runs start quickly without a standing node, since the image layers are cached in Artifactory's remote and snapshots are mounted read-only rather than copied. The cluster scales to zero within two minutes of its last job, and plan rule `TR-10` refuses a cluster that keeps a node.

No GPU cluster exists yet, since provider item gpu-quota is still open, so nothing here has run on a real node.

Items to confirm on a live system:
- Azure Machine Learning runs one job per node on the training cluster, so concurrent runs never share a node. Owned by the ML Team, with the Platform Team, by 2028-12-31, or within 30 days of the first cluster if gpu-quota closes later.
- The approved training image starts a job within the time the ML Team accepts, with the image cache and read-only mounts, owned by the ML Team, by the same date.

## Artifacts

| Artifact | Kind |
|---|---|
| The environments section of [the training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) | Real, in this repository |
| [The job gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_job_gate.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_training_job_gate.py) | Real, in this repository |
| [`training.rego`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/training.rego) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/training_test.rego) | Real, in this repository |
| The training cluster and its runs | Notional, would exist in a live system |

## How It Was Verified

- The job gate test passes 36 cases, including another compute target, an image by tag, an image from another repository, and a digest the entry point is not told.
- The OPA tests pass, including a cluster that keeps a node or scales down after 30 minutes or an hour.
- [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) confirm the register's scale-down ceiling matches `TR-10` and its images are Artifactory repositories.
