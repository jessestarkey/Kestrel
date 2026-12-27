# AI-4.19.1: Short-Lived/Ephemeral Training Credential Issuance

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [AI-4.19](https://github.com/jessestarkey/Kestrel/issues/806) |
| Issue | [#807](https://github.com/jessestarkey/Kestrel/issues/807) |
| Performed by | ML Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-128](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(6) (partial) |

## What Was Done

Training jobs authenticate as the compute cluster's user-assigned managed identity, ml-training, now in [the workload register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml). The Azure SDK refreshes its tokens during a run, so a multi-day job needs no longer-lived credential.

Each storage and registry client names the run in its user agent, so the access logs attribute every read to a run.

Managed identity tokens stay valid for up to about a day and cannot be revoked early. A leaked token is usable only from inside ML Dev/Test's private network, and this limit is recorded rather than hidden.

Items to confirm on a live system:
- The cluster identity's tokens refresh during a multi-day run, and the access logs carry the run ID, owned by the ML Team, by 2028-12-31.

## Artifacts

| Artifact | Kind |
|---|---|
| The ml-training identity in [the workload register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml) | Real, in this repository |
| [The job gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_job_gate.py), which requires a managed identity | Real, in this repository |

## How It Was Verified

- The workload register's check and test pass with the new identity.
- The job gate's test refuses a job running under the user's identity or an AML token.
