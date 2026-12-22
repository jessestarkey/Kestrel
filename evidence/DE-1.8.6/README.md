# DE-1.8.6: Cloud Infrastructure Identity Threat Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The register lists seven cloud identity watches, each raised by a detection. Role assignments and federated credentials made by anyone but the landing zone pipeline are raised, as are credentials added to applications, listed access keys, and cross-tenant changes.

A service principal signing in from a new address is raised against 30 days of its history. Defender for Resource Manager, which batch 14 turned on, covers the rest of the control plane.

## Artifacts

| Artifact | Kind |
|---|---|
| [The identity threat detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/identity-events.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_identity_detection.py), with its test | Real, in this repository |
| [The cloud identity detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/identity-cloud.yaml) | Real, in this repository |
| [AMP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access) | Real, in this repository |

## How It Was Verified

- The check confirms every watch has a detection, and that the only identity those rules exempt is the landing zone runner's principal.
- Its test rejects a rule that exempts another identity.
