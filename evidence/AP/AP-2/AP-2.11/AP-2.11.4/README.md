# AP-2.11.4: SBOM Storage and Distribution

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-08, on the demo clock |
| Story | [AP-2.11](https://github.com/jessestarkey/Kestrel/issues/544) |
| Issue | [#548](https://github.com/jessestarkey/Kestrel/issues/548) |
| Performed by | The Platform Team |
| Approved by | Configuration Control Board, decision CCB-2027-056 |
| Controls supported | None of its own, since generation carries the outcome's SR-4 and SR-4(1) claims |

## What Was Done

Cosign attaches each SBOM to its image as a signed CycloneDX attestation in Artifactory, keyed to the image's digest, so two builds of one version never share an SBOM. Artifactory runs no cleanup policy on KESTREL's images, so each SBOM stays as long as the image it describes. The release pipeline verifies the attestation before the release key signs.

ASP Section 3 now sets distribution. Anyone with Artifactory access retrieves an SBOM by digest and proves it came from KESTREL's pipeline. The Government customer, the SCA, and others ask the PMO ISSE, and the Platform Team sends the verified SBOM over the approved transfer within five business days.

## Artifacts

| Artifact | Kind |
|---|---|
| [The SBOM pipeline template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/sbom.gitlab-ci.yml) | Real, in this repository |
| [ASP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#3-secure-coding-and-dependency-standards), version 1.4 | Real, in this repository |
| [The SBOM check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_sbom.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_sbom.py) | Real, in this repository |
| The SBOMs attached to KESTREL's images in Artifactory | Notional |

## How It Was Verified

- The SBOM check passes on the repository. Its test breaks eleven settings, one at a time, and each is rejected. Both run in the Validate infrastructure workflow on every change.
- The check refuses a release gate that skips the SBOM, an ASP that lets a release proceed without one, and any Artifactory cleanup policy.
- Cosign's CycloneDX attestation type was confirmed in Cosign v2.5.0's source, the version the build image carries.
