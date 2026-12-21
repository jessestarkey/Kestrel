# RS-3.3.3: Pre-Approved Manual Containment Runbook

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-3.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4(3) |

## What Was Done

The manual containment runbook has one procedure for each rated asset, eight in all. Each step names who takes it and the safe state that must hold before it runs. A station is isolated only after every aircraft it controls is handed to another station or recovered.

Each procedure also names the degraded mode the site runs in and how the isolation is undone. For example, a datalink terminal is re-keyed before it carries traffic again, and a conduit cut lasts 4 hours unless renewed. The operations lead pre-approved every procedure during planning, so an incident decides only whether to start one.

The procedures are rehearsed only by discussion or on the simulator, as the exercise program allows for fleet systems. IRP Section 5 and its appendix now point to the runbook, which is reviewed each year.

Items to confirm on a live system:
- The operations lead's signed pre-approval, dated when the board records it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The manual containment runbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/fleet-runbook.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_fleet_containment.py), with its test | Real, in this repository |
| [IRP, Section 5 and the Appendix](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#5-containment-authorities) | Real, in this repository |
| The operations lead's signed pre-approval | Notional |

## How It Was Verified

- The fleet containment check confirms every asset has a procedure, every step names its safe state, and every procedure names its degraded mode and restore.
- It confirms the runbook is pre-approved and rehearsed only by discussion or simulator.
- Its test rejects a step with no safe state, a procedure with no degraded mode, and rehearsal on a live station.
