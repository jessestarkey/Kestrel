# AP-2.8.1: Automated Dependency Review Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-15, on the demo clock |
| Story | [AP-2.8](https://github.com/jessestarkey/Kestrel/issues/532) |
| Issue | [#533](https://github.com/jessestarkey/Kestrel/issues/533) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | RA-5 (partial), SR-5(2) (partial) |

## What Was Done

Every merge request that changes a dependency manifest now runs two reviews. GitLab Dependency Scanning reports each known-vulnerable component, direct or transitive, in the merge request, with its analyzer image pulled through Artifactory. A JFrog CLI job then audits the change against Xray's dependency review watch and fails on a license or vulnerability violation, so the merge request cannot merge.

[The Xray policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/xray/main.tf) are built from the criteria file. They refuse unaccepted licenses, High and Critical vulnerabilities, and malicious versions, and flag packages with too few committers or past end of life. The watch covers every local and remote package repository Artifactory serves, ten in all. The job signs in with GitLab's ID token, so it holds no JFrog token, and the JFrog CLI comes into the job image, build-base 2027.11.4, through Artifactory.

## Artifacts

| Artifact | Kind |
|---|---|
| [The merge request template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/dependency-review.gitlab-ci.yml) | Real, in this repository |
| [The Xray policies and watch](https://github.com/jessestarkey/Kestrel/blob/main/infra/xray/main.tf), with [their OpenTofu tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/xray/tests/xray.tftest.hcl) | Real, in this repository |
| [Decision CCB-2027-041](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| A merge request failed by the Xray audit | Notional, would exist in a live system |

## How It Was Verified

- OpenTofu validates the Xray root against the jfrog/xray provider's schema, and its tests confirm only accepted licenses pass, every rule fails the merge request, and the watch covers all ten package repositories.
- The JFrog CLI 2.77.0 image's own help confirms the audit and sign-in options the job uses.
- The criteria check confirms the ASP and the criteria file name the same licenses in the same decisions, and the same provenance thresholds and checkers. It also confirms the Xray policies are built from the file, and the merge request job runs on every ecosystem's manifests. A test proves it rejects eight broken criteria, such as a release age the ASP does not state.
