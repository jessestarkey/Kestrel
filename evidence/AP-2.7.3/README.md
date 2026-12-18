# AP-2.7.3: Newly Published Version Quarantine Window

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-2.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-3 (partial), SR-4(3) (partial) |

## What Was Done

JFrog Curation now holds every newly published package version out of builds for 14 days. The kestrel-release-age policy uses Curation's "Package version is immature" condition at 14 days, blocks rather than dry-runs, and covers every package remote. The window equals the release-age criterion in the ASP's provenance table, and the Artifactory check fails if either changes without the other.

An urgent fix inside the window needs a waiver for that package version. Only the Security Team approves one, for at most 30 days, and the dependency review merge request records it. Container images stay outside the window, since every image is pinned by digest in reviewed code. The SIP now names JFrog Curation, with JFrog Catalog, for this outcome.

Items to confirm on a live system:
- The Curation entitlement, JFrog Catalog, and the kestrel-release-age policy with its Security Team decision owner group are set on the Artifactory instance, owned by the Platform Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The quarantine window](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/repositories.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/check.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/test_check.py) | Real, in this repository |
| [ASP, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), the release age row and the quarantine window | Real, in this repository |
| [The Curation delivery](delivery-jfrog-curation.md) | Notional, an outside delivery |
| The Curation policy and its waivers | Notional, would exist in a live system |

## How It Was Verified

- The Artifactory check passes, and its test rejects a curation window that differs from the release-age criterion, a missing waiver owner, and an ASP that does not name the policy.
