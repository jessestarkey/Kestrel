# RC-3.6.1: Prioritized System Restoration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-08-31, on the demo clock |
| Story | [RC-3.6](https://github.com/jessestarkey/Kestrel/issues/2788) |
| Issue | [#2789](https://github.com/jessestarkey/Kestrel/issues/2789) |
| Performed by | Platform Team, with Fleet Operations |
| Approved by | Configuration Control Board, through CP version 1.0 |
| Controls supported | CP-10 (partial) |

## What Was Done

SABER 2.0 added this activity after the ATO decision. KESTREL's restoration order was set when the CP was approved on 2028-09-11. Section 3 assigns each system a recovery tier and objective, and systems are restored tier by tier. After an incident, no restore starts until the IRP's clean-state gate approves its source.

Every restore test and failover exercise records how long each restore took against its objective, and a missed objective is a finding for the next CP revision.

Kendra Voss, ISSO, outside the work, verified this record against its artifacts on 2030-08-31, reading each cited file and plan section, as standing term A14 requires.

## Artifacts

| Artifact | Kind |
|---|---|
| [The CP](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Sections 3 and 5 | Real, in this repository |
| [The restore testing strategy](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/restore-testing.yaml) | Real, in this repository |
| [The eradication register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/eradication.yaml) | Real, in this repository |
