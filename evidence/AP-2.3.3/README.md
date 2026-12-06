# AP-2.3.3: Build-Gate Threshold Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-16, on the demo clock |
| Story | [AP-2.3](https://github.com/jessestarkey/Kestrel/issues/513) |
| Issue | [#516](https://github.com/jessestarkey/Kestrel/issues/516) |
| Performed by | Platform Team, with the PMO ISSE |
| Approved by | Configuration Control Board |
| Controls supported | None, since the outcome's mappings are carried by AP-2.3.1 |

## What Was Done

A merge request approval policy blocks any merge request that adds a Critical or High SAST finding until the PMO ISSE approves it, the ASP's threshold. A finding dismissed in the merge request still counts, so dismissing it does not get around the gate. The approval stays on the merge request beside the finding, as the exception's record.

Since nobody pushes to a protected branch, as AP-2.18 set, every change reaches the build through this gate, and a release with an open High SAST finding is blocked again at Certification to Field.

## Artifacts

| Artifact | Kind |
|---|---|
| [The approval policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/security-policies/policy.yml) | Real, in this repository |
| [ASP, Section 5, Release Risk and Registry Hygiene](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#5-release-risk-and-registry-hygiene) | Real, in this repository |
| [Decision CCB-2027-042](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| A merge request waiting on the PMO ISSE for a High finding | Notional, would exist in a live system |

## How It Was Verified

- The [SAST check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/sast/check.py) confirms every approved language has a named analyzer and the template runs both analyzers through Artifactory. It also confirms each disabled rule has a baseline entry and each entry a disabled rule, and that the policy blocks new Critical and High findings until the PMO ISSE approves. A test proves it rejects seven broken settings, such as a dismissal getting around the policy.
