# DA-3.11.2: Public Network Access Disablement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-02-01, on the demo clock |
| Story | [DA-3.11](https://github.com/jessestarkey/Kestrel/issues/1062) |
| Issue | [#1064](https://github.com/jessestarkey/Kestrel/issues/1064) |
| Performed by | Platform Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board, [CCB-2027-085](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(21) (partial) |

## What Was Done

Every vault is created with public network access off, and Azure Policy denies any vault that turns it on, so no vault ever had a public path to remove. The module's tests reject a vault with public access on or with a trusted-services exemption.

The administrative and break-glass path runs over the private network before any vault holds a key. Tier 0 administrators reach the vaults from a PAW at either site over F50, and the key import host over F42. The KMP's Section 5, which still named an admin VDI session, now names the PAWs. Nothing outside KESTREL uses a vault, so no external client loses access.

The daily vault network job reads each vault's settings from the key import host. Public access must stay off and the firewall must deny by default with no exemptions. The vault must hold one approved private endpoint and no other, so a second endpoint added in another network shows up as drift. Splunk raises a high finding for any failure.

Items to confirm on a live system:
- That each vault's public endpoint refuses connections from outside KESTREL, before its spoke goes live. CCB-2027-085 makes this a condition.

## Artifacts

| Artifact | Kind |
|---|---|
| [The vault module](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/modules/key-vault), with its tests | Real, in this repository |
| [The policy denying public access](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-keyvault-public-network-disabled.json) | Real, in this repository |
| [The vault network job](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-vault-network.yml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/vault_network.py) with its test, and [its detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/vault-network.yaml) | Real, in this repository |
| [The KMP, draft 0.14](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), Section 5 | Real, in this repository |
| The outside-in check of each public endpoint | Notional |
