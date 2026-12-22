# GV-3.3.3: Supply Chain Risk Finding Remediation Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-3.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (supply chain lead) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

Every finding from the assessment and the map is tracked in the same record with its owner, its Section 1 score, its treatment path, and a target date. The treatments are a supplier fix, a second source, a compensating control, leaving the supplier, carrying it within tolerance, or an accepted risk.

Six findings are recorded. Four are closed, and SCRM-21, the ground segment's single source, and SCRM-24, three suppliers' unanswered ownership question, stay open. A finding rated Moderate or above enters the program risk register, and one whose only honest treatment is acceptance goes to the Risk Acceptance Process.

## Artifacts

| Artifact | Kind |
|---|---|
| [The supply chain risk register](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/supply-chain-risk.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/check_supply_chain_risk.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/test_check_supply_chain_risk.py) | Real, in this repository |
| [The Supply Chain Risk Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan), Section 4 | Real, in this repository |
| Each finding's Jira issue | Notional |

## How It Was Verified

- The check fails when a finding is closed without a recognized treatment, or carried within tolerance at a rating its tier does not carry.
- It fails when an accepted risk names no granted acceptance, or a Moderate finding names no risk register entry.
