# NE-2.5.3: DDoS Protection Monitoring and Alerts

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-24, on the demo clock |
| Story | [NE-2.5](https://github.com/jessestarkey/Kestrel/issues/389) |
| Issue | [#392](https://github.com/jessestarkey/Kestrel/issues/392) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-153](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-5(3) |

## What Was Done

Splunk detections raise floods from outside at the hubs, floods sent from inside KESTREL, spoofed source addresses discarded, the edge's ceilings reached, and storm control shutting a data center port.

Each alert names its direction, so the response starts with DISA and the CSSP for an outside flood, and with the owning team for an inside one. The network posture dashboard charts flood events by source segment.

## Artifacts

| Artifact | Kind |
|---|---|
| [The denial-of-service detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ddos.yaml) | Real, in this repository |
| [The network posture dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/network-posture.yaml) | Real, in this repository |
| [The denial-of-service check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ddos.py) | Real, in this repository |

## How It Was Verified

- The denial-of-service check confirms a detection covers each of the five conditions.
- The Splunk render check confirms the detections are in the generated apps.
