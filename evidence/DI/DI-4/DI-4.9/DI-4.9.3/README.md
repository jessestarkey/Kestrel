# DI-4.9.3: Enhanced Monitoring for Unpatchable Assets

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [DI-4.9](https://github.com/jessestarkey/Kestrel/issues/272) |
| Issue | [#275](https://github.com/jessestarkey/Kestrel/issues/275) |
| Performed by | Security Team, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-183](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

Three Splunk detections now watch each unpatchable asset more closely than the fleet. They run every five minutes and go to the fleet operations watch at high or critical severity.

- Any threat match on the asset's conduit rules, of any severity, at critical.
- Any refused session to or from the asset's zone.
- Any Guardian sensor alert in the zone, of any type.

The fleet's own detections raise only critical and high threat matches and the four learned-behavior alert types, every 15 minutes. The register records both sets of values, and the check fails on any that is not tighter. The searches return nothing today, since the workstation is not connected.

## Artifacts

| Artifact | Kind |
|---|---|
| [The unpatchable asset detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ot-unpatchable.yaml) | Real, in this repository |
| [The unpatchable asset register](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/unpatchable.yaml), monitoring | Real, in this repository |

## How It Was Verified

- The check confirms each detection names the asset's zone or every one of its conduit rules, runs every five minutes, and goes to the fleet watch.
- It confirms the register's monitoring is tighter than the fleet's on every measure, and its test rejects a detection that filters severities.
