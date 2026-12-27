# AP-2.21.2: Build Environment Isolation and Teardown Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-08-05, on the demo clock |
| Story | [AP-2.21](https://github.com/jessestarkey/Kestrel/issues/579) |
| Issue | [#581](https://github.com/jessestarkey/Kestrel/issues/581) |
| Performed by | Platform Team |
| Approved by | Platform Team lead and the Security Team, through the merge request |
| Controls supported | SA-3(1) (partial), SC-39 (partial) |

## What Was Done

Each runner has its own namespace and job service account, so no two teams’ jobs ever share one. Each namespace enforces the restricted pod security standard, and its network policy admits no inbound traffic to job pods, so concurrent jobs cannot reach each other.

Job pods run unprivileged and as non-root, cannot escalate, drop every capability, and reach only the resolvers and KESTREL’s own ranges. The executor deletes each pod and its storage when its job ends, whether the job succeeded or failed.

## Artifacts

| Artifact | Kind |
|---|---|
| [The runner definitions](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/runners.yaml), [the generator](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/render.py), and [the rendered values and manifests](https://github.com/jessestarkey/Kestrel/tree/main/infra/pipeline) | Real, in this repository |
| [The runner check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check.py) and [its test of broken settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check.py) | Real, in this repository |

## How It Was Verified

- The check confirms each runner’s namespace, service account, pod security, and network policy. Its test rejects seven broken settings, including root jobs, a shared namespace, and a second protected runner. They run in the Validate infrastructure workflow.
