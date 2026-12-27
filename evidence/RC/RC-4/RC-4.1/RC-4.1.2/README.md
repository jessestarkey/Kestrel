# RC-4.1.2: CP Review and Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [RC-4.1](https://github.com/jessestarkey/Kestrel/issues/1340) |
| Issue | [#1342](https://github.com/jessestarkey/Kestrel/issues/1342) |
| Performed by | Platform Team lead, with the ISSM |
| Approved by | Configuration Control Board, [CCB-2027-134](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-1 (partial), CP-2 (partial) |

## What Was Done

The ISSM reviewed the drafted plan, and the Configuration Control Board approved it in [CCB-2027-134](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log). The plan's Approval section now records both, and cites the decision a check holds it to.

The approved plan goes to everyone who would have to execute it. The Platform Team, IT Operations, Fleet Operations and its operations lead, the Security Team, the ISSM, every team lead, and the CSSP hold the whole plan. Outside parties hold the portions that name them. The parent organization receives Sections 6 and 7, the alternate site's facility manager Sections 2 and 6, Microsoft its service identifiers, and each circuit carrier its own circuits. A printed copy sits at the data center, the alternate site, and each operating site, so the plan can be read while systems are down. Each holder confirms receipt.

Approval fixes the review cadence at once a year as a floor, and after every exercise.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), its Approval section | Real, in this repository |
| [The distribution list in the contingency plan register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/plan.yaml) | Real, in this repository |
| The board's decision, [CCB-2027-134](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) | Real, in this repository, once the coordinator records it |
| The receipt confirmations | Notional |

## How It Was Verified

- The contingency check confirms the ISSM reviews and the board approves, and the Approval section cites the decision. It also confirms every consulted party holds a copy, the owning teams and the ISSM hold the whole plan, and a printed copy sits at every site.
- Its test rejects approval by anyone but the board, an Approval section citing no decision, a consulted party with no copy, a partial copy for Fleet Operations, and no printed copy at the operating sites.
