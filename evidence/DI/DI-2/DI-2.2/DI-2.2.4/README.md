# DI-2.2.4: Post-Change Configuration Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-14, on the demo clock |
| Story | [DI-2.2](https://github.com/jessestarkey/Kestrel/issues/204) |
| Issue | [#208](https://github.com/jessestarkey/Kestrel/issues/208) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-3 (partial) |

## What Was Done

Each landing zone apply now validates its own result. After applying the reviewed plan, the apply job lists every resource group the plan created or changed, asks Azure Policy for a fresh compliance scan of each, and fails if any resource is non-compliant. Its post-change.json is what closes the change record, and no Change request closes without a post-change result.

A Tier 0 administrator runs the same scan after a workstation apply. A data center change reruns its Ansible playbook in check mode, which must report no drift.

## Artifacts

| Artifact | Kind |
|---|---|
| [The post-change scan](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/post_change_scan.py) | Real, in this repository |
| [The apply job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/landing-zone.gitlab-ci.yml) | Real, in this repository |
| [The change record definition](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/change.yaml) | Real, in this repository |
| [CMP version 0.20](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#2-change-management), Section 2 | Real, in this repository |
| Each apply's post-change.json | Notional, would exist in a live system |

## How It Was Verified

- The change record check fails if the apply job stops running the scan after apply or stops keeping its result.
- Its test checks the scan lists only the resource groups a plan touched, leaving out deletions and unchanged resources, and fails a group with a non-compliant resource.
- The summary's field names are confirmed against the first live scan.
- [The change record check](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/check_change.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/test_check_change.py) run in the Validate infrastructure workflow.
