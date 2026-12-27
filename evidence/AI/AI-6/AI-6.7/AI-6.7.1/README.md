# AI-6.7.1: Model Registration in Authoritative Inventory

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-6.7](https://github.com/jessestarkey/Kestrel/issues/854) |
| Issue | [#855](https://github.com/jessestarkey/Kestrel/issues/855) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-164](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-8(1) (partial) |

## What Was Done

Certification to Field now registers each certified model version as its last step, and the gate passes only when registration succeeds. The `.register-model` job in the inventory registration template runs on the release runner, under the same Assets token the application release uses.

[register_model.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/register_model.py) refuses a model with no record, a proposed or retired record, or a record whose enrichment is incomplete. It appends one version entry with the registry digest, the training run, the lakeFS snapshots, and the signed definition. The entry also names the certified serving configuration with its digest, the environments, the use cases, the aircraft for an edge version, and the certification record.

A use case joins a version only when the certification shows it passed its own acceptance testing. The job then marks the model's manifest in Artifactory with its Assets key and certification, as the application release does.

Building the registration found that the model registry repository itself was never defined, although the training register pushes every model to it. The Artifactory root now builds `ml-models` as a local OCI repository, indexed by Xray, and the runtime registry list accepts it.

No model is certified yet, so every record's version list is empty. The record format and its check are in place for the first certification.

Items to confirm on a live system:
- That an Assets object attribute can hold the versions list as JSON text, and the attribute IDs, when the Model object type is built.

## Artifacts

| Artifact | Kind |
|---|---|
| [The model records](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/applications.yaml), with the version format in their header | Real, in this repository |
| [The registration script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/register_model.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_retraining.py) | Real, in this repository |
| [The registration job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/inventory-registration.gitlab-ci.yml), `.register-model` | Real, in this repository |
| [The model registry repository](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/repositories.yaml) and [its OpenTofu](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/main.tf) | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), model registration | Real, in this repository |
| The first registered version in Assets | Notional, at the first certification |

## How It Was Verified

- The test registers a complete edge certification and refuses 12 broken ones, including a model by tag, an unpassed use case, an edge version with no aircraft, and a repeated version.
- [check_models.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_models.py) applies the same rules to every stored version and confirms the job runs on the release runner.
- The Artifactory check and OpenTofu test confirm the new repository is built and indexed.
