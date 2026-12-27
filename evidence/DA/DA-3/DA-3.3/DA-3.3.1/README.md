# DA-3.3.1: Centralized Key Management Infrastructure

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-04-15, on the demo clock |
| Story | [DA-3.3](https://github.com/jessestarkey/Kestrel/issues/1034) |
| Issue | [#1035](https://github.com/jessestarkey/Kestrel/issues/1035) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | SC-12 (partial) |

## What Was Done

Every spoke now gets its Key Vault Premium from one OpenTofu module, which the spoke root calls, so no spoke has a key store of its own design. Each vault is reached only through a private endpoint in its own spoke, with public access off and its firewall denying everything else.

Each vault authorizes through Entra ID roles, which ties it to the identity platform. It also sends every operation to the security logging workspace, which forwards to Splunk. Purge protection and 90-day soft delete are on.

Key administration is kept apart from key use. A custom key administrator role can create, import, rotate, and set policy on keys and secrets, but it cannot read a secret’s value or perform any cryptographic operation. Tier 0 holds that role only as an eligible assignment in PIM. Workloads are granted one key or one secret each, by name.

Platform Prod and Platform Dev/Test generate the pipeline’s release and dev/test signing keys in their vaults’ HSMs, as P-384 keys that rotate yearly. Customer-managed keys for data are generated in the nShield HSMs and imported, so they are not created by the module.

## Artifacts

| Artifact | Kind |
|---|---|
| [The `key-vault` module](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/modules/key-vault) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/key-vault/tests/key_vault.tftest.hcl) | Real, in this repository |
| [The spoke root that calls it](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/main.tf), with each spoke’s keys and grants in [`spokes/`](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/spokes) | Real, in this repository |
| [Each spoke’s vault in the landing zone console](https://jessestarkey.github.io/Kestrel/landing-zone/) | Real, in this repository |
| [KMP, Section 2, Vault infrastructure](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#2-key-ownership-and-vault-infrastructure) | Real, in this repository |
| [Decision CCB-2027-008](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Apply output from each spoke subscription, and the first imported customer-managed keys from the nShield BYOK job | Notional, would exist in a live system |

## How It Was Verified

- Eight OpenTofu tests pass against a mock provider. They confirm the Premium tier, private-only access, purge protection, Entra ID authorization, and logging. They also confirm the administrator role holds no read or cryptographic data action and is eligible only for the Tier 0 group, and that generated keys are P-384 and rotate yearly.
- Four of the tests are rejections. A 2048-bit RSA key, a software key, an administrative role for a workload, and a grant to a whole vault are each refused.
- The tests and `tofu validate` run in the Validate infrastructure workflow, and the plan rules in `crypto.rego` check every key’s size and curve again at plan time.
