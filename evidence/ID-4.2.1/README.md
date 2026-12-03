# ID-4.2.1: Administrative Tier Model Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-01, on the demo clock |
| Story | [ID-4.2](https://github.com/jessestarkey/Kestrel/issues/137) |
| Issue | [#138](https://github.com/jessestarkey/Kestrel/issues/138) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | SC-2 (partial) |

## What Was Done

AMP Section 10 assigns every system class to a tier by what its compromise would control. Tier 0 holds the directory and identity provider, the PKI and HSMs, CyberArk, the cloud tenant-owner roles, and the privileged access workstations. Tier 1 holds the cloud hub and spokes, the clusters, the servers, the network, and the security monitoring platform. Tier 2 holds VDI desktops and the ground control station workstations.

[`privileged.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml) now holds the same model as data. It records each tier's systems, its administrative device, and its account group, and the Entra policies and the silo are built from it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_privileged.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_privileged.py) | Real, in this repository |
| [AMP, Section 10, Privileged Access Management](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#10-privileged-access-management), version 1.5 | Real, in this repository |
| [Decision CCB-2027-030](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The tier assignment of each asset in the inventory | Notional, would exist in a live system |

## How It Was Verified

- The privileged access check confirms the tier model, the device rules, and the Tier 0 silo against AMP Section 10, and a test proves thirteen broken policies are rejected. Both run in the Validate infrastructure workflow on every change.
