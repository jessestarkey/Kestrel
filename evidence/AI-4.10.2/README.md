# AI-4.10.2: Training Pipeline Authentication/Authorization Abuse Testing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-4.10](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(6) (partial) |

## What Was Done

The authorization matrix calls each control-plane operation as its owner, unauthenticated, and from the Data Team's pipeline identity, which holds no role on the workspace. It also calls each operation as the owner with another run's snapshot, job, or model substituted.

The judge step records every case the platform permitted as a finding, and fails the run if the owner itself was refused, since the matrix then proves nothing. Splunk raises a failed run to the Security Team for review.

Items to confirm on a live system:
- The matrix's first run against the live workspace, owned by the ML Team, at the first platform upgrade after the workspace is built.

## Artifacts

| Artifact | Kind |
|---|---|
| [The authorization matrix](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_authz.py) | Real, in this repository |
| [The training config detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/training-config.yaml) | Real, in this repository |
| Matrix results and findings | Notional, would exist in a live system |

## How It Was Verified

- [The matrix test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_training_authz.py) shows every operation runs as each caller, and that a permitted case, a refused owner, an unexpected status, and an unrun case are each findings.
