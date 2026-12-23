# ID-3.3.7: High-Risk Action Human Approval Gate

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with Fleet Operations and the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3(2) (partial) |

## What Was Done

The agent register now lists every action that tasks an aircraft or changes a system, with the human role that approves it first. A planning draft reaches a station only after a UAS operator approves it by smart card, and the release gate refuses any agent identity as an approver.

A change the coding agent pushes merges only after a developer in the team approves it, since its GitLab account may author and never approve. A force push, history rewrite, or branch deletion is refused outright. The check confirms each enforcing file still holds the rule, and that each approver's bundle carries the approval in the entitlement catalog.

## Artifacts

| Artifact | Kind |
|---|---|
| [The agent register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/agents.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_agents.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_agents.py), high-risk actions section | Real, in this repository |
| [The plan release gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/ot-actuation/plan_release.rego) | Real, in this repository |
| [The merge separation settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/merge-separation.yaml) | Real, in this repository |

## How It Was Verified

- The test rejects an agent with no human gate and an enforcing file that lost its rule.
- `opa test infra/policy/ot-actuation` refuses a release approved by the agent's identity.
