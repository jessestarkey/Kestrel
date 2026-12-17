# ID-1.8.1: Authoritative Source Synchronization

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-2(1) (partial) |

## What Was Done

The parent organization's and the performer's personnel systems now feed KESTREL's directory. Each sends a signed full extract daily and a termination event within four hours of a separation, as the delivery record with this activity sets. Ansible Automation Platform verifies each file's signature, reads it, and passes it with the directory's anchored accounts to a decider.

The decider stages new people, writes changed names, teams, email addresses, and marks, and disables any account whose change is a re-proofing trigger. A row that breaks the agreed format is reported and never acted on. Active Directory is the system of record, so Entra Connect Sync carries every change to Entra ID. Microsoft's API-driven inbound provisioning was considered and not used, as the decision log records.

## Artifacts

| Artifact | Kind |
|---|---|
| [The personnel sync playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/sync-personnel.yml) | Real, in this repository |
| [The sync decider](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/personnel_sync.py) | Real, in this repository |
| [The enrollment register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/enrollment.yaml) | Real, in this repository |
| [AMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#4-account-lifecycle) | Real, in this repository |
| [The personnel feed delivery record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/ID-1.8.1/delivery-personnel-feeds.md) | Notional, labelled as such |
| The daily extracts and the job history in Ansible Automation Platform | Notional, would exist in a live system |

## How It Was Verified

- [The sync decider](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/personnel_sync.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_personnel_sync.py) prove 21 decisions, including staging, updates, invalid rows, and an unregistered feed.
- [The playbook test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/personnel-sync.yml) runs the decider on a sample built the way the playbook builds it, and checks every token-bearing call keeps its token out of the log.
- The enrollment check fails if the feeds overlap, cover anyone but government and performer staff, send less than daily, or omit an agreed field.
