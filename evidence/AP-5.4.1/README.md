# AP-5.4.1: Stale/Orphaned Image Detection and Cleanup

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-12 (partial) |

## What Was Done

Each Sunday a registry hygiene job deletes images under the retention rules in the repository file. It checks references before age. An image that is running, fielded, a rollback target, or an IL6 baseline stays, whatever its age. Other candidate builds go after 90 days and development images after 30, each with its signature, attestation, and SBOM tags.

The release pipeline now marks each certified release in Artifactory with its application and date, which the job reads to find the rollback targets. Each deletion is recorded for the monthly report.

Items to confirm on a live system:
- The AQL sha256 field on a tag's manifest equals the image digest, and the release job may set properties on the platform repository, owned by the Platform Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The retention rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/repositories.yaml), [the cleanup](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/registry_hygiene.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/test_registry_hygiene.py) | Real, in this repository |
| [The hygiene job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/registry-hygiene.gitlab-ci.yml) and [the release marking](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/inventory-registration.gitlab-ci.yml) | Real, in this repository |
| [ASP, Section 5](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), registry retention | Real, in this repository |
| The weekly deletion records | Notional, would exist in a live system |

## How It Was Verified

- The hygiene test confirms running, fielded, rollback, and IL6 images are kept at any age, that each class expires on its window, and that a signature goes with its digest only when no other tag names it.
