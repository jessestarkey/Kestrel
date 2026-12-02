# DE-3.1.3: Detection/Correlation Rule Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-02, on the demo clock |
| Story | [DE-3.1](https://github.com/jessestarkey/Kestrel/issues/1177) |
| Issue | [#1180](https://github.com/jessestarkey/Kestrel/issues/1180) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-6 (partial), AU-6(1) (full), AU-6(3) (full), AU-6(5) (partial), SI-4(12) (partial) |

## What Was Done

Every detection raises an Enterprise Security finding with its severity, its queue already decided, and a drilldown search that brings back the records that produced it. Each severity has a suppression window, so a repeat for the same entity within it does not raise a second finding. Critical and high findings go to the on-call analyst, medium and low to triage, and informational ones to the weekly detection review.

The platform's own health detections are the first: an indexer that is not up, and a forwarder whose output queue is filling. Detection logic for threats is written by DE-1.3 in the same folder. Paging, ticketing, and other actions a finding may take on its own come with DE-3.1.4 in Phase 2.

## Artifacts

| Artifact | Kind |
|---|---|
| [The routing file](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/routing.yaml) and [the platform health detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/platform-health.yaml) | Real, in this repository |
| [The rendered correlation searches](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/default/savedsearches.conf) | Real, in this repository |
| [The platform check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check.py) and [its test of broken setups](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check.py) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| [Decision CCB-2027-020](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Findings in Enterprise Security's queue | Notional, would exist in a live system |

## How It Was Verified

- The check confirms every detection has a routed severity, an allowed security domain, a schedule, suppression fields, and a drilldown that returns records, and every severity routes to a defined queue.
- Its test rejects a severity with no routing, a detection with no drilldown or suppression fields, and a severity routed to no queue. They run in the Validate infrastructure workflow.
