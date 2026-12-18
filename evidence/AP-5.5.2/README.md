# AP-5.5.2: Inventory Drift Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-8(3) (partial) |

## What Was Done

The deployment inventory compares what runs with what Certification to Field approved. A version never certified, or a workload with no application record, goes to the Security Team as an incident under the IRP. An authorized version in the wrong spoke, or a fielded release with nothing running, goes to the owning team through the change process.

Drift fails the job, and Splunk raises it. Drift is never closed by changing the certified record.

## Artifacts

| Artifact | Kind |
|---|---|
| [The drift rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/deployments.yaml) and [the comparison](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/deployments.py) | Real, in this repository |
| [The Splunk detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/runtime-audit.yaml) | Real, in this repository |
| The drift findings and their incident or change records | Notional, would exist in a live system |

## How It Was Verified

- The inventory test confirms each of the four drift classes is raised with its route, and that a record not yet fielded but running is unauthorized.
