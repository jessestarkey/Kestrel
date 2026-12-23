# AI-9.3.1: Retraining Pipeline Configuration Integrity Check

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-9.3](https://github.com/jessestarkey/Kestrel/issues/932) |
| Issue | [#933](https://github.com/jessestarkey/Kestrel/issues/933) |
| Performed by | ML Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-164](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(1) (partial) |

## What Was Done

The `retraining-integrity` job compares the fielded retraining pipeline with its version of record, at the start of every cycle and each Monday between cycles. The record sits beside the signed definitions, so its signature is verified first.

[retraining_live.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/retraining_live.py) assembles the live state from the workspace. It covers the schedule and its trigger, the job it creates, each datastore resolved to its account and container, the lakeFS repository, the compute, the identity, and the promotion target. Because bindings are resolved, a datastore repointed under its old name is a difference.

[retraining_integrity.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/retraining_integrity.py) lists every difference and marks one accounted for only when the schedule cites an approved change request.

Items to confirm on a live system:
- That `az ml schedule show` returns the create_job's settings, identity, and tags in the shape the script reads.
- That the change export project accepts the infrastructure project's CI job token, so the job reads approved changes with no stored credential.

## Artifacts

| Artifact | Kind |
|---|---|
| [The retraining register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/retraining.yaml), integrity | Real, in this repository |
| [The live state](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/retraining_live.py) and [comparison](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/retraining_integrity.py) scripts | Real, in this repository |
| [AISP Section 6](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#6-training-infrastructure-configuration), retraining integrity | Real, in this repository |
| The first record and weekly runs | Notional, from the first fielded retraining pipeline |

## How It Was Verified

- The script test confirms an unchanged pipeline matches, and a repointed datastore, a changed trigger, and a changed promotion target are each differences.
- The check confirms the surface covers the schedule, trigger, bindings, feature store, compute, identity, and promotion target, and runs at every cycle start.
