# AP-5.3.1: Trusted Registry Source Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-4 (partial) |

## What Was Done

Each day the runtime audit resolves every running container in each production cluster by the registry host and digest its node reports. The runtime registry list approves Artifactory everywhere, the mesh's two injected containers by name, and Microsoft's registry only in the AKS-managed namespaces. An Artifactory image must also sit in one of its known image repositories.

The report records each result against the Deployment, StatefulSet, or DaemonSet that owns it, and lists the namespaces admission exempts and the pull-through caches. A check holds the list to the admission constraint and its exempt namespaces. The audit reads pods through a reader role and never reads a Secret.

Items to confirm on a live system:
- The release runner identity holds AKS RBAC Reader on each production cluster, Key Vault Reader on each spoke vault, and Log Analytics Reader on the workspace, and the KUBE_API and KUBE_CA variables reach each private API server, owned by the Platform Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The runtime registry list](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/registries.yaml), [the report and check](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/registry_source.py), and [their test](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/test_registry_source.py) | Real, in this repository |
| [The runtime audit pipeline](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/runtime-audit.gitlab-ci.yml) and [its export](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/runtime_export.py) | Real, in this repository |
| The daily registry source reports | Notional, would exist in a live system |

## How It Was Verified

- The registry source test confirms Artifactory and mesh images pass, a Microsoft image outside the AKS namespaces fails, an image with no digest fails, and a ReplicaSet is traced to its Deployment.
- The check confirms the list matches the admission constraint.
