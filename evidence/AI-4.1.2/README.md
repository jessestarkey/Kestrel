# AI-4.1.2: Environment Teardown and Residual-Data Wipe Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-24, on the demo clock |
| Story | [AI-4.1](https://github.com/jessestarkey/Kestrel/issues/752) |
| Issue | [#754](https://github.com/jessestarkey/Kestrel/issues/754) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-132](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-4 (partial) |

## What Was Done

The wipe lives in the platform's entry point, `kestrel-train`, not in training code, since a crashed, preempted, or cancelled run skips its own cleanup. [The entry point](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_entrypoint.py) runs every job, and the job gate refuses a command that does not start with it.

At start, the entry point refuses a node whose scratch directory still holds files, or whose devices run another process or hold more memory than a fresh driver does. When the job ends, whatever its result, it wipes the scratch directory and caches, confirms each is empty, and exits 72 if one is not.

A node that crashed skips that wipe, so the next job's start check refuses it. The cluster then deallocates it at scale-down, which is what clears its temporary disk and device memory for good. Device memory clearing on deallocation depends on Microsoft's platform, which KESTREL does not control, so the start check confirms the result rather than trusting it.

Items to confirm on a live system:
- A deallocated node's temporary disk and device memory are cleared before the node is reallocated, from Microsoft's isolation answer under provider item gpu-quota, owned by the ISSM, by 2028-12-31.
- The entry point's device memory ceiling, 1024 MiB, matches what a fresh driver holds on the cluster's GPU size, owned by the ML Team, on the first cluster.

## Artifacts

| Artifact | Kind |
|---|---|
| [The entry point](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_entrypoint.py), tested by [the environment test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_training_env.py) | Real, in this repository |
| The environments section of [the training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) | Real, in this repository |
| Wipe results from real nodes | Notional, would exist in a live system |

## How It Was Verified

- The environment test runs a real child process that writes to scratch, and confirms scratch and caches are empty after a run that succeeds and one that fails.
- The same test refuses a node holding an earlier job's scratch, a node whose devices run another process, and one whose devices hold another job's memory.
- The OPA tests confirm `TR-10` refuses a cluster that keeps an idle node.
