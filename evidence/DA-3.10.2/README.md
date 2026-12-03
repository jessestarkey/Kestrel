# DA-3.10.2: Secrets Vault Workload Identity and JIT Access

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-27, on the demo clock |
| Story | [DA-3.10](https://github.com/jessestarkey/Kestrel/issues/1059) |
| Issue | [#1061](https://github.com/jessestarkey/Kestrel/issues/1061) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | AC-6(1) (partial) |

## What Was Done

Workloads reach their vault objects by their own federated identity, never a stored credential. The release pipeline's identity signs with the release key, and each team pipeline's identity with the dev/test signing key.

Key administration is Tier 0, so no person holds standing vault access. An administrator activates the key administrator role through PIM from a privileged access workstation, for one hour, with a second Tier 0 administrator's approval. That role cannot read a secret's value or use a key. Its eligibility lapsed after 365 days before this batch, and now lapses after 90 unless the quarterly privileged access review renews it, matching the privileged access policy.

## Artifacts

| Artifact | Kind |
|---|---|
| [The workload register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_workloads.py), and [its test of broken registers](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_workloads.py) | Real, in this repository |
| [The Key Vault module](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/modules/key-vault) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/key-vault/tests/key_vault.tftest.hcl) | Real, in this repository |
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml) | Real, in this repository |
| [Decision CCB-2027-028](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The PIM eligibility and activation records for each vault | Notional, would exist in a live system |

## How It Was Verified

- The Key Vault module test confirms the key administrator's eligibility lapses within 90 days, and its activation takes one hour with approval. That test runs in the Validate infrastructure workflow on every change.
- The workload check confirms every grant is a user role on one key or secret the vault holds, and every pipeline role stays within its team. A test proves ten broken registers are rejected, and both run in the Validate infrastructure workflow.
