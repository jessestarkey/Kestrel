# RC-3.6.2: Reconstitution Validation and Return to Service

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-08-31, on the demo clock |
| Story | [RC-3.6](https://github.com/jessestarkey/Kestrel/issues/2788) |
| Issue | [#2790](https://github.com/jessestarkey/Kestrel/issues/2790) |
| Performed by | Platform Team, with Fleet Operations |
| Approved by | Configuration Control Board, through CP version 1.0 |
| Controls supported | CP-10 (partial) |

## What Was Done

SABER 2.0 added this activity after the ATO decision. KESTREL's return-to-service checks were set when the CP was approved on 2028-09-11. Section 3's known state requires each restored system's image and configuration to match their signed baselines and a compliance scan to pass under the CMP before it returns to service. Every credential it held is rotated if an incident led to the restore.

Fleet equipment is handed back jointly with Fleet Operations' operations lead.

Kendra Voss, ISSO, outside the work, verified this record against its artifacts on 2030-08-31, reading each cited file and plan section, as standing term A14 requires.

## Artifacts

| Artifact | Kind |
|---|---|
| [The CP](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 3 | Real, in this repository |
| [The restore testing strategy](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/restore-testing.yaml) | Real, in this repository |
