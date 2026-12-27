# AI-3.4.1: Access Control and Encryption for Training Scripts/Feature Pipelines

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-06, on the demo clock |
| Story | [AI-3.4](https://github.com/jessestarkey/Kestrel/issues/748) |
| Issue | [#749](https://github.com/jessestarkey/Kestrel/issues/749) |
| Performed by | Platform Team, with the ML Team |
| Approved by | Configuration Control Board, [CCB-2027-148](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3 (partial) |

## What Was Done

The ML source register lists the four repositories holding training scripts, feature pipelines, and exported notebooks. Each sits in the ML Team's private GitLab group. Only the data scientist bundle and the ML Team's developer group hold a role there.

The group's sharing lock stops anyone sharing it with another group, and its membership lock stops a member being added project by project. The top-level group stops forks leaving it.

Every place a copy lands is encrypted. Default Data at Rest Encryption covers GitLab's storage, and customer-managed keys cover the VDI session hosts and the workspaces. The performer's own controls cover clones on its laptops. The first membership review is due by 2029-03-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The ML source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/ml-source.yaml) | Real, in this repository |
| [The non-privileged access model](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/non-privileged.yaml) | Real, in this repository |
| [AISP Section 6, ML source](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#6-training-infrastructure-configuration) | Real, in this repository |
| The GitLab group settings | Notional |

## How It Was Verified

- [The ML source check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_ml_source.py) fails when the access model grants the group to anyone beyond its population, or when a lock is off. It also fails when a copy has no encryption that exists, or when the review is overdue. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/test_check_ml_source.py) breaks each rule.
- The settings are GitLab's Groups API attributes, prevent_forking_outside_group, share_with_group_lock, and membership_lock, checked against GitLab's documentation. Confirm on the live instance that each reads back as set.
