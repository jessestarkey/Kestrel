# RS-2.2.3: SIEM-Based Investigation Workbench Usage

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-2.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial) |

## What Was Done

Responders work from the KESTREL Investigation Workbench in Splunk Enterprise Security rather than a second platform. They enter an entity and the incident's window. The panels show every record naming the entity on one UTC clock, what it reached, an hourly count by index, and the findings that name it.

A last panel lists the query sets each runbook opens first, from a lookup render.py builds, so a less experienced responder starts with the right questions. Every runbook in the runbook register names its sets.

The timeline searches every index except the fleet index, which Fleet Operations works with the analyst. The workbench is limited to named readers, since the timeline shows any record in the estate.

Closing PLAT-1219 rests on the same investigation design. IRP Section 5 now records each Confluence threat model asset's containment disposition, with the approver and the manual containment for a prohibited asset. The containment register writes that disposition to Assets, and enrichment copies it onto each record.

## Artifacts

| Artifact | Kind |
|---|---|
| [The workbench dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/investigation-workbench.yaml), rendered as a form | Real, in this repository |
| [The investigation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/investigation.yaml) and [The investigation check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_investigation.py) and its test | Real, in this repository |
| [The containment register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/containment.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_containment.py) and test | Real, in this repository |
| The workbench populated during an incident | Notional, would exist in a live system |

## How It Was Verified

- The investigation check confirms the workbench takes the entity and window as inputs, reads the timeline and relationship macros, and is limited to readers, and that every runbook opens a set.
- The views check confirms every lookup and index the workbench reads is defined. The containment check confirms IRP Section 5 lists all 19 assets with their dispositions.
