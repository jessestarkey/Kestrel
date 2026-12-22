# DE-1.8.1: Identity Audit Record Coverage Confirmation and Review

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-2 (partial), AU-6 (partial) |

## What Was Done

The identity threat detection register lists nine record classes: three authentication classes, two directory change classes, entitlement grants, consents, privileged operations, and identity risk. Each names its sources and the search that shows it is present.

Two detections raise a class that falls silent, one after a day and one after a week for the rarer classes. Each runs the class's search word for word. Entra ID Protection's four risk categories now reach Splunk through a new source, at no added volume. A weekly report shows each class's volume and failures for the Security Team's review.

## Artifacts

| Artifact | Kind |
|---|---|
| [The identity threat detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/identity-events.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_identity_detection.py), with its test | Real, in this repository |
| [The coverage detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/identity-coverage.yaml) and [the weekly review report](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/reports/identity-review.yaml) | Real, in this repository |
| [The source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml), identity-risk, and [the logging root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/logging/kestrel.auto.tfvars) | Real, in this repository |
| [AMP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access) | Real, in this repository |

## How It Was Verified

- The check confirms every class reads only tables its sources collect, and that its silence detection runs its search in the right window.
- The logging test refuses a configuration that drops the risk categories.
