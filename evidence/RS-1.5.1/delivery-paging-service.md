# Delivery: The Paging Service's Rotations, Escalation Policies, and Page API

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery would plausibly contain, so the activities that waited on it can be built.

| Field | Value |
|---|---|
| Party | The paging service, under contract C33 and agreement KESTREL-SVC-2027-01 |
| Delivered | KESTREL's account with the rotations and escalation policies in `infra/response/notification.yaml`, and its page API's request fields (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team (ISSM), Marcus Oyelaran |
| Unblocks | RS-1.5.1, RS-1.5.2, RS-2.5.3 |

## What Was Delivered

The Security Team sent the service its rotations and routes from the notification register. The service configured KESTREL's account and returned three items.

First, the rotations. The primary, backup, and escalation rotations and the team lead group exist with the weekly handover the team register sets. Each member registered a government device for push, text message, and voice.

Second, the escalation policies. One policy exists for each of severities 1 to 3, named by its routing key. Each pages its targets at once, re-sends an unacknowledged page, calls by voice after half the window, and escalates at each step the register sets. Severity 4 has no policy, since it pages no one.

Third, the page API. A page carries the routing key, a deduplication key, a severity, and a short summary. The service confirmed that a repeat with the same deduplication key does not page twice, and that it stores no field beyond these.

## What It Allows KESTREL to Build

- The channels, rotations, and acknowledgment behavior (RS-1.5.1).
- Splunk SOAR's notify step, which posts each page over F29 (RS-1.5.2).
- The routing of each severity to its policy, with re-escalation (RS-2.5.3).

## Limits and Open Terms

- The request fields are the service's. A change to them is checked against KC-90 before SOAR's notify step is changed.
- Each test page sent through the live account is recorded on the evidence record for Incident Notification Channel Configuration.
