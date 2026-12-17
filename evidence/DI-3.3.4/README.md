# DI-3.3.4: On-Premises Database Secure Baselines

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [DI-3.3](https://github.com/jessestarkey/Kestrel/issues/232) |
| Issue | [#236](https://github.com/jessestarkey/Kestrel/issues/236) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-103](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-2 (partial) |

## What Was Done

Each database engine KESTREL runs itself now has a baseline naming its DISA STIG and four settings: accounts, grants, network, and audit. Ansible Automation Platform's PostgreSQL follows the Crunchy Data PostgreSQL STIG, and Keyfactor Command's SQL Server follows the SQL Server 2022 Instance and Database STIGs.

A new Ansible role hardens PostgreSQL. It binds the listener to the host's address, admits only the controller nodes over TLS with SCRAM-SHA-256, and lets the superuser sign in only locally. It loads pgaudit for DDL and role changes, logs every connection, revokes CREATE on the public schema, and fails on any database the baseline does not keep. The ISSOs review both checklists by hand in STIG Manager, since DISA publishes no SCAP benchmark for either.

Writing the baseline surfaced a gap. Ansible Automation Platform 2.5 runs PostgreSQL 15, whose community support ended on 2027-11-11. The refresh register records it, and its replacement moves with the next platform upgrade.

## Artifacts

| Artifact | Kind |
|---|---|
| [The storage and database baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/baselines.yaml), with [their check](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/check.py) and its test | Real, in this repository |
| [The postgresql_hardening role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/postgresql_hardening), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/harden-postgresql.yml), and [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/postgresql-hardening-settings.yml) | Real, in this repository |
| The STIG checklists in STIG Manager | Notional, would exist in a live system |

## How It Was Verified

ansible-lint passes on the role, and the settings test confirms the listener, the client authentication rules, and pgaudit. The STIG names and releases were read from the public STIG library listing.
