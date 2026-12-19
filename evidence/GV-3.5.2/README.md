# GV-3.5.2: SCRM Review and Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-3.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (supply chain lead) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-2 (full), SR-1 (partial) |

## What Was Done

The ISSM and the PMO ISSE reviewed the plan against the SADD's supply chain outcomes, the Supplier Register, and the Contract Security Register, and the Configuration Control Board approved it. Approval fixed the annual review cadence that SCRM Periodic Review and Revision runs on.

The approved plan goes in full only to the SCRM team, the Security Team, and the contracting officer. Procurement staff, the Platform Team's receiving staff, Fleet Operations' logistics and receiving staff, and the ML Team receive a procedural extract. It holds the buying rules, the four inspection indicators, the suspect part steps, and the disposal methods, with no supplier findings, tiers, or concentrations.

## Artifacts

| Artifact | Kind |
|---|---|
| [The SCRM plan](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan), its Approval section | Real, in this repository |
| [The procedural extract](procedural-extract.md) | Real, in this repository |
| The reviewers' comments, the board's decision record, and the distribution receipts | Notional |

## How It Was Verified

- The check fails if a reviewer or the approver the record names is missing from the page, a recipient outside the security organization is given the full plan, or an extract does not exist. Its test rejects each.
