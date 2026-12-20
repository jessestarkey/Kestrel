# AP-4.6.1: Verified Rollback Path to a Previously Certified Release

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-4.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with each owning team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-10(4) (partial) |

## What Was Done

The owning team returns a production spoke to a prior release with one action, a pipeline run naming the target tag. The rollback job verifies the target's signed bundle and image as a deployment would, including the provenance and SBOM attestations.

The rollback gate refuses a target Artifactory no longer marks certified for the application, and the fielded release itself. It also judges the target's recorded findings under today's release risk model, so a target today's gate would stop needs an override in force. Only then is the bundle applied as one set. The recovery time objective is 30 minutes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The rollback job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/bundle-integrity.gitlab-ci.yml) | Real, in this repository |
| [The rollback gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/rollback_gate.py) | Real, in this repository |
| [The delivery check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_delivery.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_delivery.py) | Real, in this repository |
| [The retention rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/repositories.yaml) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5, rollback | Real, in this repository |
| The first rollback drill's decision record | Notional |

## How It Was Verified

- The delivery check confirms the rollback job runs on the release runner for one named tag, verifies every signature and attestation, and applies the bundle only after the gate.
- Its test refuses a release never certified, a revoked certification, the fielded release, missing provenance, a blocked record, and an override no longer in force.
- The bundle check still passes, and its test still rejects all 9 broken templates.
