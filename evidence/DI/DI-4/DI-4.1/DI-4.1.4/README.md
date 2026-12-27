# DI-4.1.4: Configuration Compliance Scanning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-25, on the demo clock |
| Story | [DI-4.1](https://github.com/jessestarkey/Kestrel/issues/1612) |
| Issue | [#1616](https://github.com/jessestarkey/Kestrel/issues/1616) |
| Performed by | The Platform Team |
| Approved by | Configuration Control Board, through CMP version 0.21 and CCB-2027-082 |
| Controls supported | CM-6(1) (partial), AC-19(5) (partial) |

## What Was Done

Configuration Manager evaluates the baseline on every workstation every four hours, and Intune evaluates each device class's policy and reports the state to Entra ID. An enforcement job reads each workstation's last baseline result from its Configuration Manager client every 15 minutes, and counts a workstation it cannot reach as failing.

Each time a workstation fails or recovers, the job writes an event on the domain controller, and a Splunk detection raises it to the Platform Team.

## Artifacts

| Artifact | Kind |
|---|---|
| [The device compliance register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/device-compliance.yaml) | Real, in this repository |
| [The enforcement job](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/enforce-device-compliance.yml) | Real, in this repository |
| [The device compliance detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/device-compliance.yaml) | Real, in this repository |
| The baseline's compliance reports and the first findings | Notional, would exist in a live system |

## How It Was Verified

- The device compliance settings test confirms the four-hour evaluation and the 24-hour reimage threshold against CMP Section 5.
- [The device compliance check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_device_compliance.py) fails if the detections stop searching the enforcement job's events. The client's class and property names, and the detections' field names, are confirmed on the first workstation.
