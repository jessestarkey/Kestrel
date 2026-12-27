# AI-4.14.2: Automated Training Artifact Signing and Verification Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-24, on the demo clock |
| Story | [AI-4.14](https://github.com/jessestarkey/Kestrel/issues/791) |
| Issue | [#793](https://github.com/jessestarkey/Kestrel/issues/793) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-132](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-14 (partial), SI-7(15) (partial) |

## What Was Done

The training template's sign job is the pipeline's last step. It admits the run's output through the model intake, pushes it to the model registry by digest, and signs it with the dev/test key through Key Vault.

The signature's annotations bind the run ID, the definition digest, the environment hash, and the snapshots, so verification shows which run, corpus, and environment produced the weights. The job verifies its own signature before it ends.

The AI-BOM job and every serving deployment verify the signature against the run they name, and refuse an unsigned or unrecognized artifact.

Items to confirm on a live system:
- The first trained model's signature and annotations verify from the registry, owned by the ML Team, at the first training run.

## Artifacts

| Artifact | Kind |
|---|---|
| [The training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml), its sign and AI-BOM jobs | Real, in this repository |
| [The serving entrance template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/model-admission.gitlab-ci.yml) | Real, in this repository |
| Signed models in the registry | Notional, would exist in a live system |

## How It Was Verified

- The training check's test rejects an annotation the sign job does not bind.
- Cosign's annotation flags were checked against Sigstore's documentation: verification with `-a` requires every named annotation to match.
