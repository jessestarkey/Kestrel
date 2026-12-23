# AI-9.4.2: Abuse Finding Escalation and Response Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-9.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Kendra Voss, ISSO, with Marcus Oyelaran, ISSM |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(12) (partial) |

## What Was Done

Three aggregate patterns escalate to the Security Team. They are three detectors on one principal in a day, three detectors across two of one team's principals, and verdicts on five of seven days.

Each finding names the IRP runbook it starts from: AR-04 for extraction, AR-05 for withheld outputs, and AR-03 otherwise. Its drilldown carries the principal's query history, refusals, and withholds.

The finding lands in the Security Team's on-call queue, which the CSSP sees through forwarded telemetry. The analyst declares the incident under IRP Section 2.

Items to confirm on a live system:
- That the CSSP's view of forwarded notables includes the three abuse rules.

## Artifacts

| Artifact | Kind |
|---|---|
| [The abuse monitoring register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/ai-abuse.yaml), escalation and handoff | Real, in this repository |
| [The abuse detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ai-abuse.yaml) | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), production abuse monitoring | Real, in this repository |

## How It Was Verified

- The check confirms each pattern names a detection with its severity, every runbook is one the IRP holds, and the queue exists.
- The Splunk check confirms each detection has its schedule, suppression, and drilldown.
