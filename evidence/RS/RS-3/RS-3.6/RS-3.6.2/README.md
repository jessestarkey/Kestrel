# RS-3.6.2: Post-Incident Heightened Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-31, on the demo clock |
| Story | [RS-3.6](https://github.com/jessestarkey/Kestrel/issues/1273) |
| Issue | [#1275](https://github.com/jessestarkey/Kestrel/issues/1275) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-159](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial), IR-4 (partial) |

## What Was Done

A recovered system now returns to service under a 30-day recovery watch. The PB-RECOVERY-WATCH playbook writes each recovered host and account to the watch with the incident's indicators. It also adds those indicators to Enterprise Security's local threat intelligence, so the threat activity search alerts on them anywhere. Indicators worth keeping go through the existing indicator vetting tool.

Two new detections run on existing sources. The first raises a service, scheduled task, account, or administrator sign-in on a watched host, which would pass unremarked elsewhere. The second raises a watch that passes its end with no stand-down decision, so monitoring never drifts back by default. A confirmed return inside the window reopens the original incident.

The playbook's Splunk identity is entered in the non-person entity inventory with the other SOAR identities.

## Artifacts

| Artifact | Kind |
|---|---|
| [The recovery register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/recovery.yaml), watch section | Real, in this repository |
| [The recovery watch detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/recovery-watch.yaml) | Real, in this repository |
| [The playbook register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/playbooks.yaml), PB-RECOVERY-WATCH | Real, in this repository |
| The kestrel_recovery_watch Splunk role and the playbook in Splunk SOAR | Notional, would exist in a live system |

## How It Was Verified

- The recovery check confirms the watch lasts the 30 days the SIP sets, its playbook and detections exist, and it ends only on a recorded decision.
- The test rejects a shorter watch, a missing detection, and a watch that ends by itself.
- The Splunk render and its checks pass with both detections.
