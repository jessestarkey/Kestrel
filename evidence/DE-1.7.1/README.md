# DE-1.7.1: Network Intrusion Detection System (NIDS) Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(11) (partial) |

## What Was Done

The on-premises sensor register now states what the Corelight sensors detect and where their findings go. The four sensors already watch the data center, the IT/OT DMZ, and the alternate site on taps and SPAN sessions. They now run detection-only by rule, so their failure or a false positive never stops traffic.

Suricata runs Corelight Labs' rules and the licensed commercial signature feed, which the fleet manager pulls daily and pushes to every sensor. Zeek raises notices for protocol behavior no signature names. Two new Splunk detections raise each serious signature and each notice, and the CSSP triages them under the anomaly triage workflow. The cloud hub and the ground segment are left to their own layers, which the register names.

Items to confirm on a live system:
- The rule sets each sensor runs, and the commercial feed's name and license, read in the Corelight fleet manager.
- The sourcetypes and field names the Corelight app writes, which the detections search.

## Artifacts

| Artifact | Kind |
|---|---|
| [The sensor register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/sensors.yaml), detection block, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_sensors.py), with its test | Real, in this repository |
| [The network intrusion detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/network-intrusion.yaml) | Real, in this repository |
| The sensors' rule sets in the fleet manager | Notional, would exist in a live system |

## How It Was Verified

- The sensor check now confirms the sensors run detection-only, Suricata names its rule sets and their updates, Zeek names its notices, and the detections search both.
- Its test rejects 16 broken registers, including five new cases for blocking sensors, empty rule sets, and missing detection or triage files.
