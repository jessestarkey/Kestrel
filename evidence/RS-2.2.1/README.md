# RS-2.2.1: Alert-to-Incident Correlation and Deduplication

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-2.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial) |

## What Was Done

Findings that name one entity join one record. The entity keys are the host, user, cloud resource ID, image digest, and source address, inside the first finding's severity window from routing.yaml.

A repeat of one detection on one entity raises the record's count rather than opening a second record. A Defender XDR or Defender for Cloud incident whose entities match an open record joins it, and the record links the platform's incident. Only the incident lead splits a record, and each part keeps its own discovered time.

These rules sit one level above the detection's own suppression, which joins repeats into one finding before any record exists.

## Artifacts

| Artifact | Kind |
|---|---|
| [The automation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/automation.yaml), the grouping block | Real, in this repository |
| [The investigation check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_investigation.py) and its test | Real, in this repository |
| [IRP Section 2](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan), Investigating an incident | Real, in this repository |

## How It Was Verified

- The automation check confirms grouping uses routing.yaml windows for every severity, and the investigation check confirms it names entity keys, the same-signature rule, and the cross-platform merge.
