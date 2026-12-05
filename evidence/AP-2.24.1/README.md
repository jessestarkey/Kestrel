# AP-2.24.1: Build Provenance Attestation Generation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-10, on the demo clock |
| Story | [AP-2.24](https://github.com/jessestarkey/Kestrel/issues/588) |
| Issue | [#589](https://github.com/jessestarkey/Kestrel/issues/589) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SR-4 (partial) |

## What Was Done

Every build job now sets RUNNER_GENERATE_ARTIFACTS_METADATA, so the GitLab runner itself writes an SLSA v1 provenance statement for the job's artifacts. It names the runner, the project, the job, and the commit. Each build saves the image it pushed, by digest, as an artifact, so the runner's statement covers that image reference.

An attest job then confirms the file's hash matches the runner's statement, and attaches the runner's record to the image with Cosign. It signs with the dev/test key and keeps the attestation off the public transparency log. The provenance is signed with the dev/test key in a job each team's own pipeline runs, so a compromised team pipeline could attach a false record. It therefore meets SLSA Build Level 2 rather than Level 3, as decision CCB-2027-037 records.

## Artifacts

| Artifact | Kind |
|---|---|
| [The provenance template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/provenance.gitlab-ci.yml) and [the job image](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/containers/build-base/Containerfile), with Cosign and Conftest | Real, in this repository |
| [Decision CCB-2027-037](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| An image's attached provenance in Artifactory | Notional, would exist in a live system |

## How It Was Verified

- The [admission check](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/check.py) confirms the runner generates the provenance, the attestation stays off the public transparency log, and the gate uses the provenance policy. It also confirms the gate's public key matches the one admission trusts, and the policy trusts only the team runners, each by its own ID.
- Cosign 2.5.0's own help confirms the slsaprovenance1 type and the transparency log flag the template uses, and both binaries are pinned to the digests their projects publish.
