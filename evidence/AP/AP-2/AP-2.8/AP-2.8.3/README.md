# AP-2.8.3: Component Provenance Admissibility Criteria

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-15, on the demo clock |
| Story | [AP-2.8](https://github.com/jessestarkey/Kestrel/issues/532) |
| Issue | [#535](https://github.com/jessestarkey/Kestrel/issues/535) |
| Performed by | PMO ISSE |
| Approved by | Configuration Control Board |
| Controls supported | SR-3 (partial) |

## What Was Done

The provenance criteria are now ten thresholds, each naming what checks it. Artifactory checks the source, and Xray checks known vulnerabilities, malicious versions, committers in the last year, and end of life. The quarantine window checks the 14-day release age from Phase 2. The Security Team reviewer checks the OpenSSF Scorecard floor of 5.0, a repository age of 90 days, lookalike names, and any release signature.

Every manifest change already needs the Security Team's approval, so the reviewer applies the criteria a tool cannot, and the release age until Phase 2. A component that fails merges only under an exception through Risk Acceptance Process. The PMO ISSE reviews the criteria every six months, first due 2028-05-15 as issue #1643.

## Artifacts

| Artifact | Kind |
|---|---|
| [The dependency criteria](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/dependencies/criteria.yaml), [their check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/dependencies/check.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/dependencies/test_check.py) | Real, in this repository |
| [ASP, Section 3, Secure Coding and Dependency Standards](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#3-secure-coding-and-dependency-standards), version 1.2 | Real, in this repository |
| [Decision CCB-2027-041](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| A reviewer's recorded criteria check on a new direct dependency | Notional, would exist in a live system |

## How It Was Verified

- The criteria check confirms the ASP and the criteria file name the same licenses in the same decisions, and the same provenance thresholds and checkers. It also confirms the Xray policies are built from the file, and the merge request job runs on every ecosystem's manifests. A test proves it rejects eight broken criteria, such as a release age the ASP does not state.
