# RS-1.4.2: Security Contact Information Review and Update Cadence

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-1.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-7(2) (partial) |

## What Was Done

The ISSM reviews every contact in the contact register each quarter, and whenever a member joins or leaves the Security Team's rotation, a provider is added or removed, or a role address changes. KESTREL reviews more often than the SADD's semiannual floor because its own design intent says quarterly.

Each review sends a test message to every address on every record, since a valid record can still route to an empty list. The review records who answered each message, and a record whose address reaches nobody is fixed that day. The first review is due by 2029-03-31, and the next review must always fall after the demo clock.

## Artifacts

| Artifact | Kind |
|---|---|
| [The contact register's review terms](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/contacts.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_contacts.py) and its test | Real, in this repository |
| [IRP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#3-reporting-notification-and-external-communications) | Real, in this repository |
| Each review's test messages and answers | Notional, would exist in a live system |

## How It Was Verified

- The check confirms the review runs at least quarterly and on a rotation change, requires a test message, records an answer from every address on every record, and falls next after the clock and within one interval of the last.
- Its test rejects a semiannual review, a review with no test message, one no rotation change triggers, a review where an address went unanswered, and a next review on or before the clock.
