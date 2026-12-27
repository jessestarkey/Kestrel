# DE-2.2.4: Secrets Access Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-07, on the demo clock |
| Story | [DE-2.2](https://github.com/jessestarkey/Kestrel/issues/1133) |
| Issue | [#1137](https://github.com/jessestarkey/Kestrel/issues/1137) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-12 (partial) |

## What Was Done

Every spoke's Key Vault sends every log, including each secret read, write, list, and permission change with the requesting identity, to the security workspace. The vault module sets this when it builds a vault, and the logging initiative deploys it on any vault that lacks it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The vault module](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/modules/key-vault) | Real, in this repository |
| [The resource logging initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-resource-logging.json), assigned by the [management root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/main.tf) | Real, in this repository |
| [`kestrel-log-keyvault`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-log-keyvault.json) | Real, in this repository |
| [The logging coverage check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_logging.py) and [its test of gaps](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/test_check_logging.py) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| [Decision CCB-2027-021](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each definition's compliance state, and the remediation tasks' results | Notional, would exist in a live system |

## How It Was Verified

- The coverage check confirms the vaults are covered by both their module and the initiative, and its test rejects an initiative without the vault definition. They run in the Validate infrastructure workflow.
