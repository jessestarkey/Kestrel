# AP-4.5.1: Risk Scoring Model Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-4.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | PMO ISSE Jordan Ellery |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-3 (partial), RA-7 (partial) |

## What Was Done

The PMO ISSE turned the ASP's scoring rules into a model file the gate reads. Each scanner's severities are mapped onto one KESTREL scale, so a High means the same thing whatever found it. KICS Critical counts as High, its Info is not scored, and any Unknown severity counts as High.

The model names what blocks a release outright: an open Critical from any scanner, an open High from SAST, dependency, container, or DAST scanning, any secret, and missing or mismatched release evidence. Other findings score 8, 3, or 1 points, doubled for an exposed application. A release scoring 20 or less carries Very Low residual risk.

## Artifacts

| Artifact | Kind |
|---|---|
| [The scoring model](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/release-risk/model.yaml) | Real, in this repository |
| [The ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5, The scoring model | Real, in this repository |
| [The model check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/release-risk/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/release-risk/test_check.py) | Real, in this repository |

## How It Was Verified

- The check fails when the points, the threshold, or the High-blocking scanners differ from the ASP's Section 5.
- It fails on an input missing any of the six GitLab severities, or mapping one off the scale. Its test proves each.
