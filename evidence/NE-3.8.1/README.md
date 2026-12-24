# NE-3.8.1: Passive Network Baseline Profiling

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [NE-3.8](https://github.com/jessestarkey/Kestrel/issues/468) |
| Issue | [#469](https://github.com/jessestarkey/Kestrel/issues/469) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-184](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(13) (partial) |

## What Was Done

The profile register now defines how each operating site's normal traffic is learned, in two layers. First, each Guardian sensor learns the site's nodes, links, protocols, and function codes, and the process values its decoders read. Guardian's two-phase switching keeps each zone learning until Fleet Operations and the Security Team switch it to protecting together. Second, a weekly Splunk report profiles each conduit conversation's hourly sessions and bytes over 28 days. That gives the message rates and periodicity the sensors' learned objects do not record.

A profile covers a full operational cycle. Its window runs at least 28 days, and it stays open until it has held a day shift, a night shift, a launch and a recovery, a maintenance window, and a 90-day credential rotation. The bench profile was learned on the spares and is never copied to a site. Both operating sites are learning, and each moves to protecting only once its window rules are met. The profiles reuse the sensors' existing SPAN sessions, and nothing queries a device.

Items to confirm on a live system:
- That each site sensor's Security control panel shows two-phase switching, with network and process learning set per zone as the register records.
- That the ground segment firewalls log every conduit session with its byte count, which the conversation profile reads.

## Artifacts

| Artifact | Kind |
|---|---|
| [The profile register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-profiles.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_profiles.py), with its test | Real, in this repository |
| [The conversation profile report](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/reports/ot-profiles.yaml), rendered into the detections app | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), passive baseline profiling | Real, in this repository |
| Each site's learning window and the sensors' learned baselines | Notional, would exist in a live system |

## How It Was Verified

- The check confirms Guardian learns both the network and the process with two-phase switching, and that every site and the bench has a profile.
- It confirms a protecting profile spans 28 days, observed every required event at an operating site, and was approved by both teams.
- It confirms the report reads only the active conduits, keeps 28 days, and leaves out hours with an unexplained finding.
- Its test rejects 32 broken setups, among them Dynamic switching, a site protecting before its cycle, and a report missing a conduit.
