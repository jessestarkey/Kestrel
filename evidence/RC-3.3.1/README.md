# RC-3.3.1: Full-Scale Disaster Recovery/Failover Exercise

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-31, on the demo clock |
| Story | [RC-3.3](https://github.com/jessestarkey/Kestrel/issues/1328) |
| Issue | [#1329](https://github.com/jessestarkey/Kestrel/issues/1329) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-159](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-4 (partial), CP-4(1), CP-4(2), CP-9(6) |

## What Was Done

The full-scale exercise is planned, not yet performed. It cannot run until US Gov Arizona holds the rebuild prerequisites, which POAM-2028-002 builds by 2029-02-28. That item's third milestone rebuilds one spoke there as a rehearsal for the IATT's condition C2, and does not count as this exercise. The first exercise is planned for 2029-05-14 to 2029-05-17, and its cycle closes by 2029-06-30.

The plan fails over every system staged at the alternate site, and rebuilds the repository, its runners, one mission team's prod spoke, and Platform Prod's vault and registry in Arizona. The stations take part on the simulator. The people who would staff a real activation run it from the alternate site's privileged access workstations, and the mission runs there for 8 hours before failback.

Success follows the business impact analysis. Each 4-hour system is in service within 4 hours with at most 15 minutes lost, and failback loses nothing from the operating period. Every measurement goes to the objective validation register. The CP's Section 5 now states the plan, and the parent organization confirmed the window.

## Artifacts

| Artifact | Kind |
|---|---|
| [The exercise register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/exercises.yaml), full-scale section, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/check_exercises.py), with its test | Real, in this repository |
| [CP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan#5-restoration-testing-and-manualdegraded-mode-fallback), failover exercises | Real, in this repository |
| [The exercise window confirmation](delivery-exercise-window.md) | Notional |
| The exercise and its measurements, from 2029-05 | Notional, after POAM-2028-002 completes |

## How It Was Verified

- The check confirms the exercise is planned after POAM-2028-002 completes, runs from the alternate site, fails over every staged system, and includes failback.
- It confirms the success criteria hold the analysis's recovery times and points, and the CP states the window and that the rehearsal does not count.
- Its test rejects 19 broken copies, including an exercise before the prerequisites and one without failback.
