# DE-1.8.2: Authentication Activities Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-6 (partial) |

## What Was Done

The register lists seven authentication paths, from certificate sign-in and Kerberos to the paths KESTREL blocks. Each names the class that sees it.

A blocked path is still watched, since an attempt on one is itself a signal. Detections now raise legacy authentication against Entra ID, device code sign-in, and NTLM by a tiered administrator. A password spray against the directory is raised when ten accounts fail from one source within ten minutes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The identity threat detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/identity-events.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_identity_detection.py), with its test | Real, in this repository |
| [The identity sign-in detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/identity-signins.yaml) | Real, in this repository |
| [AMP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access) | Real, in this repository |

## How It Was Verified

- The check confirms every path is seen by a class, and that every blocked path has a detection.
- Its test rejects a blocked path with no detection.
