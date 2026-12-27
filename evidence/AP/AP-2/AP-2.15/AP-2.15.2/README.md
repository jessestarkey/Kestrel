# AP-2.15.2: Policy Rule Tuning and Misconfiguration Baseline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [AP-2.15](https://github.com/jessestarkey/Kestrel/issues/560) |
| Issue | [#562](https://github.com/jessestarkey/Kestrel/issues/562) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-090](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6(1) (partial) |

## What Was Done

The first scan of the repository found 10 Critical findings, all in two files. The misconfiguration baseline now records how each was resolved, with its reason, an ISSO's approval, and a review date:
- The kube-bench node check needs the host's processes and configuration to do its job, so five rules are suppressed in that one file.
- The Confluence backup's scratch volume, an empty directory at /tmp, is flagged as a writable host directory, which it is not, so that one rule is suppressed there.
- One rule is turned off for every project, since KESTREL's private endpoints replace the trusted Microsoft services setting it looks for.

Four Medium findings are dismissed as false positives or settings chosen by design, such as flow log retention, which Splunk holds for 30 months. Four more stay open with the Platform Team, such as the kube-bench job's missing seccomp profile.

A suppression can only live in its own file, as a comment naming its rules. The check fails on any suppression comment the baseline does not record, and on any baseline entry missing a reason, an ISSO's approval, an owner for an open finding, or a review date still ahead. The Security Team reviews the baseline each quarter.

Items to confirm on a live system:
- The dismissed findings, dismissed in each project's vulnerability report with the baseline's reason.

## Artifacts

| Artifact | Kind |
|---|---|
| [The misconfiguration baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/iac/baseline.yaml) | Real, in this repository |
| [The program ruleset](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/sast-ruleset.toml), with the disabled KICS rule | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/iac/check.py), with its test of broken settings | Real, in this repository |
| The first quarterly review | Notional |
