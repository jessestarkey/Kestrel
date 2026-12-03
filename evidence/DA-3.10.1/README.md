# DA-3.10.1: Secrets Vault Access Policy Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-27, on the demo clock |
| Story | [DA-3.10](https://github.com/jessestarkey/Kestrel/issues/1059) |
| Issue | [#1060](https://github.com/jessestarkey/Kestrel/issues/1060) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | AC-6(1) (partial) |

## What Was Done

Every spoke's Key Vault authorizes through Entra ID roles, never access policies, and grants each workload one key or one secret at a time, with a user role only. Those grants now come from [the workload register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), where each is listed against the identity that holds it. The spoke roots build them for their own vaults, replacing two grants that had been written by hand with placeholder identities.

The Key Vault module's own validation rejects a grant on the whole vault or with an administrative role. The workload check also confirms each grant names an object the vault actually holds.

## Artifacts

| Artifact | Kind |
|---|---|
| [The workload register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_workloads.py), and [its test of broken registers](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_workloads.py) | Real, in this repository |
| [The spoke root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/main.tf), which builds each grant and role for its own spoke | Real, in this repository |
| [The Key Vault module](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/modules/key-vault) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/key-vault/tests/key_vault.tftest.hcl) | Real, in this repository |
| [Decision CCB-2027-028](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The role assignments on each vault object | Notional, would exist in a live system |

## How It Was Verified

- The workload check confirms every grant is a user role on one key or secret the vault holds, and every pipeline role stays within its team. A test proves ten broken registers are rejected, and both run in the Validate infrastructure workflow.
- The Key Vault module test confirms an administrative role in a workload grant is rejected, and every spoke's test plans its grants.
