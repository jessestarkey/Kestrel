# AI-4.2.1: Training Infrastructure Role/Scope Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-24, on the demo clock |
| Story | [AI-4.2](https://github.com/jessestarkey/Kestrel/issues/755) |
| Issue | [#756](https://github.com/jessestarkey/Kestrel/issues/756) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-132](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-6 (partial), CM-5 (partial), CM-5(5) (partial) |

## What Was Done

The access section of [the training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) names every group and identity that reaches ML Dev/Test, with its scope and the reason for it. The check reads the role catalog and the workload register, and fails on any grant the register does not list.

Two custom roles replace the coarse built-in ones. The reader role lets ML engineers read jobs, runs, and compute. The submitter role lets the ML runner submit jobs and read what a job needs, and neither can change compute, datastores, or the registry.

The job gate now holds each job to its scope. A job reads only snapshots, mounted read-only, and writes only under its own run's path. The training identity's data roles stay scoped to one container each by plan rule `TR-07`.

Two grants exceed the design and are listed as findings due 2028-12-15. First, runner-ml holds Contributor across the ML Dev/Test subscription. Second, the ML cloud administrators are eligible for Contributor there, while the design gives privileged training operations only to the Platform Team. Both need the training workspace in its own resource group, and the role catalog's spoke-wide surfaces cannot express that yet.

One shared training identity serves every run, so storage authorization alone cannot keep one run from another run's snapshot. The job gate and API Fuzzing's cross-run check hold that boundary instead.

Items to confirm on a live system:
- The custom roles' action names match the Microsoft.MachineLearningServices operation list on the tenant, owned by the Platform Team, when the training workspace is built.
- The two findings are closed by scoping both grants away from the training resource group, owned by the Platform Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| The access section of [the training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) | Real, in this repository |
| [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) | Real, in this repository |
| [The job gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_job_gate.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_training_job_gate.py) | Real, in this repository |
| The custom roles in the tenant | Notional, would exist in a live system |

## How It Was Verified

- The training check passes with both findings listed. Its test rejects an unlisted grant, a listed grant that does not exist, a finding with no due date, and a finding past due on the demo clock.
- The same test rejects a reader role that writes, a wildcard action, and a role that changes compute.
- The job gate test refuses an input outside the snapshots, a snapshot mounted read-write, and an output under another run's path.
