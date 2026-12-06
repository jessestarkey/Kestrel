# AP-2.8.2: License Acceptance Policy Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-15, on the demo clock |
| Story | [AP-2.8](https://github.com/jessestarkey/Kestrel/issues/532) |
| Issue | [#534](https://github.com/jessestarkey/Kestrel/issues/534) |
| Performed by | PMO ISSE, with program counsel |
| Approved by | Configuration Control Board |
| Controls supported | SR-3 (partial) |

## What Was Done

Program counsel settled the license policy, now stated by SPDX identifier in the criteria file. Eight licenses are accepted, eleven need counsel's review case by case, and the AGPL and SSPL are refused in anything KESTREL serves. A component with no license or an unknown one is refused. Only accepted licenses pass the gate, so a counsel-reviewed license passes only under an exception for that component and version.

ASP version 1.2 records the policy in Section 3, and counsel reviews it each year, first due 2028-11-15 as issue #1642.

## Artifacts

| Artifact | Kind |
|---|---|
| [The dependency criteria](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/dependencies/criteria.yaml), [their check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/dependencies/check.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/dependencies/test_check.py) | Real, in this repository |
| [ASP, Section 3, Secure Coding and Dependency Standards](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#3-secure-coding-and-dependency-standards), version 1.2 | Real, in this repository |
| [Decision CCB-2027-041](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Program counsel's sign-off on the license policy | Notional, would exist in a live system |

## How It Was Verified

- The criteria check confirms the ASP and the criteria file name the same licenses in the same decisions, and the same provenance thresholds and checkers. It also confirms the Xray policies are built from the file, and the merge request job runs on every ecosystem's manifests. A test proves it rejects eight broken criteria, such as a release age the ASP does not state.
