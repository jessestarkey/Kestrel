# NE-3.8.3: Anomaly Alerting and Operator Notification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [NE-3.8](https://github.com/jessestarkey/Kestrel/issues/468) |
| Issue | [#471](https://github.com/jessestarkey/Kestrel/issues/471) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-184](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(5) (partial) |

## What Was Done

Four Splunk detections now raise every departure from a site's profile to the fleet operations watch. That queue shows on the site's operations console, which the shift lead watches, and pages the Security Team's on-call analyst at the same time.

- An unlearned link, node, function code, or protocol, from the existing conduit detection, which now carries process context and goes to the watch.
- A process variable, value, or flow of values outside Guardian's learned process profile.
- A conduit conversation whose hourly sessions or bytes left its 28-day profile.
- A periodic conversation that went silent for an hour.

Each finding names the deviating conversation and the process its zone pair carries, such as the command uplink or launch and recovery sequencing. It also says whether the weekly maintenance window was open. Every rule is read-only, and its records sit in the ot index, so SOAR takes no action. No alert drops a session, shuts a port, or isolates a device.

Items to confirm on a live system:
- The field names the Nozomi add-on gives the process alerts, which the rules read as type_id, src_ip, dest_ip, and protocol like the network alerts.
- That the operations console at each site shows the watch's findings to the shift lead.

## Artifacts

| Artifact | Kind |
|---|---|
| [The baseline detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ot-baseline.yaml) and [the conduit detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ot-conduits.yaml) | Real, in this repository |
| [The profile register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-profiles.yaml), alerting, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_profiles.py), with its test | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), the alerts | Real, in this repository |

## How It Was Verified

- The check confirms each alerting detection exists, goes to the fleet watch, and writes nothing.
- It confirms each one names the conversation, every process the register gives a zone pair, and the zone model's maintenance window.
- It confirms each process context names a zone pair an active conduit joins, and that the process detection reads every process alert.
- Its test rejects an alert routed away from the watch, a detection that writes, and a conduit alert without process context.
