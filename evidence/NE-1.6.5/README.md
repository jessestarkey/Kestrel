# NE-1.6.5: Zone-to-Zone Data Flow Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | [NE-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | The Security Team, with Fleet Operations |
| Approved by | The Configuration Control Board, under the detection content process, in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(21) (partial), AC-4 (partial) |

## What Was Done

Two Splunk detections watch the ground segment's flows. The first reads every session logged at a conduit or at the DMZ, and raises any that matched no conduit rule, was denied, carried a control system application outside the station's own conduits, or joined an OT zone to IT directly. The second raises the Guardian sensors' learned behavior alerts for a new link, a new node, a new function code, or an unknown protocol. Inside a zone no firewall sees the traffic, so these alerts are its only record.

The zone model names both detections and the alerts they read. The check fails when a conduit rule or hub rule is missing from the first detection, or when an alert type the model watches has no detection.

## Artifacts

| Artifact | Kind |
|---|---|
| [`ot-conduits.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ot-conduits.yaml), both detections | Real, in this repository |
| [The rendered detection app](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/default/savedsearches.conf) | Real, in this repository |
| [`ot-zones.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-zones.yaml) | Real, in this repository |
| [The zone model check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_zones.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_ot_zones.py) | Real, in this repository |
| The Guardian sensors' events in the `ot` index | Notional |

## How It Was Verified

- `render.py` writes both searches and `render.py --check` passes.
- The zone model check confirms the first detection names all 13 conduit and hub rules, and that every Guardian alert type is read.
- Its test rejects a renamed rule the detection does not name, and an alert no detection reads.
- The Guardian alert identifiers were read from Nozomi Networks' technical documentation. The Splunk sourcetype for the Guardian events is a confirm item for a live system.
