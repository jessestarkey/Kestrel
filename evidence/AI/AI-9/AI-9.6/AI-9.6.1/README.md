# AI-9.6.1: Model Registry Source Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-9.6](https://github.com/jessestarkey/Kestrel/issues/941) |
| Issue | [#942](https://github.com/jessestarkey/Kestrel/issues/942) |
| Performed by | ML Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-164](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-4 (partial) |

## What Was Done

Each day the runtime audit's `model-source` job resolves every predictor pod's loaded model, from the image ID the node reports for KServe's modelcar container. It accepts a model only from the model registry's local repository, by digest, and only a version the inventory registered for that environment.

A predictor with no modelcar container fetched its model through a URI no digest pins, so its source is unknown. Two further jobs check each hosted deployment against its pin and each spare's or aircraft's loaded edge model against the registered versions.

[The model source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/model-sources.yaml) records an explicit decision for caches, mirrors, storage-initializer URIs, and vendor endpoints. A new admission rule, kestrel-model-source, refuses a predictor pod whose model is not in the registry by digest, in every namespace Gatekeeper does not exempt. The runtime configuration baseline names it as setting RB-20.

Items to confirm on a live system:
- That the modelcar container's status reports the model artifact's digest as its image ID on the live clusters.
- The resource group of the hosted model account, and the export path of the edge loader records, set as schedule variables.

## Artifacts

| Artifact | Kind |
|---|---|
| [The model source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/model-sources.yaml) and [script](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/model_source.py) | Real, in this repository |
| [The admission rule](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/policies/templates/model-source.yaml) and its Gator cases | Real, in this repository |
| [The runtime audit template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/runtime-audit.gitlab-ci.yml), model source jobs | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), model source validation | Real, in this repository |

## How It Was Verified

- KServe's container names and label were checked against its constants.go and storage.go, and its modelcar documentation.
- The script test trusts a registered cloud model and rejects an unregistered digest, a cached public model, a missing modelcar, and a version served outside its environment.
- Gator confirms the rule admits a predictor from the registry and refuses one by tag, from a cache, or through a storage initializer.
