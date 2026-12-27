# ID-3.1.3: Cloud Workload Identity Code Authentication Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-14, on the demo clock |
| Story | [ID-3.1](https://github.com/jessestarkey/Kestrel/issues/93) |
| Issue | [#96](https://github.com/jessestarkey/Kestrel/issues/96) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | IA-9 (partial) |

## What Was Done

Pipeline jobs are the first code to sign in with workload identity. Each runner labels its job pods for the workload identity webhook, which gives every pod its identity's client ID, the tenant, and a projected token file. The [sign-in template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/azure-workload-identity.gitlab-ci.yml) has OpenTofu's azurerm provider exchange that token for an Entra token itself, so no job holds a client secret or certificate. Application code joins the same way as each team writes its services, from Phase 2.

A pod reaches Entra ID's sign-in host only through a [cluster-wide Cilium policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/cluster/entra-token-egress.yaml). It lets labeled pods reach that one host on 443, and the hub firewalls still allow it only under F29, and no pod policy opens the instance metadata endpoint. The policy needs Advanced Container Networking's security features, which the AKS module turns on. Their availability in the US Gov regions is an open provider item due 2027-12-15, and workload tokens cannot be issued until it closes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The sign-in template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/azure-workload-identity.gitlab-ci.yml), and [the runner settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/render.py) that label job pods | Real, in this repository |
| [The cluster-wide Entra token policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/cluster/entra-token-egress.yaml) | Real, in this repository |
| [The workload identity register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_workloads.py), and [its test of broken registers](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_workloads.py) | Real, in this repository |
| [The AKS module](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/modules/aks) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/aks/tests/aks.tftest.hcl) | Real, in this repository |
| The `acns-security` item in [the Provider Authorization Register](https://github.com/jessestarkey/Kestrel/wiki/Provider-Authorization-Register) | Real, in this repository |
| [AMP, Section 4, Account Lifecycle](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#4-account-lifecycle), version 1.2 | Real, in this repository |
| [Decision CCB-2027-024](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The pipeline jobs' sign-ins to Entra ID, recorded in its workload identity sign-in log | Notional, would exist in a live system |

## How It Was Verified

- The workload check confirms the Entra policy selects only labeled pods and reaches only the registered host on 443, no policy opens the metadata endpoint, and the template uses no secret. The check runs in the Validate infrastructure workflow on every change.
- The Entra policy is validated against the Cilium schema, and the AKS module test confirms the FQDN security features are on.
