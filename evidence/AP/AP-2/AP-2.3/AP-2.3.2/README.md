# AP-2.3.2: Rule/Ruleset Tuning and False-Positive Baseline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-16, on the demo clock |
| Story | [AP-2.3](https://github.com/jessestarkey/Kestrel/issues/513) |
| Issue | [#515](https://github.com/jessestarkey/Kestrel/issues/515) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | None, since the outcome's mappings are carried by AP-2.3.1 and AP-2.3.3 |

## What Was Done

Every project reads the program ruleset, so a rule disabled there is off for every team. Each disabled rule needs a baseline entry with its reason, the Security Team approver, and a review date, since a suppression can hide a real finding for good. A false positive at one place in one project is dismissed in GitLab's vulnerability report with the False positive reason and a comment.

The Security Team reviews the baseline and the quarter's dismissals every quarter, first due 2028-02-16 as issue #1644. No rule is disabled yet, so the first tuning follows the first quarter of findings.

## Artifacts

| Artifact | Kind |
|---|---|
| [The false-positive baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/sast/baseline.yaml) and [the program ruleset](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/sast-ruleset.toml) | Real, in this repository |
| [Decision CCB-2027-042](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The first quarterly review record | Notional, would exist in a live system |

## How It Was Verified

- The [SAST check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/sast/check.py) confirms every approved language has a named analyzer and the template runs both analyzers through Artifactory. It also confirms each disabled rule has a baseline entry and each entry a disabled rule, and that the policy blocks new Critical and High findings until the PMO ISSE approves. A test proves it rejects seven broken settings, such as a dismissal getting around the policy.
