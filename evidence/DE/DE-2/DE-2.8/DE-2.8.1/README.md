# DE-2.8.1: OT/Legacy Protocol Telemetry Collection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [DE-2.8](https://github.com/jessestarkey/Kestrel/issues/1172) |
| Issue | [#1173](https://github.com/jessestarkey/Kestrel/issues/1173) |
| Performed by | Security Team, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-166](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial) |

## What Was Done

The OT telemetry register now names every passive input from the ground segment, and each reaches Splunk without placing traffic on a site network. The Guardian sensors report to the Central Management Console in the IT/OT DMZ. The Nozomi Networks Universal Add-on on the heavy forwarders polls the console over HTTPS.

The ground-segment source had described the console pushing its own Splunk output. Nozomi documents the add-on as a pull from the console, so the source now says so. The stations and the site appliances send their own audit logs to the DMZ relays, as a second source named ground-segment-hosts.

Splunk sources.yaml sat at its 480 GB limit. The 5 GB DE-2.8 already held was split, 3 GB for the sensor alerts and 2 GB for the host logs, so the total stays at 480 GB. The sensor estimate fell because the console forwards alerts and asset changes, not every session.

Items to confirm on a live system:
- That the Central Management Console sits in the DMZ relay range, and that the heavy forwarders reach it under the rule base and the PPSM.
- That the add-on installed on the heavy forwarders meets its stated Common Information Model requirement on the Splunk version in use.
- The daily volume from each operating site against the 3 GB and 2 GB estimates.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT telemetry register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-telemetry.yaml), its inputs section | Real, in this repository |
| [The Splunk source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml), the ground-segment and ground-segment-hosts sources | Real, in this repository |
| [The timestamp register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/timestamps.yaml) | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), OT telemetry | Real, in this repository |
| The add-on, the console, and the relays at each operating site | Notional, would exist in a live system |

## How It Was Verified

- The OT telemetry check confirms every input is passive, maps to a Splunk source of DE-2.8, and has its props stanza.
- Its test rejects 13 broken registers and accepts the real one.
- The timestamp check, the Splunk render check, and the Splunk source checks pass with the total at 480 GB.
