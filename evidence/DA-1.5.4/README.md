# DA-1.5.4: Data Security Posture Dashboard

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Data Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since the dashboard presents what other outcomes produce |

## What Was Done

The data security posture dashboard shows classification coverage first, since every other figure depends on it. It then shows DLP decisions by path and action, DLP and data access findings by disposition, and encryption compliance by store from the label-to-encryption scan.

Every role the detections app grants may open it. It names no person and no score, since insider risk scores sit in their own limited view.

Items to confirm on a live system:
- That the panels fill once the encryption scan and the DLP decision log reach Splunk.

## Artifacts

| Artifact | Kind |
|---|---|
| [The data security posture dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/data-security-posture.yaml) | Real, in this repository |
| The dashboard filled with a month of scan results and decisions | Notional |

## How It Was Verified

The DLP check confirms the dashboard reads the DLP decisions, the scan's classification and compliance fields, and only findings of detections that exist. The Splunk view check confirms every lookup and index it reads is defined.
