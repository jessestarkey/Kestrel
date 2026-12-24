# NE-3.9.2: Cross-Source PNT Consistency Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [NE-3.9](https://github.com/jessestarkey/Kestrel/issues/473) |
| Issue | [#475](https://github.com/jessestarkey/Kestrel/issues/475) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-184](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(13) (partial) |

## What Was Done

Two Splunk detections now compare GNSS with an independent reference. The first reads each aircraft's PNT record, where its navigation system reports the divergence between its GNSS and inertial solutions. Beside each divergence it reports the bound its own error model predicts. A divergence beyond the bound is an indicator, so KESTREL reads the tolerance from the aircraft rather than deriving it. A spoofer that drags the position too slowly to trip a jump threshold still shows here, since the aircraft's own motion does not follow it.

The second reads each station's time record. The station compares its GNSS time with the site's SyncServer holdover reference within 1 ms, and with the data center's SyncServer within 5 ms while the conduit is up. The site reference is close and holds over on its own oscillator. The data center's sits far from any local interference but adds the conduit's delay. The comparison follows the approach of CISA's Epsilon tools, which test a receiver's position, velocity, and clock for inconsistency.

However, the site reference takes its own GNSS input, so a spoofer slow enough to stay inside its disciplining could move both clocks together. The data center comparison is the check on that, and it is unavailable while the conduit is down.

Items to confirm on a live system:
- That each aircraft type's navigation system reports its divergence bound as the delivery describes.
- Whether the site SyncServer offers its own GNSS interference detection, which would add a third check on the site's time.

## Artifacts

| Artifact | Kind |
|---|---|
| [The PNT register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/pnt.yaml), cross-source checks, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_pnt.py), with its test | Real, in this repository |
| [The PNT detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/pnt.yaml) | Real, in this repository |
| [The time register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/time.yaml), the data center's SyncServer | Real, in this repository |
| [The manufacturer's PNT status records delivery](../NE-3.9.1/delivery-pnt-status-records.md) | Notional, a delivery from an outside party |

## How It Was Verified

- The check confirms the divergence detection compares each GNSS solution with the bound the aircraft reports.
- It confirms the time detection applies each reference's tolerance, and that each reference exists in the time register or the zone model.
- Its test rejects a divergence compared with a fixed value, a changed tolerance, and a reference the time register lacks.
