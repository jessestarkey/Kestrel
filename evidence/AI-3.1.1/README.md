# AI-3.1.1: Isolated/Sandboxed Experimentation Compute Provisioning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [AI-3.1](https://github.com/jessestarkey/Kestrel/issues/739) |
| Issue | [#740](https://github.com/jessestarkey/Kestrel/issues/740) |
| Performed by | ML Team, with the Platform Team for the cluster |
| Approved by | Configuration Control Board, [CCB-2027-128](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-3(1) (partial), SC-39 (partial) |

## What Was Done

[The experimentation workspace register](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/jupyterhub/workspaces.yaml) now defines JupyterHub in ML Dev/Test's dev cluster, in its own namespace on the spoke's dedicated hosts. [The render script](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/jupyterhub/render.py) writes the hub's Helm values, one service account per data scientist, and JupyterLab's page settings from it.

A workspace is opened for one line of work and lasts at most 120 days. Its server stops after an idle hour or twelve hours of running, and restarts on the next login with its home volume intact. When the line of work ends, the server and its volume are deleted.

Each server runs the approved notebook image by digest, with a read-only root, no privilege escalation, and CPU and memory limits. It runs under its own service account and workload identity, so one researcher's server cannot read another's data. Each identity is in the workload register, so the spoke root builds it with its federated credential, and the check fails a workspace without one. Servers are reached only from the ML host pool in Azure Virtual Desktop, and JupyterLab's download functions are turned off.

GPU profiles wait on the GPU quota Microsoft has not yet confirmed, so every workspace runs on CPU nodes. The check fails if a GPU profile is turned on while that provider item is open.

The SIP's tailoring for this capability said the servers run on an isolated-size node pool. That contradicted the dedicated hosts decision, so the tailoring now names the dev cluster on the dedicated hosts.

Items to confirm on a live system:
- The JupyterLab plugin IDs the page settings turn off remove every download path in the deployed JupyterLab version, owned by the ML Team, by 2028-11-30.
- The hub's spawn hook gives each server its user's service account and identity, and a server cannot mount another user's volume, owned by the ML Team, by 2028-11-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The workspace register](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/jupyterhub/workspaces.yaml), [the render script](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/jupyterhub/render.py), and the rendered [values](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/jupyterhub/values.yaml), [service accounts](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/jupyterhub/serviceaccounts.yaml), and [page settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/jupyterhub/page_config.json) | Real, in this repository |
| [The workspace check](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/jupyterhub/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/jupyterhub/test_check.py) | Real, in this repository |
| The three workspace identities in [the workload register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), and the runtime baseline's accelerator setting in [the runtime baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/runtime-baseline/baseline.yaml) | Real, in this repository |
| The deployed hub, the three workspaces, and their culling records | Notional, would exist in a live system |

## How It Was Verified

- The workspace check passes, and its render check confirms the committed files match the register. Its test rejects 21 broken copies, including an image by tag, no culling, a year-long workspace, downloads left on, GPU profiles before the quota, and a workspace with no identity.
- The spoke root's tests pass with every spoke's values, including ML Dev/Test with the three new identities.
- The rendered service accounts pass kubeconform in strict mode.
