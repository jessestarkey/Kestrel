# CO-1.3.4: Compliance Posture Dashboard

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [CO-1.3](https://github.com/jessestarkey/Kestrel/issues/1574) |
| Issue | [#1578](https://github.com/jessestarkey/Kestrel/issues/1578) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-2027-167](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-6 (partial) |

## What Was Done

The leadership posture view showed compliance status by surface, but nothing showed each control's status beside the age of the evidence behind it. A compliance posture view now does, rebuilt from the records on every site build rather than assembled before each review. It leads with the controls that have no evidence, then the stale ones, then the rest by evidence age. A control reported satisfied on old evidence is the row an assessor opens first.

The view also shows the open findings by source and severity, from the POA&M and the compliance finding register, and each open POA&M item against its next milestone date. The internal and external audit registers join the findings table once those outcomes are built, rather than being tracked here. The Splunk POA&M lookup now carries each item's source and next milestone, so the leadership view's POA&M panels read the same fields.

## Artifacts

| Artifact | Kind |
|---|---|
| [The compliance posture builder](https://github.com/jessestarkey/Kestrel/blob/main/tools/site/compliance_posture.py), published on the Pages site | Real, in this repository |
| [The POA&M lookup in the Splunk views](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/views.py), with its source and next milestone | Real, in this repository |
| The view as the steering committee reads it each month | Notional |

## How It Was Verified

The builder runs in the site build and reports 355 controls current, none stale, 13 missing, and 7 open POA&M items on the 2028-12-31 clock. The Splunk render check confirms the lookups match their sources, and the views check confirms every lookup a dashboard reads is defined.
