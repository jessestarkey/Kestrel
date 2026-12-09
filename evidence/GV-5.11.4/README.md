# GV-5.11.4: Post-Change Control Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-23, on the demo clock |
| Story | [GV-5.11](https://github.com/jessestarkey/Kestrel/issues/1492) |
| Issue | [#1496](https://github.com/jessestarkey/Kestrel/issues/1496) |
| Performed by | Security Team, with each change's owning team |
| Approved by | Configuration Control Board |
| Controls supported | CM-4(2) |

## What Was Done

After a change is made, the controls its SIA record named are verified, and the result is recorded in the record's Section 5. The intake classification names, for each infrastructure area, the Validate infrastructure checks that confirm its controls still hold. The intake lists those checks for every change it classifies, so each record starts from the automated results. The analyst adds a test or inspection for anything the checks do not reach, as SIA-2026-0001 does for its memory index.

SIA-2026-0001's verification waits for its change to be built in Phase 3.

## Artifacts

| Artifact | Kind |
|---|---|
| [The intake classification](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/sia_classification.yaml), [the intake script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/sia_intake.py), and [the template that runs it](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/sia-intake.gitlab-ci.yml) | Real, in this repository |
| [The intake check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/check_sia.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_sia_intake.py) | Real, in this repository |
| [SIA-2026-0001](https://github.com/jessestarkey/Kestrel/wiki/SIA-2026-0001-Coding-Agent-Memory), standing in for its Jira Service Management record | Real, in this repository |
| A completed Section 5 with its check results | Notional, would exist in a live system |

## How It Was Verified

- The check confirms every infrastructure directory under code owner review has at least one verifying check, and that every check named is a step in the Validate infrastructure workflow. Its test rejects an area left without one and a check the workflow does not run.
- Run against commit b615444, the classifier listed seven checks, among them the pipeline integrity guard's, the build runners', and the security monitoring platform's.
