# NE-1.8.3: Rogue Access Point Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(14) |

## What Was Done

Bastille sensors now watch for wireless emitters at the data center and the alternate site. The wireless register places two sensors in the data center and one at the alternate site in Phase 2, and one in each operating site's site services zone in Phase 3. Five sensors fit the six the license allows.

Their detections reach Splunk through the Bastille Splunk app as a new wireless sensors source. KESTREL authorizes no Wi-Fi or Bluetooth anywhere, so any such emitter the sensors locate is unauthorized. That includes an access point, an ad hoc network, and any beacon naming an SSID, since KESTREL has none to impersonate. The detection raises it to the Security Team with its located position, so they can find and remove it.

Items to confirm on a live system:
- The Bastille app's sourcetypes and field names, which the detection searches.
- Each sensor's coverage of its equipment space, from Bastille's coverage map.

## Artifacts

| Artifact | Kind |
|---|---|
| [The wireless register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/wireless.yaml), sensors block, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_wireless.py) | Real, in this repository |
| [The wireless detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/wireless.yaml) and the wireless sensors source in [the source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) | Real, in this repository |
| The Bastille sensors and server | Notional, would exist in a live system |

## How It Was Verified

- The wireless check confirms a Phase 2 sensor at the data center and the alternate site, one in each site's site services zone by Phase 3, and no more than the license allows.
- It confirms the source is configured and the detection searches the sensors' records.
- Its test rejects a missing sensor, a sensor outside site services, and more sensors than the license.
