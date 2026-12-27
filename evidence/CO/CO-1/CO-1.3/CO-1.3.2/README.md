# CO-1.3.2: Evidence Repository Management and Retention Policy Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-30, on the demo clock |
| Story | [CO-1.3](https://github.com/jessestarkey/Kestrel/issues/1574) |
| Issue | [#1576](https://github.com/jessestarkey/Kestrel/issues/1576) |
| Performed by | Platform Team, with the Security Team for the retention schedule |
| Approved by | Configuration Control Board |
| Controls supported | SI-12 (partial) |

## What Was Done

The evidence repository is one container in a Platform Prod storage account, reached only through a private endpoint, with no shared keys and its own customer-managed key. A locked time-based retention policy keeps each artifact from change or deletion for three years, and versioning keeps each earlier version of a record that changes. Soft delete and the change feed are on, so a deletion after the floor is both recoverable for a year and recorded.

The Security Team and the filing job hold a custom role that adds and reads artifacts with no delete, and the SCA may only read. The retention schedule sets each evidence class from NARA General Records Schedule 3.2. Security records are kept until a year after the system is retired, under item 010, and incident records three years after follow-up ends, under item 020. An artifact past the floor is removed only by a Configuration Control Board decision. When Regulatory Compliance Mapping builds the requirement register, any longer contract obligation replaces these periods.

## Artifacts

| Artifact | Kind |
|---|---|
| [The evidence repository's OpenTofu root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/evidence/main.tf) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/evidence/tests/evidence.tftest.hcl) | Real, in this repository |
| [The retention schedule](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/evidence-retention.yaml) | Real, in this repository |
| [The evidence check](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/test_check.py) | Real, in this repository |
| [Decision CCB-2027-051](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The storage account, its locked retention policy, and the filing job's runs | Notional |

## How It Was Verified

- The OpenTofu tests confirm the policy is locked at the three-year floor, the account is private and keyless, no role deletes, and only the registered runner appends. They also refuse a shorter period and a role that could delete.
- The evidence check confirms the schedule's floor is its longest fixed period, each class cites its GRS item and disposition authority, and the repository locks artifacts for that floor.
