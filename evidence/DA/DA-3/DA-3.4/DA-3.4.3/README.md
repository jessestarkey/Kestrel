# DA-3.4.3: HSM Access Control and Audit Logging

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-05-15, on the demo clock |
| Story | [DA-3.4](https://github.com/jessestarkey/Kestrel/issues/1037) |
| Issue | [#1040](https://github.com/jessestarkey/Kestrel/issues/1040) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | IA-7 (partial) |

## What Was Done

Every operator authenticates to the HSMs with a smart card from the card set for their role. Administrative operations need two of the four administrator cards, and use of a row 13 key needs two cards from its operator set.

Each client’s hardserver sends the modules’ audit records as UDP syslog to its own loopback interface. The `hsm_audit` Ansible role writes those records to their own file, and the Splunk forwarder sends that file to Splunk’s `hsm` index. A scheduled search alerts when a client host sends no audit records for an hour. The nShield Audit Log Service also keeps the modules’ signed logs in a local database, since UDP gives no delivery guarantee.

## Artifacts

| Artifact | Kind |
|---|---|
| [The security world file](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/hsm/security-world.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/hsm/check.py), and [the test of broken worlds](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/hsm/test_check.py) | Real, in this repository |
| [The `hsm_audit` role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/hsm_audit), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/hsm-audit.yml), and [its render test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/hsm-audit-render.yml) | Real, in this repository |
| [KMP, Section 3, HSM audit](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#3-key-lifecycle-management) | Real, in this repository |
| [Decision CCB-2027-009](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The first audit records in Splunk’s `hsm` index, and the gap alert’s first scheduled run | Notional, would exist in a live system |

## How It Was Verified

- The render test confirms the audit listener accepts records only from the host itself, both logs go to the `hsm` index, and the gap alert is scheduled. The role passes ansible-lint at its strictest profile. Both run in the Validate infrastructure workflow.
- The world check rejects any world with audit logging off, remote administration on, or an administrator quorum below two.
