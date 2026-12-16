# DI-6.1.2: CMP Review and Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [DI-6.1](https://github.com/jessestarkey/Kestrel/issues/312) |
| Issue | [#314](https://github.com/jessestarkey/Kestrel/issues/314) |
| Performed by | Security Team, with the Configuration Control Board |
| Approved by | Configuration Control Board, [CCB-2027-099](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-9 |

## What Was Done

The Security Team reviewed version 1.0 against the SADD's Device and Infrastructure, Network and Environment, and Detection outcomes. The Configuration Control Board, chaired by chief engineer Ruth Castellanos, then approved it. The plan was circulated to the Platform Team, IT Operations, Fleet Operations, the Security Team, every team lead, and the CSSP.

The approval also set three limits, since the plan shows how every boundary is configured. First, it is stored in Confluence's governance space, which only KESTREL's staff and the CSSP can read. Second, it is CUI, distributed only to the roles it names, the CSSP, the SCA, and the AO. Third, only the Platform Team lead and the Fleet Operations and IT Operations section authors may edit it, and a revision takes effect only once the board approves it.

Rules marked from Phase 2 or Phase 3 take effect when their components arrive, and each pending baseline comes under the plan when it is built. The first annual review falls due within a year of approval, under DI-6.1.3 in Phase 2.

## Artifacts

| Artifact | Kind |
|---|---|
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), version 1.0, its Approval section | Real, in this repository |
| [The Configuration Control Board decision log](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) | Real, in this repository |
| The Security Team's review comments, the circulation record, and the Confluence space permissions | Notional |

## How It Was Verified

- The CMP check fails a version 1.0 or later whose Approval section does not name the board and its decision, or whose approval date is not the date of that version's history row.
- It also fails if the Approval section does not set where the plan is stored, who receives it, and who may change it. Its test proves each.
