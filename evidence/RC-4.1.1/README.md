# RC-4.1.1: CP Development and Authoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-4.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team lead, with Fleet Operations for the fleet sections |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-1 (partial), CP-2 (partial), CP-2(1) (full), CP-2(8) (full) |

## What Was Done

The Contingency Plan now consolidates what the Recovery focus area built into one document, and its remaining gaps are closed. Most of the plan already existed: the coverage baseline, the recovery objectives and restoration order, the known state, the manual fallbacks, the alternate site, and the decision not to return to the data center. This activity added three things.

First, critical assets. Section 1 now names the plan's critical assets from the IRP's classification register rather than rating them again, so both plans read one register. Its ten mission-critical systems all sit at the 4-hour objective.

Second, coordination under CP-2(1). Section 7 now records, for each party consulted while the plan was written, its own plan or role and the subjects it was consulted on. The parties are the ISSM, the parent organization, the alternate site's facility manager, Fleet Operations, the CSSP, Microsoft, and the circuit carriers. The register holds the same list, and a check holds the table to it.

Third, handling. The plan names the critical assets and who acts, so it is marked CUI and kept in a restricted Confluence space. The printed copies at each site are locked, and a superseded copy is destroyed when its replacement arrives.

The review also found that the policy framework's register named IT Operations as the plan's owner, though the SADD and the SIP make the Platform Team its author. The register now names the Platform Team.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Sections 1 and 7 and its handling | Real, in this repository |
| [The contingency plan register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/plan.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/check.py) and its test | Real, in this repository |
| [The policy framework's register](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/framework.yaml), with the plan's owner corrected | Real, in this repository |
| The coordination record with each party | Notional, kept with the plan in Confluence |

## How It Was Verified

- The contingency check confirms every party in Section 7 was consulted on stated subjects and holds a copy, and that the policy framework names the plan's owner.
- The criticality check confirms the ten mission-critical systems the plan names, and the business impact check still passes on the revised plan.
