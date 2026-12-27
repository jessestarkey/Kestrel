# DI-2.4.2: Controlled Maintenance Scheduling, Approval, and Records

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [DI-2.4](https://github.com/jessestarkey/Kestrel/issues/214) |
| Issue | [#216](https://github.com/jessestarkey/Kestrel/issues/216) |
| Performed by | IT Operations, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-103](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | MA-2 (partial), MA-2(2) (partial), MA-5(1) (partial) |

## What Was Done

Every maintenance action is now one Maintenance request in Jira Service Management, defined as code. The request names the assets, the work, who does it, the escort, each tool, the window, any component removed, and the post-maintenance check. It moves through five states, and each transition has a gate.

The gates carry the design. Approval needs the owning team's lead, and the Platform Team lead too for Tier 0. Work starts only with every tool on the approved list, a named escort for a supplier engineer, and storage removed or sanitized before an engineer without a clearance works on a component. Every removed component needs its sanitization certificate or destruction record before the post-maintenance check. The record closes only after a compliance scan shows each component on its baseline, and a configuration change links its change record.

A check holds the definition to these rules, and its test rejects records with optional tools, no post-maintenance check, or removal without sanitization.

## Artifacts

| Artifact | Kind |
|---|---|
| [The maintenance record definition](https://github.com/jessestarkey/Kestrel/blob/main/infra/maintenance/workflow.yaml) | Real, in this repository |
| The Maintenance request type and its automation in the service desk | Notional, would exist in a live system |

## How It Was Verified

The maintenance check passes, and its test rejects 11 broken registers on a fixed date.
