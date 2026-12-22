# DE-1.8.3: Risky Sign-In Pattern Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(5) (partial) |

## What Was Done

Entra ID Protection's risk detections now reach Splunk, and a detection raises each sign-in risk event at its rated level. The register lists seven risky patterns and the risk type or detection that raises each.

Multi-factor fatigue is not applicable, since KESTREL signs in with certificates only. A performer laptop that stops reporting as compliant shows as a sign-in refused outside the performer's managed egress. Risk is tuned to the performer and parent organization egress as trusted locations. The performer's device management sends a quarantine notice when it quarantines a laptop for a security reason.

## Artifacts

| Artifact | Kind |
|---|---|
| [The identity threat detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/identity-events.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_identity_detection.py), with its test | Real, in this repository |
| [The identity sign-in detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/identity-signins.yaml) | Real, in this repository |
| [The performer quarantine notice delivery](delivery-performer-quarantine.md) | Notional |
| [AMP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access) | Real, in this repository |

## How It Was Verified

- The check confirms each pattern is raised by a risk type a detection searches, or says why nothing raises it.
- It confirms each trusted location is a party in the adaptive access register.
