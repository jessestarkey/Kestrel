# AP-2.11.1: Automated SBOM Generation in Build Pipeline

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-08, on the demo clock |
| Story | [AP-2.11](https://github.com/jessestarkey/Kestrel/issues/544) |
| Issue | [#545](https://github.com/jessestarkey/Kestrel/issues/545) |
| Performed by | The Platform Team |
| Approved by | Configuration Control Board, decision CCB-2027-056 |
| Controls supported | SR-4 (partial), SR-4(1) (partial) |

## What Was Done

Every image a build pushes now gets a CycloneDX SBOM. Syft v1.57.2, added to the build image, reads the pushed image from Artifactory by its digest. So the SBOM lists the packages and versions the image actually holds, not the ranges a manifest declared. The format is pinned to CycloneDX 1.6 JSON, since Syft's own default moves to newer versions as it is updated.

The job refuses an image named by tag or held outside Artifactory, and an SBOM with no components. Syft comes through Artifactory's mirror of its publisher's registry, pinned by digest.

## Artifacts

| Artifact | Kind |
|---|---|
| [The SBOM pipeline template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/sbom.gitlab-ci.yml) | Real, in this repository |
| [The build image with Syft](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/containers/build-base/Containerfile) and [the mirror of Syft's namespace](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/repositories.yaml) | Real, in this repository |
| [The SBOM check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_sbom.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_sbom.py) | Real, in this repository |
| The SBOMs attached to KESTREL's images in Artifactory | Notional |

## How It Was Verified

- The SBOM check passes on the repository. Its test breaks eleven settings, one at a time, and each is rejected. Both run in the Validate infrastructure workflow on every change.
- The Artifactory check confirms the build image's Syft comes from a namespace the mirror serves, and the Artifactory and Xray OpenTofu tests pass with the added namespace.
- Syft's command, its version-pinned output, and its supported CycloneDX versions were confirmed in Syft v1.57.2's source.
