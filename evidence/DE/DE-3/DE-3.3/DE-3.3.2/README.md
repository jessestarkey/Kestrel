# DE-3.3.2: Log Administrator and System Administrator Duty Separation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-28, on the demo clock |
| Story | [DE-3.3](https://github.com/jessestarkey/Kestrel/issues/1189) |
| Issue | [#1191](https://github.com/jessestarkey/Kestrel/issues/1191) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-9(4) (full) |

## What Was Done

Only the Logging Administrators, named Security Team members, administer Splunk, its retention, its collection, and its servers' operating systems. They check out the Splunk administrator accounts from the logging safe, and an ISSO approves each checkout. No Splunk role holds the delete capability.

Checking effective permissions found that the Platform Team's server administrators held accounts on every data center server, the Splunk indexers included. Root on an indexer could delete stored records. Every group that administers data center or alternate site servers now excludes the logging servers, and the role check fails any group that does not. Tier 0's Owner role at the management group reaches the security workspace, which only stages Azure logs, but not Splunk, which holds the record.

Splunk's local admin account is the break-glass path for when sign-in through Entra ID fails. Every sign-in with it raises a High finding that an ISSO reviews. The separated roles and the break-glass exception are recorded in CMP Section 15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The role baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/roles.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_roles.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_roles.py) | Real, in this repository |
| [The AMP role catalog](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#appendix-reference-catalogs-and-configuration-data), version 1.7 | Real, in this repository |
| [The break-glass sign-in detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/audit-integrity.yaml) | Real, in this repository |
| [CMP, Section 15](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#15-audit-and-accountability-procedures), version 0.17 | Real, in this repository |
| [Decision CCB-2027-069](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The CyberArk logging safe membership export | Notional, would exist in a live system |

## How It Was Verified

- The role check confirms only the Logging Administrators administer the security monitoring platform, and every other data center administration group excludes it.
- Its test rejects 23 broken baselines. Two are new: server administrators whose exclusion is removed, and a Platform Team group given the logging platform.
- The Splunk check confirms the break-glass detection exists with its severity, schedule, and drilldown.
