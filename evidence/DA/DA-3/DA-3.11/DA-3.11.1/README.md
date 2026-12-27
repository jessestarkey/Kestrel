# DA-3.11.1: Secrets Vault Private Endpoint and Firewall

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-02-01, on the demo clock |
| Story | [DA-3.11](https://github.com/jessestarkey/Kestrel/issues/1062) |
| Issue | [#1063](https://github.com/jessestarkey/Kestrel/issues/1063) |
| Performed by | Platform Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board, [CCB-2027-085](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(21) (partial) |

## What Was Done

Every Key Vault was already built by one OpenTofu module, with a private endpoint, a firewall that denies by default with no trusted-services exemption, and public access off. Each spoke's endpoint subnet holds all of that spoke's endpoints, though, and several cross-spoke flows reached the whole subnet, so a vault could be reached from more than its own spoke.

Each vault's endpoint now takes a fixed address in the top half of its subnet, where Azure never allocates a dynamic endpoint. The rule base records the 22 addresses: ten spoke vaults, the hub's vault in Platform Prod, and eleven recovery vaults in the recovery network. The spoke and hub roots read their vault's address from there.

The NSG build puts each vault's rules first. One admits the vault's address from the subnets of its own spoke that reach its endpoints, and from the key import host and the PAWs. The next denies every other source, ahead of every rule that could admit more. The hub's vault and the recovery vaults admit only the key import host and the PAWs, since nothing inside their networks uses them.

The key import rule, F42, now reaches only the vaults rather than every spoke. A new rule, F50, lets the PAWs at both sites reach the vaults and nothing else in the spokes. The Tier 0 roots write Platform Prod's signing keys into its vault from a PAW, and no rule had allowed that.

The flow check now fails any of these:
- a vault built outside the module, or one without a fixed address
- an address outside an endpoint subnet's top half
- a missing admit or deny rule
- a rule that could admit a vault ahead of its deny
- a source a vault should not admit
- a rule base rule other than F42 or F50 that reaches a vault

The daily vault network job on the key import host resolves each vault's name through KESTREL's own resolvers, and the address must match the endpoint's. Splunk raises a high finding for a mismatch and a medium one when no result arrives for 26 hours.

Items to confirm on a live system:
- Key Vault's endpoint member name, when the first vault takes its fixed address.
- That each name resolves to its endpoint from a real workload in each spoke, as well as from the key import host.

## Artifacts

| Artifact | Kind |
|---|---|
| [The vault module](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/modules/key-vault), with its tests | Real, in this repository |
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), with the vault addresses, F42, and F50 | Real, in this repository |
| [The generated NSG rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/nsg-rules.yaml) and [their build](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/build_flows.py) | Real, in this repository |
| [The flow check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_flows.py), with its test | Real, in this repository |
| [The vault network job](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-vault-network.yml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/vault_network.py), and [its detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/vault-network.yaml) | Real, in this repository |
| [The KMP, draft 0.14](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), Sections 2 and 5 | Real, in this repository |
| The first day's results, one per vault, in the azure index | Notional |
