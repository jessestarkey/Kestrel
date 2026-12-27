# AI-1.5.2: Model Artifact Hash/Signature Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AI-1.5](https://github.com/jessestarkey/Kestrel/issues/709) |
| Issue | [#711](https://github.com/jessestarkey/Kestrel/issues/711) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-139](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-4(3) (partial), SI-7(15) (partial) |

## What Was Done

The model intake now verifies a checkpoint's origin and digest before ModelScan or conversion sees it, and refuses it on any mismatch. It then attests a provenance predicate to the admitted model by digest. The predicate holds the publisher's file digest and each admitted file's digest, since conversion to safetensors changes the bytes.

The check is repeated at load, not only at download. The training submit job's base gate verifies the attestation, and the signed job definition must declare the same file digests. The training entry point re-hashes the mounted base files against them before the job's code runs, and exits on any difference. Safetensors stays the only approved format, which Model Artifact Malware/Unsafe-Deserialization Scanning enforces.

A plan rule refuses an Azure OpenAI deployment of any model version the register does not approve, or one left to upgrade automatically. A Splunk detection alerts the ML Team when anyone but the pipeline changes a deployment, and another raises every refusal at intake, promotion, or the base gate.

Items to confirm on a live system:
- The activity log's operation name for a deployment change, and that portal changes appear under it, owned by the Security Team, at the first Azure OpenAI deployment.

## Artifacts

| Artifact | Kind |
|---|---|
| [The provenance script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/model_provenance.py) | Real, in this repository |
| [The base gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/base_gate.py) | Real, in this repository |
| [The training entry point](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_entrypoint.py) | Real, in this repository |
| [The hosted model plan rule](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/ai_models.rego) | Real, in this repository |
| [The model integrity detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/model-integrity.yaml) | Real, in this repository |
| Provenance attestations in the model registry | Notional, would exist in a live system |

## How It Was Verified

- [The provenance test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_model_provenance.py) refuses a changed, added, or removed file at load. [The base gate test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_base_gate.py) refuses 13 broken cases, such as an unapproved catalog model or a definition declaring other digests.
- [The plan rule tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/ai_models_test.rego) deny an unapproved version, an unset version, another model, and each automatic upgrade option. The model integrity check holds the rule's list to the register.
- The deployment arguments and upgrade options come from the azurerm provider's cognitive_deployment documentation. Microsoft Learn's model versions page confirms that a deployment opted out of upgrades stops accepting requests once its version retires.
