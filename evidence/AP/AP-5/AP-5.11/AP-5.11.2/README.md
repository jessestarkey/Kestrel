# AP-5.11.2: Evidence Freshness/Staleness Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [AP-5.11](https://github.com/jessestarkey/Kestrel/issues/677) |
| Issue | [#679](https://github.com/jessestarkey/Kestrel/issues/679) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-137](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-7(6) (partial) |

## What Was Done

A nightly [freshness report](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/freshness.py) now flags every artifact and every control whose evidence has passed its window.

- **Pipeline artifacts.** A release's artifacts stay current while that release is the newest for its project, up to one year. The runtime audit's results stay current for two days, since the audit runs every night.
- **Evidence records.** A record stays current for its activity's ConMon period, read from the SADD, plus 14 days of grace. Continuous, event-driven, and one-time records do not age by date alone. Before the first ConMon cycle, a window runs from the ATO decision.
- **Controls.** Every control the Application focus area claims is current, stale, or missing. Missing controls are listed first, since nothing supports them at all.

The report runs after the runtime audit's collection and sends stale and missing controls to the Platform Team's queue. ASP Section 6 states the windows and where the report sends its results.

## Artifacts

| Artifact | Kind |
|---|---|
| [The freshness report](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/freshness.py) and [the windows in the register](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/pipeline.yaml) | Real, in this repository |
| [ASP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#6-runtime-protection-and-vulnerability-disclosure) | Real, in this repository |
| Each night's report and the queue items it opens | Notional, would exist in a live system |

## How It Was Verified

- The register check confirms each periodic window matches its ConMon period and the grace period stays within 30 days.
- The test proves a newer release supersedes an older one, and a year-old release and a three-day-old audit go stale. It also proves no record goes stale before the first cycle, and each control lands in the right state.
- Run against this repository's records with no pipeline listing, the report finds 65 Application focus area controls current and 17 with no evidence yet. No activity under the outcomes claiming those 17 was Done yet.
