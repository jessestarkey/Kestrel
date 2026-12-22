# ID-1.8.5: Identity/Access Posture Dashboard

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, for the PMO ISSE |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The Identity and Access Posture dashboard in Splunk shows dormant accounts against the AMP's thresholds, and how fresh the sign-in record is. It also shows the accounts the hygiene job disabled or removed and why, the accounts gaining the most groups, access review completion against each campaign, and duplicate candidates by decision.

Every panel reads data Splunk already collects or a lookup built from the registers, and the dashboard adds no source. It reports and remediates nothing.

## Artifacts

| Artifact | Kind |
|---|---|
| [The dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/identity-posture.yaml) | Real, in this repository |
| [The lookups it reads](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/views.py) | Real, in this repository |
| [The views check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_views.py) | Real, in this repository |

## How It Was Verified

- The views check fails when the dashboard omits the thresholds, the sign-in record, the hygiene actions, entitlement sprawl, access review completion, or reconciliation.
- It fails when a lookup the dashboard reads is not generated or written by a report.
