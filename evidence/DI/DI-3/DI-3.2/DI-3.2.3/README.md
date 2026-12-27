# DI-3.2.3: Container Golden Images

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-08-26, on the demo clock |
| Story | [DI-3.2](https://github.com/jessestarkey/Kestrel/issues/226) |
| Issue | [#229](https://github.com/jessestarkey/Kestrel/issues/229) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-2 (partial), CM-7 (partial) |

## What Was Done

KESTREL's minimal base image is built on Iron Bank's UBI 9 minimal image, mirrored in Artifactory and pinned by digest. The build applies the month's updates from the package mirror, removes setuid and setgid bits, and makes a non-root user the default. Every application and job image is layered on it, starting with the pipeline's job image.

The base is rebuilt each month and on any critical advisory, so a fix arrives as a new image rather than a patch to a running container.

## Artifacts

| Artifact | Kind |
|---|---|
| [The base and job image Containerfiles, and the approved bases](https://github.com/jessestarkey/Kestrel/tree/main/infra/images/containers) | Real, in this repository |
| [The compute baseline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/check.py) and [its test of broken baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/test_check.py) | Real, in this repository |
| [CMP, Section 4, Hardening Baselines and Frameworks](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks) | Real, in this repository |
| [Decision CCB-2027-015](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each month's base image build, its SBOM, and its digest in Artifactory | Notional, would exist in a live system |

## How It Was Verified

- The compute check confirms every Containerfile starts from an approved base pinned by digest and ends as the non-root user the runners run as. Its test rejects a base pinned by tag, an image from outside the approved bases, and an image that ends as root.
- Hadolint lints both Containerfiles. The one rule set aside, pinned package versions, is recorded with its reason in the Hadolint settings. They run in the Validate infrastructure workflow.
