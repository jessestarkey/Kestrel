# GV-3.3.1: Software/Hardware Supply Chain Risk Assessment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-3.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (supply chain lead), reviewed by the ISSM and the PMO ISSE |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-3(1) (partial), SR-3 (partial) |

## What Was Done

The supply chain lead ran KESTREL's first supply chain risk assessment, SCRA-2028. It covers the 17 Tier 1 suppliers and six others on the mission's path, such as Atlassian, Splunk, Corelight, Nozomi, NetApp, and Cisco.

Each supplier was scored on four factors: origin, ownership, development practice, and support. The scores use the risk charter's Section 1 likelihood and impact scale, so a result compares with every other risk. The scope is what arrives through a purchase order, since Dependency Review already covers pipeline components.

The assessment repeats each year, and a trigger event under the SCRM plan brings it forward. The check fails when a trigger event falls after the last assessment and no update records it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The supply chain risk register](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/supply-chain-risk.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/check_supply_chain_risk.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/test_check_supply_chain_risk.py) | Real, in this repository |
| [The Supply Chain Risk Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan), Section 4 | Real, in this repository |
| Each supplier's questionnaire answers, held in Confluence | Notional |

## How It Was Verified

- The check fails when a Tier 1 supplier is missing from the assessment, or a source lacks a factor or a Section 1 score.
- It fails when the assessment is older than its cadence, or a trigger event since then has no update.
