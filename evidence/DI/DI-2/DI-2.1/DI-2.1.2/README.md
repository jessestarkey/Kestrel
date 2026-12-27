# DI-2.1.2: Provisioning Approval Workflows

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-09, on the demo clock |
| Story | [DI-2.1](https://github.com/jessestarkey/Kestrel/issues/201) |
| Issue | [#203](https://github.com/jessestarkey/Kestrel/issues/203) |
| Performed by | Platform Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board |
| Controls supported | None of its own. It is the human gate on DI-2.1.1's CM-6(1) baseline |

## What Was Done

Each provisioning change now passes two approvals. Its merge request needs a code owner from the owning team, who checks it against the module's secure defaults and the required tags. Approvals reset on each push, and neither the author nor a committer may approve. A pipeline root then waits in its protected environment until a Platform Team lead who did not start the pipeline approves the plan. CMP Section 1 records both, and the merged request and the approved deployment together are the provisioning record.

## Artifacts

| Artifact | Kind |
|---|---|
| [The protected branch settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/protected-branches.yaml) | Real, in this repository |
| [The deploy register's approval rule](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/deploy.yaml) | Real, in this repository |
| [CMP version 0.18](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#1-provisioning-and-secure-defaults), Section 1 | Real, in this repository |
| Each root's protected environment and its approval settings in GitLab | Notional, would exist in a live system |

## How It Was Verified

- The GitLab check fails if the protected branch settings stop requiring a code owner, stop resetting approvals, or let authors or committers approve.
- The deploy check fails if an apply can proceed without an approver, or if the person who started the pipeline can approve it. Its test includes a self-approved apply.
