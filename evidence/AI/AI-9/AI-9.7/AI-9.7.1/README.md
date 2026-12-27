# AI-9.7.1: Stale/Orphaned Model Version Detection and Cleanup

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-9.7](https://github.com/jessestarkey/Kestrel/issues/944) |
| Issue | [#945](https://github.com/jessestarkey/Kestrel/issues/945) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-177](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-8(2) (partial), SI-12 (partial) |

## What Was Done

The model registry now has retention rules beside the image rules in the Artifactory register. A version is kept while a serving platform reports it loaded, it is a rollback target, an evaluation is open on it, or it is an IL6 baseline. Reachability comes from what the runtime audit's model source jobs found loaded, never from a deployment file.

Any other version older than its family's 180-day window is deleted on the first of each month by the model-registry-hygiene job, through [model_hygiene.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/model_hygiene.py). It goes with Cosign's signature, attestation, and SBOM tags for its digest, which carry its signature, AI-BOM, evaluation report, and model card.

Each removed version's lineage record is marked removed rather than dropped. A certified version's card, AI-BOM, and certification record stay in its certification evidence, as AISP Section 8 requires. A family with no retention window is never cleaned until one is set.

Items to confirm on a live system:
- That the AQL query returns the kestrel.evaluation and kestrel.il6-baseline properties on ml-models manifests.
- How the job reads the latest model source job artifacts for loaded.json.

## Artifacts

| Artifact | Kind |
|---|---|
| [The model retention rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/repositories.yaml) | Real, in this repository |
| [model_hygiene.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/model_hygiene.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/test_model_hygiene.py) | Real, in this repository |
| [The registry hygiene template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/registry-hygiene.gitlab-ci.yml), model-registry-hygiene job | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), model registry hygiene | Real, in this repository |

## How It Was Verified

- The test keeps a loaded version, its rollback target, an open evaluation, and an IL6 baseline, and deletes only the stale versions with their Cosign tags. It marks each removed version's lineage, and refuses to clean a family with no window.
