# DE-1.5.1: Honeytoken and Canary Credential Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-10-22, on the demo clock |
| Story | [DE-1.5](https://github.com/jessestarkey/Kestrel/issues/1105) |
| Issue | [#1106](https://github.com/jessestarkey/Kestrel/issues/1106) |
| Performed by | Security Team, with the Tier 0 administrators Owen Pritchard and Lena Marsh placing the canaries |
| Approved by | [CCB-2027-190](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-26 (full), in part |

## What Was Done

KESTREL now plants credentials that no process uses, in the places an intruder searches first. The deception register lists 14 honeytokens: one canary secret in each of the ten spoke vaults, two canary directory accounts, and two decoy documents that name those accounts. Each entry names its reference and the detection that raises it. The register holds no value, and its check fails on a field named like a value or a string shaped like a credential.

Each canary secret is named like a credential its spoke would plausibly hold, such as a legacy database administrator password. A Tier 0 administrator places it with `place_vault_canary.py`, which generates the value in memory, writes it through Key Vault's API, and discards it. A read of the value raises a critical finding, while a listing does not. The daily secret expiry job skips each canary by name, so no finding names one.

The two directory accounts come from a new Ansible role, which creates each with a password nobody keeps. The service account carries a service principal name, so a Kerberoasting attempt requests its ticket. Both are tagged as honeytokens in Defender for Identity, which raises its own alert beside the Splunk detection. Account hygiene skips both, so neither is disabled as dormant or orphaned.

Session tokens are not placed. KESTREL's sessions are bound to the signing device and the CAC, so a planted token could not look usable, and the register records that reason.

Items to confirm on a live system:
- That each canary secret's read appears in its vault's AzureDiagnostics records with the secret's URI in `id_s`, as the detection expects.
- That Defender for Identity's Honeytoken tag is set on both accounts, and that its honeytoken alerts reach the alerts index.
- That each canary account's first ticket request and failed logon reach Splunk, from a test the Tier 0 administrators run once and record here.

## Artifacts

| Artifact | Kind |
|---|---|
| [The deception register](https://github.com/jessestarkey/Kestrel/blob/main/infra/deception/deception.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/deception/check.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/deception/test_check.py) | Real, in this repository |
| [The canary placement script](https://github.com/jessestarkey/Kestrel/blob/main/infra/deception/place_vault_canary.py) | Real, in this repository |
| [The canary account role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/deception_accounts/defaults/main.yml), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/configure-deception-accounts.yml), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/deception-accounts-settings.yml) | Real, in this repository |
| [The deception detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/deception.yaml) | Real, in this repository |
| [The expiry job's canary skip](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/secret_expiry.py) and [account hygiene's canary skip](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/account_hygiene.py), with their tests | Real, in this repository |
| The canary secrets in each vault and the canary accounts in the directory | Notional, would exist in a live system |

## How It Was Verified

- The deception check confirms every spoke holds one canary secret and no more, none shares a name with a real secret, and the directory accounts match the Ansible role.
- It confirms each honeytoken names a critical detection whose search carries its reference, and its test rejects 15 broken copies, among them one carrying a value.
- The Ansible test confirms the role and the register name the same accounts, none sits in Tier 0, and the role keeps no password.
- The expiry and hygiene tests confirm a canary raises no expiry finding and is never disabled.
