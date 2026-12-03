# AP-2.22.1: CI Service Account Least-Privilege Scoping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-27, on the demo clock |
| Story | [AP-2.22](https://github.com/jessestarkey/Kestrel/issues/582) |
| Issue | [#583](https://github.com/jessestarkey/Kestrel/issues/583) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | AC-6 (partial), CM-5 (partial), CM-5(5) (partial), SA-3(1) (partial) |

## What Was Done

Each runner's pipeline identity holds only what its team builds. The Platform, ML, and mission team pipelines each get Contributor on their own dev/test spoke and the dev/test signing key. The Data Team has no dev/test spoke, so its pipeline holds no Azure role, and its releases go through the release pipeline.

Only the release pipeline's identity reaches the production spokes and the release signing key, and it runs on the protected runner that Certification to Field's approval unlocks. GitLab scopes each runner to its team's group, as [the runner register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/runners.yaml) records. The workload check rejects any team pipeline role on a production spoke, and any role broader than Contributor.

## Artifacts

| Artifact | Kind |
|---|---|
| [The workload register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_workloads.py), and [its test of broken registers](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_workloads.py) | Real, in this repository |
| [The spoke root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/main.tf), which builds each grant and role for its own spoke | Real, in this repository |
| [The runner register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/runners.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check.py) | Real, in this repository |
| [Decision CCB-2027-028](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The subscription role assignments, and each runner's scope in GitLab | Notional, would exist in a live system |

## How It Was Verified

- The workload check confirms every grant is a user role on one key or secret the vault holds, and every pipeline role stays within its team. A test proves ten broken registers are rejected, including a team pipeline on a production spoke and an Owner role, and both run in the Validate infrastructure workflow.
