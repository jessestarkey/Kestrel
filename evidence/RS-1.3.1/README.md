# RS-1.3.1: Tabletop Exercise Planning and Facilitation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-3 (full) |

## What Was Done

The exercise program is now a register the IRP points to. The response team runs two tabletops a year, one with an aircraft or ground segment scenario and one with an AI scenario. The ISSM, or an ISSO the ISSM names, facilitates without also playing a responder.

Two scenario packets are written. The first has a ground control station's maintenance session reaching the station's network during a sortie, raised by the ground segment credential and conduit detections. It forces the airborne containment rule, the AO notification, and the CSSP's authority to act alone. The second has a prompt injection in a retrieved partner report steering the mission-planning agent outside its scope, walked through the prompt injection and agent misuse runbooks. It forces the decision to suspend an agent during a mission, the partner notification, and the governance board's timing.

The incident lead, the on-call analyst, the CSSP, and the owning team's lead sit at every tabletop. The government AO's representative and the PSO join the first, and program counsel the second, so each sits at least one each year. Fleet systems take part only by discussion. Every decision the room cannot reach becomes a finding in the improvement register. The first tabletop opens on 2028-12-01 and is due by 2029-03-31, and the second runs between 2029-06-01 and 2029-09-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The exercise program](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/exercises.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_improvement.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/test_check_improvement.py) | Real, in this repository |
| [IRP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#7-response-performance-metrics-and-continuous-improvement) | Real, in this repository |
| Each tabletop's attendance and notes | Notional, would exist in a live system |

## How It Was Verified

- The check confirms each year's tabletops cover both scenario kinds and seat the core roles, the AO's representative, the PSO, and counsel. It confirms each packet rehearses an incident type the IRP lists, names detections and runbooks that exist, forces a decision, and, for AI, pairs two AI incident types.
- Its test rejects a year with no AI tabletop or without the PSO, a tabletop without the CSSP, a cycle due before it opens, an unknown incident type, an AI packet with one type, and a missing runbook or detection.
