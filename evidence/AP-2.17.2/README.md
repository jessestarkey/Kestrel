# AP-2.17.2: Policy Drift Detection Pre-Deploy

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-2.17](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-4 (partial), SC-7(5) (partial) |

## What Was Done

A merge request that changes the approved namespaces or the flow map now gets a rule-by-rule comparison with its merge base. The comparison lists each rule added, broadened, or removed, and attaches the list to the merge request as Network policy changes.

A rule is broadened when it admits every namespace, any port, any peer, or an address range wider than a /24, or when a default-deny policy changes. Added and broadened rules show the pipeline as a warning, since only a reviewer can tell a needed flow from an over-permissive one. The Platform Team and the Security Team approve each widened flow as code owners. The network policy check now confirms the comparison job runs on those paths.

## Artifacts

| Artifact | Kind |
|---|---|
| [The comparison](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/network/policy_diff.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/network/test_policy_diff.py) | Real, in this repository |
| [The comparison job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/policy-gate.gitlab-ci.yml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/network/check.py), and [the check's test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/network/test_check.py) | Real, in this repository |
| [ASP, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), network policy changes | Real, in this repository |
| Each merge request's comparison and its approvals | Notional, would exist in a live system |

## How It Was Verified

- The comparison test confirms an unchanged policy reports nothing, and that a new rule, a namespace-wide peer, a wide address range, a changed default-deny, and a removed rule are each reported.
- The network policy check's test rejects a comparison job that is missing or does not watch the flow map.
