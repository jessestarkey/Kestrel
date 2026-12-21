# RS-2.5.3: Automated Escalation Routing and Paging

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-2.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial) |

## What Was Done

A scored incident now pages its route with no one deciding each time. Severity 1 pages the on-call analyst, the backup ISSO, the ISSM, and the affected team's lead at once, at any hour, with a 15-minute window. Severity 2 pages the analyst, the ISSM, and the team lead with a 30-minute window. Severity 3 pages the analyst in business hours, and severity 4 waits in the Security Team queue.

An unacknowledged page escalates on its own. Severity 1 adds the program manager after 15 minutes, and severity 2 adds the backup rotation after 30. After two windows the CSSP's watch officer calls the analyst on the secure phone. The page builder's route tool selects the team lead from the record's team, and an unknown team pages the ISSM.

Each route runs over the channels Incident Notification Channel Configuration fields, so no new alerting path was built.

Items to confirm on a live system:
- That a test page at each severity follows its route and escalation, recorded on this record, and again after any roster or paging service change.

## Artifacts

| Artifact | Kind |
|---|---|
| [The notification register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/notification.yaml), routes | Real, in this repository |
| [The page builder and route tool](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/page.py) | Real, in this repository |
| [IRP Section 2](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#2-incident-classification-severity-and-escalation-triggers), paging | Real, in this repository |
| [The paging service's escalation policies](../RS-1.5.1/delivery-paging-service.md) | Notional |

## How It Was Verified

- The notification check confirms every severity has a route matching the IRP, every target and step names a rotation, no step comes before its window, and severities 1 and 2 escalate at least twice.
- Its test rejects a route leaving out the ISSM, an unknown target, an early escalation, and severity 1 escalating only once.
