# RS-1.5.2: Monitoring Platform and Event Streaming Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-1.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-6(1) (full) |

## What Was Done

A declared incident now reaches a responder with no person relaying it and nothing sent by mail. The path has three legs. Enterprise Security sends each finding to Splunk SOAR through the existing Send to SOAR action. SOAR's declare step opens or joins the incident record through Jira Service Management's API, with mail intake off on the Security Incidents queue. SOAR's notify step then pages the route the record's severity selects.

Only the security monitoring platform in the data center calls the paging service, over F29, which is the one source the rule f29-paging admits. A page therefore still goes out when the service desk or the circuits to the cloud are down. In that case SOAR pages at once under its container ID as a provisional incident ID, and the record takes that ID when the service desk returns.

The new page builder is what the notify step runs. It copies only the record's key and severity into a page, with a routing key and a deduplication key built from those two, so the page meets KC-90. It refuses an ID that carries any other text.

Two new detections watch the path. One raises a failed handoff to the service desk, and the other a page that could not reach the paging service, which the CSSP sees through the forwarded telemetry.

Items to confirm on a live system:
- That mail intake is off on the Security Incidents queue.
- That SOAR's handoff and page events reach the app index.

## Artifacts

| Artifact | Kind |
|---|---|
| [The notification register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/notification.yaml), integration and page sections | Real, in this repository |
| [The page builder](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/page.py) | Real, in this repository |
| [The notification path detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/incident-notification.yaml) | Real, in this repository |
| The Splunk SOAR notify step and its paging service asset | Notional, would exist in a live system |

## How It Was Verified

- The notification check builds a page from a record full of other content and confirms only the ID and severity leave. It also confirms a provisional page carries the SOAR ID, and the agreement, KC-90, and rule f29-paging agree.
- Its test confirms routing by team and business hours, and rejects a leg that moves an incident by mail, mail intake left on, and a paging leg with no failure path.
- The Splunk render and its checks pass with the two detections.
