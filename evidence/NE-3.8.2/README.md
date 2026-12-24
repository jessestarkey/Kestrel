# NE-3.8.2: Anomaly Detection Rule/Model Tuning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [NE-3.8](https://github.com/jessestarkey/Kestrel/issues/468) |
| Issue | [#470](https://github.com/jessestarkey/Kestrel/issues/470) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-184](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(13) (partial) |

## What Was Done

The tuning decisions are recorded in the profile register and in CMP Section 11. The zones that command aircraft use Guardian's Strict detection approach, which holds each node to its own learned behavior. Site services use Adaptive, which judges deviations across the zone, since its peers change whenever a host joins the site. Every zone keeps the HIGH security profile the sensors already run, the lowest that shows every learned-behavior alert.

The conversation profile sets its own sensitivity. A conversation is compared only once it has 168 hours of history. It alerts when its hourly sessions or bytes sit more than four standard deviations from its mean, with floors of one session and 1,024 bytes. A conversation present in 95 percent of its hours alerts on a silent hour. A mute rule may silence one learned-behavior alert type between two hosts, with a reason, a change record, and a review date. A process alert is never muted in a zone that commands aircraft, and no mute rule is in place.

Items to confirm on a live system:
- That each zone's detection approach in Guardian's zone configuration matches the register.
- The alert volume at each site in its first month of protecting, which Fleet Operations and the Security Team read before keeping or changing the four-sigma setting.

## Artifacts

| Artifact | Kind |
|---|---|
| [The profile register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-profiles.yaml), tuning, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_profiles.py), with its test | Real, in this repository |
| [The baseline detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ot-baseline.yaml) | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), the tuning | Real, in this repository |
| Each sensor's zone configurations and alert tuning rules | Notional, would exist in a live system |

## How It Was Verified

- The check confirms every live zone has a Strict or Adaptive approach, and the security profile is the sensors' own.
- It confirms the rate and silence detections apply the register's sigma, floors, minimum history, and presence share.
- It confirms every mute names a change record and a future review date, and that none mutes a process alert in an aircraft zone.
- Its test rejects a changed sigma, a detection with no history floor, and two broken mutes.
