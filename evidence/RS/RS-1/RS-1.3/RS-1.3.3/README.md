# RS-1.3.3: Exercise Findings and Plan Update Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [RS-1.3](https://github.com/jessestarkey/Kestrel/issues/1210) |
| Issue | [#1213](https://github.com/jessestarkey/Kestrel/issues/1213) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-2027-138](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-3(3) (full), IR-3(2) (full) |

## What Was Done

Every exercise finding now becomes an item in the improvement register, which real incidents' lessons-learned findings share. Each item names its exercise, the finding, and the specific runbook, IRP section, detection, plan, or design it changes. It carries an owning team, an opened and a due date, and a status, and a closed item records the change that closed it. Each item is also a Jira issue on the owning team's own backlog.

The register yields four measures: items open, items overdue, the oldest item's age, and the closure rate over 90 days. Each is split between exercise and incident items. The security operations dashboard shows them from a lookup render.py builds, and the ISSM reports them monthly. Successive exercises therefore show whether response is improving. No exercise has run yet, so the register holds no items.

## Artifacts

| Artifact | Kind |
|---|---|
| [The improvement register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/improvements.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_improvement.py) and its test | Real, in this repository |
| [The improvement lookup](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/lookups/kestrel_improvements.csv) and [the dashboard panel](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/security-operations.yaml) | Real, in this repository |
| [IRP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#7-response-performance-metrics-and-continuous-improvement) | Real, in this repository |

## How It Was Verified

- The check confirms each item comes from a scheduled exercise or an incident record, and aims at a target that exists for its kind. It also confirms each has a team owner and dates in order, and records its closing change once closed.
- Its test first proves a valid item passes. It then rejects an item from an exercise never scheduled, one aimed at a missing IRP section, one owned by a person, one due before it opened, and a closed item with no closing change.
