# DE-1.1.1: Platform-Native Detection Service Enablement and Tuning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial), SI-4(2) (partial) |

## What Was Done

Every platform-native detection service KESTREL uses is now in one register, with the code that turns it on and the severities that become findings. Nine services are listed: six Defender for Cloud plans, Defender for Identity, Entra ID Protection, and Defender for Endpoint.

Defender for Resource Manager is new in the hub and every spoke, so every subscription's control plane is watched. Microsoft's support matrix lists it as generally available in Azure Government. A new detection raises its Medium and High alerts, and Low alerts, which rest on unusual volume alone, stay searchable. Defender for AI Services is built in the spoke root but held off by a variable. Microsoft lists it as generally available in Azure Government, but its documentation does not address the modified abuse monitoring approval.

Coverage is verified rather than assumed. The check reads every landing zone root's variables and fails on any subscription the hub and spoke roots do not reach. A second new detection reads Defender CSPM's recommendations and raises any Defender plan found off in a subscription. Suppression rules are limited to one alert type for named entities, approved after the weekly detection review, and expire within 180 days under CMP Section 11. None is in place yet.

Items to confirm on a live system:
- That Defender for Resource Manager's alert types begin ARM_, and that the plan recommendations' display names match the detection, confirmed by the Security Team against the first records in 2029-01.
- That Defender for AI Services works under the modified abuse monitoring approval, confirmed by the ISSM at the next GV-5.12 annual check, before the variable is set.

## Artifacts

| Artifact | Kind |
|---|---|
| [The native detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/native.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_native.py) and its test | Real, in this repository |
| [Defender for Resource Manager and the held AI plan in the spoke root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/defender.tf), [the hub root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/hub/defender.tf), and their OpenTofu tests | Real, in this repository |
| [The native detection detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/native-detection.yaml) and the defender_plans query in [the platform file](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml) | Real, in this repository |
| [CMP Section 11, platform-native detection tuning](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning) | Real, in this repository |
| [The CSSP's console view of the new plan](delivery-cssp-console.md) | Notional |
| The plans as applied in each subscription | Notional, would exist in a live system |

## How It Was Verified

- The native detection check confirms every plan for every subscription is in both roots, every file a service names holds its text, and every subscription a root deploys into is covered. It also confirms each threshold matches its detections' filters. Its test rejects seventeen broken copies and accepts a sound suppression.
- The spoke tests confirm Defender for Resource Manager is on, Defender for AI Services is off by default, and setting the variable turns it on. The hub test confirms Defender for Resource Manager there.
- The Splunk renderer's check confirms the rendered apps match the YAML.
