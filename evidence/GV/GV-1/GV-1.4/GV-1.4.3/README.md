# GV-1.4.3: Governance Decision/Action Item Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-10-18, on the demo clock |
| Story | [GV-1.4](https://github.com/jessestarkey/Kestrel/issues/1360) |
| Issue | [#1363](https://github.com/jessestarkey/Kestrel/issues/1363) |
| Performed by | Program Office (program manager) |
| Approved by | Configuration Control Board, [CCB-2027-146](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-29 (partial) |

## What Was Done

The committee's decision and action log is now the Governance Decision/Action Item Tracking. The risk register, the supplier register, the AI/ML Governance Review Board, and the Configuration Control Board already named it as their escalation path. Each item has a named owner, a due date, a status, and its source record, and each meeting lists every item still open, so none is dropped. An item that resolves into an accepted risk names its acceptance, so it inherits an expiration date.

The log opens with nine items. The supplier register recorded four steering committee decisions from 2027 and 2028, before the committee was chartered. The program manager had taken them as interim chair, and they are entered here, so the first meeting ratified them. Two of them had passed their dates with no result: the PSO's review of Nozomi Networks' foreign parent, due 2028-05-31, and Infoblox's hashed SBOM, due 2028-06-30. The first meeting re-dated both as actions, adopted the charter, ratified the Configuration Control Board's charter, and moved two ML Team engineers to the delayed threat models behind RISK-2028-003. It also took up the AI/ML Governance Review Board's escalation of three conditions past due on 2028-09-30, as GOV-2028-008 and GOV-2028-009, and kept both use cases gated until the conditions are met.

## Artifacts

| Artifact | Kind |
|---|---|
| [The steering committee register](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/steering.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/check_steering.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/test_check_steering.py), its meetings and items | Real, in this repository |
| [The open items table in the charter's appendix](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter#appendix-reference-data-and-live-registers) | Real, in this repository |
| The committee's queue in Jira Service Management and the meeting minutes | Notional |

## How It Was Verified

- The check fails on an item out of sequence, an owner who is a team, an unknown source, a closed item with no outcome, or an acceptance the register lacks. It also fails on an open item past due, and on a meeting that drops an open item or carries a closed one. It also fails when a supplier finding, an AI board escalation, or a risk register entry escalated to the committee has no item. Its test rejects all 16 broken copies.
- Every escalation in the supplier register, the AI board's log, and the risk register has an item today.
