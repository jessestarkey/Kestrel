# AP-2.25.2: CI Secrets Vault Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [AP-2.25](https://github.com/jessestarkey/Kestrel/issues/591) |
| Issue | [#593](https://github.com/jessestarkey/Kestrel/issues/593) |
| Performed by | Platform Team, with the Tier 0 administrators for the tokens |
| Approved by | Configuration Control Board, [CCB-2027-091](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(7) (partial) |

## What Was Done

The pipeline integrity guard's GitLab token was a group CI/CD variable, which anyone who can edit a pipeline can print. It now sits in Platform Prod's Key Vault as gitlab-guard-token. The guard, the Security Impact Analysis intake, and the change note jobs read it at run time with the runner's workload identity. The move also fixed a defect. A protected variable is absent from feature branch pipelines, so the guard would have failed on every merge request.

Every runner identity may read the guard's token, since the guard runs first on whichever runner takes the job. Only the Platform Team's runner reads the two tokens the governance scans use. The secret register, the spoke's held secrets, and the workload grants all list the three tokens, each issued by GitLab and rotated every 90 days.

A daily audit job lists every CI/CD variable in the KESTREL group, its subgroups, and its projects. It reports any variable the register does not list, and any that is masked, hidden, or named like a credential. It never reads or prints a value.

Items to confirm on a live system:
- The three GitLab tokens created with the scopes the register names, and stored in the vault by a Tier 0 administrator.
- The guard's token removed from the group's CI/CD variables.
- That a read_api token can list group and project variables, which GitLab's documentation does not state for every role.
- The daily schedule on the infrastructure project.

## Artifacts

| Artifact | Kind |
|---|---|
| [The guard template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/pipeline-integrity.gitlab-ci.yml) and [the intake template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/sia-intake.gitlab-ci.yml), reading the token from the vault | Real, in this repository |
| [The secret register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/secrets.yaml) and [the workload grants](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml) | Real, in this repository |
| [The variable audit](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/ci_variable_audit.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_ci_variable_audit.py), in [the governance scans template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/governance-scans.gitlab-ci.yml) | Real, in this repository |
| [The Splunk detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/pipeline-governance.yaml) for a variable outside the register or changed | Real, in this repository |
| The vaulted tokens and the first audit report | Notional |

## How It Was Verified

- `python infra/identity/check_secrets.py` and `python infra/identity/check_workloads.py` pass with the three new secrets and their grants.
- `python infra/pipeline/check_credentials.py` passes, and its test rejects the guard's token put back in a CI/CD variable.
- `python infra/pipeline/scripts/test_ci_variable_audit.py` passes, flagging an unregistered, a masked, and a credential-named variable without printing values.
- `tofu test` passes in the spoke root for every spoke's values, and in the backup and evidence roots.
