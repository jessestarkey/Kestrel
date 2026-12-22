# GV-3.3.2: Critical Component/Vendor Dependency Mapping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-3.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (supply chain lead), reviewed by the ISSM and the PMO ISSE |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-30(1) (partial) |

## What Was Done

The same record now maps 19 dependencies: those the business impact analysis names, plus the payload sensors. Each names its suppliers, its parent organization, its origin, and whether a second source exists.

The map goes one level below each direct supplier, to shared parents, certificate authorities, and cloud regions. The hardware under the KVM hosts, the staging servers, and the application hosts has no visibility below the prime, which stays finding SCRM-17.

Three criteria define a concentration: a parent behind more than one mission-critical dependency, a dependency with no second source, or an origin in a country of concern under 15 CFR 791.4. The map found six, and none in a country of concern. The steering committee's open item on the Palo Alto Networks concentration can now close, since the map records its treatment.

## Artifacts

| Artifact | Kind |
|---|---|
| [The supply chain risk register](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/supply-chain-risk.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/check_supply_chain_risk.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/test_check_supply_chain_risk.py) | Real, in this repository |
| [The Supply Chain Risk Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan), Section 4 | Real, in this repository |
| [The sub-tier disclosure delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV-3.3.2/delivery-subtier-disclosures.md) | Notional, labelled as such |

## How It Was Verified

- The check derives every concentration from the map and fails when the recorded list differs.
- It fails when a business impact analysis dependency is missing from the map, or a supplier on it is not in the supplier register.
