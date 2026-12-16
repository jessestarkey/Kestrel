# AP-2.14.1: Base Image Provenance Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [AP-2.14](https://github.com/jessestarkey/Kestrel/issues/557) |
| Issue | [#558](https://github.com/jessestarkey/Kestrel/issues/558) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-090](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-4 (partial), SR-4(2) (partial) |

## What Was Done

Every image a pipeline builds now carries a record of what it was built from. After the build pushes the image, a job reads its Containerfile and records three things, each by digest:
1. the final stage's base image
2. the image every earlier stage started from
3. each image a stage copied files from, such as the tools in the job image

Each entry names the Artifactory repository it came through and the upstream registry behind that repository, such as Iron Bank. Cosign attaches the record to the pushed image as a signed attestation, keyed to its digest. Anyone can then resolve the image's base later without rebuilding it.

A base not pinned by digest, or not one of the golden images, is a finding. An image copied from outside Artifactory is a finding too. The job attaches the record and then fails, and signing waits for it, so such an image is never signed. KESTREL's own three base images each record their parent, so the chain runs back to Iron Bank one link at a time.

The lineage report and staleness alerts that read these records come in Phase 2.

Items to confirm on a live system:
- The first attestation on a pushed image, read back with Cosign by digest.

## Artifacts

| Artifact | Kind |
|---|---|
| [The lineage template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/base-image-lineage.gitlab-ci.yml) and [its script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/base_lineage.py) | Real, in this repository |
| [The test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_base_lineage.py), on KESTREL's three Containerfiles and broken samples | Real, in this repository |
| [The ASP, version 1.11](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 3 | Real, in this repository |
| The first lineage attestations in Artifactory | Notional |
