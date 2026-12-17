# ID-1.8.2: Deprovisioning-on-Termination Automation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, with the Platform Team (Tier 0 administrators Owen Pritchard and Lena Marsh) for Tier 0 accounts |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-2(3) (partial) |

## What Was Done

A separation recorded in either organization's personnel system now deprovisions the person within 24 hours without a ticket. The same holds for a person missing from their organization's full extract, since access must not outlive its record. The sync disables every account carrying the person's DoD ID number and removes the card binding. It also removes every group, moves the account to the Disabled OU, and revokes Entra ID sessions and access package assignments.

A Tier 0 account is not touched by the job, which runs with IT Operations' rights. The job opens a task for the Tier 0 administrators, who disable it within the same 24 hours. A truncated extract would look like a mass departure, so a run that would disable more than 10 percent of a source's accounts, or more than five, holds those absences and opens an issue. Explicit separations still go ahead.

## Artifacts

| Artifact | Kind |
|---|---|
| [The personnel sync playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/sync-personnel.yml) | Real, in this repository |
| [The sync decider](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/personnel_sync.py) | Real, in this repository |
| [The enrollment register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/enrollment.yaml) | Real, in this repository |
| [AMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#4-account-lifecycle) | Real, in this repository |
| [The personnel feed delivery record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/ID-1.8.1/delivery-personnel-feeds.md) | Notional, labelled as such |

## How It Was Verified

- [The sync decider](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/personnel_sync.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_personnel_sync.py) confirm a separation, a passed separation date, and an absence each disable, a Tier 0 account is flagged, a truncated file halts, and an explicit separation still goes ahead.
- [The playbook test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/personnel-sync.yml) confirms the departure step disables, unbinds, removes groups, and moves the account, and never acts on Tier 0.
- The enrollment check fails if the departure window exceeds the credential register's 24 hours, absence is ignored, or no halt protects a source.
