# DE-1.7.2: OT/ICS-Aware Anomaly Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [DE-1.7](https://github.com/jessestarkey/Kestrel/issues/1113) |
| Issue | [#1115](https://github.com/jessestarkey/Kestrel/issues/1115) |
| Performed by | Security Team, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-174](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

Four Splunk detections now read the ground segment's normalized records beside the activity around them. The OT telemetry register names their file, their queue, and the records each may join.

- A change on a ground segment device by an account with an identity finding that day.
- A protocol alert on a device followed within the hour by a change on the same device, listed with any other finding on that device.
- Sign-in failures across three or more devices from one source, with the source's network segment.
- A sign-in accepted from an address in no zone of that site.

Every rule is read-only and goes to the fleet operations watch. Its records are in the ot index, so SOAR takes no action on it. The CSSP sees the findings through the copy of every index it already receives, and triages them under the existing anomaly workflow, so no new delivery was needed.

Items to confirm on a live system:
- That the stations' sign-in records name the source address, once the fleet integrates.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT anomaly detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ot-anomaly.yaml) | Real, in this repository |
| [The OT telemetry register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-telemetry.yaml), detection content, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_telemetry.py), with its test | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), OT anomaly content | Real, in this repository |

## How It Was Verified

- The check confirms every rule over the normalized records compares only schema fields and names only schema event types and actions.
- It confirms each rule writes nothing, goes to the fleet watch, and reads a joined record beside the OT ones.
- Its test proves five broken copies of the detections are rejected.
