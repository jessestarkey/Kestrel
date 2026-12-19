# RK-1.3.3: Risk Register Periodic Review and Reporting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RK-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-3 (partial) |

## What Was Done

The ISSM works the register each quarter with every open entry's owner present, re-scoring and closing entries and sending any entry nobody will treat to the Risk Acceptance Process. Decisions the review cannot settle go to Governance Decision/Action Item Tracking. The first review falls by 2029-03-31.

The report shows the population's shape rather than a list. It gives open entries by rating band and age, each owner's load, and every entry above its tolerance tier's carried bands, shown as treated, accepted, or neither. Today three Moderate entries sit above the mission data tier's carried bands: two are treated and one is accepted by the AO. The steering committee sees the report each month, and each quarterly review reports to it and the ISSM.

## Artifacts

| Artifact | Kind |
|---|---|
| [The report writer](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/register_report.py) | Real, in this repository |
| [The Risk Register procedure](https://github.com/jessestarkey/Kestrel/wiki/Risk-Register), with tables written by [register_report.py](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/register_report.py), Section 3 and its report | Real, in this repository |
| Each review's minutes | Notional, held in Confluence |

## How It Was Verified

- `register_report.py --check` confirms the page matches the register.
- The register check fails when the first review is past due, when a quarter passes without a review, when an owner is absent, or when a review does not report to the steering committee and the ISSM. Its test confirms each.
