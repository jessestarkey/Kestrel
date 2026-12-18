# AI-3.1.2: Experimentation Data Access Scoping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [AI-3.1](https://github.com/jessestarkey/Kestrel/issues/739) |
| Issue | [#741](https://github.com/jessestarkey/Kestrel/issues/741) |
| Performed by | ML Team |
| Approved by | Configuration Control Board, [CCB-2027-128](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-6 (partial) |

## What Was Done

Each workspace now sees only the data its line of work needs. The workspace register lists every dataset a workspace may read. A working copy, de-identified or a subset, names its raw source and keeps that source's handling requirements.

A grant on a raw store needs a recorded need and the ML Team lead's approval. One of today's four grants is on a raw store, for a label noise study, and the other three are working copies. The rendered values pass each user's granted containers to their server. Each grant is held as a container-scoped role on the user's own identity, which the Platform Team assigns.

The ML Team lead re-attests every grant each quarter. The check lists what to reclaim on a date: a workspace whose line of work ended, and any grant not re-attested since the last due date.

Items to confirm on a live system:
- The container-scoped role assignments for each workspace identity match its grants, owned by the Platform Team, by 2028-11-30.

## Artifacts

| Artifact | Kind |
|---|---|
| The grants and datasets in [the workspace register](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/jupyterhub/workspaces.yaml) | Real, in this repository |
| [The workspace check](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/jupyterhub/check.py), with its reclaim list, and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/jupyterhub/test_check.py) | Real, in this repository |
| The approvals behind each grant and the quarterly attestation records | Notional, would exist in a live system |

## How It Was Verified

- The test rejects a grant on an unknown dataset, a raw grant with no need, a grant approved by the researcher, a working copy with no source, and an attestation due before September.
- The reclaim test runs on fixed dates. It lists nothing before any line of work ends, one workspace after its end, and every grant a lapsed attestation did not renew.
