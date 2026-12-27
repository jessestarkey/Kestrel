# AP-2.5.1: Container Image Vulnerability Scanning Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-17, on the demo clock |
| Story | [AP-2.5](https://github.com/jessestarkey/Kestrel/issues/522) |
| Issue | [#523](https://github.com/jessestarkey/Kestrel/issues/523) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | RA-5 (partial) |

## What Was Done

Every image a pipeline builds is now scanned by GitLab Container Scanning as part of producing it, by digest and every layer it inherits from its base image. The analyzer comes through Artifactory, and GitLab rebuilds it each day with the Trivy vulnerability database inside, so the scan needs no route to the internet.

Xray's new [kestrel-images watch](https://github.com/jessestarkey/Kestrel/blob/main/infra/xray/main.tf) covers the platform repository and all five image remotes. It rescans stored images as new vulnerability data arrives, and a new Critical or High finding raises a violation for the VPMP's deadlines.

## Artifacts

| Artifact | Kind |
|---|---|
| [The container scanning template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/container-scanning.gitlab-ci.yml) | Real, in this repository |
| [The Xray image watch](https://github.com/jessestarkey/Kestrel/blob/main/infra/xray/main.tf), with [its OpenTofu tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/xray/tests/xray.tftest.hcl) | Real, in this repository |
| [Decision CCB-2027-043](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| A pipeline's container scanning report for a KESTREL image | Notional, would exist in a live system |

## How It Was Verified

- GitLab's container scanning analyzer, version 8.7.2 with Trivy 0.76.0, scanned alpine:3.18.0 and found 49 vulnerabilities, 3 Critical and 6 High. The gate refuses that report, passes it once only Medium and Low findings remain, and passes it when every finding is accepted. It refuses it again when one acceptance is missing, past its date, or for another image.
- The Xray tests confirm the image watch covers all six image repositories.
