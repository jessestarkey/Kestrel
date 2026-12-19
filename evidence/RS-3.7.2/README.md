# RS-3.7.2: Improvement Implementation Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-3.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial) |

## What Was Done

Every lessons-learned finding now becomes an item in the improvement register, aimed at the runbook, detection, control, plan, IRP section, or design it changes. Each item is a Jira issue on the owning team's own backlog rather than a security-only list, so the fix is planned with the team's other work. An architecture finding is owned by the PMO ISSE.

The security operations dashboard reports closure rate and item age beside the detection and response measures, from a lookup render.py builds from the register. The ISSM reports the same measures monthly. No severity 1 or 2 incident has occurred, so the register holds no items yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The improvement register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/improvements.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_improvement.py) and its test | Real, in this repository |
| [The dashboard panel](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/security-operations.yaml) | Real, in this repository |
| [IRP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#7-response-performance-metrics-and-continuous-improvement) | Real, in this repository |

## How It Was Verified

- The check confirms each incident item names an incident record key, a target that exists, a team owner, and dates in order, and that an architecture finding is owned by the PMO ISSE.
- Its test rejects an item owned by a person, an architecture finding kept by the Security Team, an item due before it opened, and a closed item with no closing change.
