# DA-3.4.1: HSM Deployment and Provisioning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-05-15, on the demo clock |
| Story | [DA-3.4](https://github.com/jessestarkey/Kestrel/issues/1037) |
| Issue | [#1038](https://github.com/jessestarkey/Kestrel/issues/1038) |
| Performed by | Platform Team (Tier 0 administrators), witnessed by an ISSO |
| Approved by | Configuration Control Board, and the ISSM for the runbook |
| Controls supported | SC-28(3) (full), SC-12(2) (partial), SC-12(3) (partial) |

## What Was Done

The three nShield HSMs are provisioned into one security world. Two run as a pair in the mission data center, and the third is the standby at the alternate site. The world’s settings are declared in a file, and the ceremony runbook carries that file out as written.

The world runs in FIPS 140-3 Level 3 mode, with audit logging on and remote administration off. Its administrator card set needs two of four cards. Each row 13 key has its own two-of-three operator card set, and no one holds both an administrator card and an operator card.

The ceremony created the world, enrolled all three modules, wrote the card sets, and generated the root CA, fleet signing, and datalink key-encryption keys. The world and key files reached the standby over F19, encrypted under the world’s keys.

## Artifacts

| Artifact | Kind |
|---|---|
| [The security world file](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/hsm/security-world.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/hsm/check.py), and [the test of broken worlds](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/hsm/test_check.py) | Real, in this repository |
| [The HSM Security World Ceremony runbook](https://github.com/jessestarkey/Kestrel/wiki/HSM-Security-World-Ceremony), approved by the ISSM | Real, in this repository |
| [The ceremony record for 2027-05-11 and 12](ceremony-2027-05-11.md) | Notional sample, filed here to show its content |
| [Decision CCB-2027-009](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| [KMP, Section 3, HSM security world](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#3-key-lifecycle-management) | Real, in this repository |
| The signed paper ceremony record, the change record KESTREL-CHG-0412, and the Tier 0 room’s access log | Notional, would exist in a live system |

## How It Was Verified

- The check confirms the world file meets each of the KMP’s seven rules, and the test confirms that seven broken versions of the file are each rejected. Both run in the Validate infrastructure workflow.
- The witness checked each module’s seals and serial number against Assets before power-on, and confirmed one audit record in Splunk for every ceremony operation.
