# DI-2.3.3: End-of-Life and End-of-Support Refresh Planning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | STORY-PENDING |
| Issue | ISSUE-PENDING |
| Performed by | Platform Team, with IT Operations and Fleet Operations |
| Approved by | CCB-PENDING |
| Controls supported | SA-22 (partial) |

## What Was Done

A refresh register now lists each platform KESTREL runs itself, with its vendor's end-of-support date and a lead time set from how long its refresh takes. A forecast reads it on the clock's date. It fails when a platform is inside its lead time with no plan, when a refresh ends after support does with nothing authorizing the gap, or when a platform past support has no authority to stay. It also fails on any asset in the inventory export without an end-of-support date.

An authority to stay is a risk acceptance in force, read through the risk register, or a CCSD tailoring action. CMP Section 3 now sends that decision to the Risk Acceptance Process rather than restating who approves.

The first forecast found two cases. Windows 11 version 25H2, on the VDI hosts and privileged access workstations, leaves servicing on 2028-10-11, so its refresh is planned for June to September 2028. Ansible Automation Platform's PostgreSQL 15 passed its end of life on 2027-11-11. Its upgrade is planned by 2028-06-30, and the risk acceptance that carries it until then is pending.

## Artifacts

| Artifact | Kind |
|---|---|
| [The refresh register](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/refresh.yaml), with [its forecast](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/refresh.py) and its test | Real, in this repository |
| [CMP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#3-decommissioning-and-end-of-life), End of support and Staying past support | Real, in this repository |
| The risk acceptance for PostgreSQL 15 | Notional, pending its decision |

## How It Was Verified

The forecast passes on the clock's date with one pending notice, and its test rejects eight broken registers on a fixed date. Microsoft's dates were read from its lifecycle pages and PostgreSQL's from its versioning policy. Red Hat's RHEL 9 date could not be read from its page and is confirmed against the subscription.
