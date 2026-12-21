# RS-3.3.2: Human Approval Workflow Routing to OT/Plant Operations Personnel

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

Approval requests now go to the people who hold the flight at that moment, the operations lead or the shift lead at that site. A request carries the incident record, the asset, the action, its runbook procedure, and whether an aircraft is airborne. It reaches them three ways at once.

First, the incident lead calls the site's operations cell on its recorded operations line, which is staffed whenever an aircraft is airborne. Second, the request is posted to the fleet operations watch, which the operations console shows. Third, the operations lead is paged. If nobody answers within 10 minutes, the action stays held, and the incident lead escalates to the Fleet Operations lead and then the PM.

`fleet_approval.py` gives the incident lead the answer for an asset and state. It prints whether the action is prohibited, needs approval, or is Fleet Operations' own, with the deadline and the procedure. An unknown device always comes back as needing approval.

Items to confirm on a live system:
- That each site's operations line is recorded, and the operations lead's pager is reachable from the incident record.

## Artifacts

| Artifact | Kind |
|---|---|
| [The fleet containment ratings](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/fleet-containment.yaml), routing section | Real, in this repository |
| [The approval tool](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/fleet_approval.py), with its test | Real, in this repository |
| [IRP, Section 5](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#5-containment-authorities), fleet and ground segment actions | Real, in this repository |

## How It Was Verified

- The fleet containment check confirms the routing names its approvers, path, escalation, and record, and that IRP Section 5 gives the same 10-minute deadline.
- The tool's test confirms a station in flight is refused, an unknown device needs approval, and an unanswered request stays held.
