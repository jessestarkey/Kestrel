# NE-3.9.1: PNT Signal Profiling and Spoofing/Jamming Indicator Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [NE-3.9](https://github.com/jessestarkey/Kestrel/issues/473) |
| Issue | [#474](https://github.com/jessestarkey/Kestrel/issues/474) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-184](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(13) (partial) |

## What Was Done

The PNT register now profiles each aircraft's GNSS signal and solution quality and turns a departure into an indicator. The manufacturer's delivery defines what the receiver reports and how the station writes it. Every 60 seconds each station writes a PNT record for each aircraft on its datalink, on the same path as its link health records. The record carries the satellites used, the dilution of precision, the carrier-to-noise level and spread, the gain control level, and any position, velocity, or clock jump.

A nightly Splunk report keeps each aircraft's percentiles over 30 days of flight. It leaves out any day that drew a PNT finding not closed as explained. Nine indicators hold each record to its own aircraft's profile with a margin, such as a carrier-to-noise level 6 dB below its first percentile. An aircraft with under 20 flight hours of records is held to the register's defaults until its profile forms. The receiver's own jamming and spoofing flags raise an indicator without a profile. Nothing reconfigures the receiver, and the station reads only its standard status output.

Items to confirm on a live system:
- That the station writes the PNT records with the fields and units the delivery names.
- The defaults against the first month of each aircraft type's records, before any aircraft's own profile forms.

## Artifacts

| Artifact | Kind |
|---|---|
| [The PNT register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/pnt.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_pnt.py), with its test | Real, in this repository |
| [The GNSS signal profile report](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/reports/ot-profiles.yaml) and [the PNT detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/pnt.yaml) | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), PNT integrity monitoring | Real, in this repository |
| [The manufacturer's PNT status records delivery](delivery-pnt-status-records.md) | Notional, a delivery from an outside party |
| Each aircraft's profile and its PNT records | Notional, would exist in a live system |

## How It Was Verified

- The check confirms each indicator reads a low percentile when it alerts below and a high one when it alerts above.
- It confirms the report computes every percentile, keeps 30 days, and leaves out unexplained days.
- It confirms the signal detection applies every margin and default as the register sets them, falls back below 1,200 records, and raises the receiver's flags.
- Its test rejects 25 broken setups, among them a changed margin, a percentile the report never computes, and a report that keeps unexplained days.
