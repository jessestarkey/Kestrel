# AP-5.6.3: Dashboard Access and Stakeholder Reporting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-7 (partial) |

## What Was Done

Only Splunk's administrators and the Security Team's and the CSSP's readers open the dashboard, since a ranked exploitable list is a targeting document. The PMO ISSE, the ISSM, and the government AO's staff read it through the Security Team's reader role.

On the first of each month, the posture report is built from the same runs the dashboard reads. Its portfolio cut gives aging, trend, and counts and names no component. Each team's cut lists its own findings and opens as a confidential issue in its findings project.

## Artifacts

| Artifact | Kind |
|---|---|
| [The posture report](https://github.com/jessestarkey/Kestrel/blob/main/infra/findings/report.py) | Real, in this repository |
| [The dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/vulnerability-posture.yaml) | Real, in this repository |
| [The findings jobs](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/findings.gitlab-ci.yml) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5, access and reporting | Real, in this repository |
| The first monthly report and each team's issue | Notional |

## How It Was Verified

- The findings test confirms the portfolio report counts what the run counts and names no component or weakness, and each team's cut lists only its own findings.
- It confirms the dashboard is limited to named readers and the monthly job delivers each team's cut.
