# DA-2.2.2: TLS Certificate Deployment Across Data Services

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-07, on the demo clock |
| Story | [DA-2.2](https://github.com/jessestarkey/Kestrel/issues/1009) |
| Issue | [#1011](https://github.com/jessestarkey/Kestrel/issues/1011) |
| Performed by | The Platform Team |
| Approved by | Configuration Control Board, decision CCB-2027-055 |
| Controls supported | SC-8 (partial), SC-8(1) (partial) |

## What Was Done

Each AKS cluster now runs the Istio add-on, at revision asm-1-30, with an internal ingress gateway only. Every workload namespace joins the mesh and requires STRICT mutual TLS, so each workload presents and checks a mesh certificate on every connection. Platform Prod's mesh signs under an intermediate from the program PKI, read from Key Vault through the cluster's secrets provider. The other clusters use the add-on's own authority until each has a program PKI intermediate.

Application Gateway now checks each backend's certificate against the program root, which it reads from Key Vault. Before this, the gateway trusted only well-known authorities and would have refused program certificates. The gateway's identity gained read access to its own certificate and the root, which it had lacked. Admission allows the add-on's two sidecars, which Microsoft builds, by name and image repository alone.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AKS module's mesh settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/aks/main.tf) and [the namespace baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/baseline/namespace.yaml) | Real, in this repository |
| [The edge's trusted root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/main.tf) and [the gateway identity's vault grants](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml) | Real, in this repository |
| [The registry rule](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/policies/templates/allowed-registry.yaml) and [KESTREL's copy of Ratify's template](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/ratify-verification-template.yaml), with their sidecar allowance | Real, in this repository |
| [KMP Section 1](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#1-tls-and-algorithm-baselines), version 0.11 | Real, in this repository |
| The deployed mesh, its sidecars, and the detection's findings | Notional |

## How It Was Verified

- The AKS module's OpenTofu tests confirm the mesh, its internal gateway, and the vault grants for its authority, and refuse a revision that needs privileged init containers. All ten spokes plan with the mesh settings.
- The edge's tests confirm every backend is checked against the program root and that a pinned root version is refused.
- Gatekeeper's own engine admits the two sidecars under their names and refuses either name on another image, or the add-on's image under another name. The admission check's test rejects eighteen broken settings.
