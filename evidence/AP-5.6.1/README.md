# AP-5.6.1: Vulnerability Data Aggregation Across Scanning Tools

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-5(6), RA-5(10) |

## What Was Done

A daily findings run reads GitLab's vulnerability report, the VULN and EXPO tickets, and each fielded release's VEX from Dependency-Track. The report holds the SAST, IaC, DAST, API, dependency, and container findings, and the tickets hold Dependency-Track's, ACAS's, and STIG Risk Tracking's. A SARIF log is read directly.

Findings on the same component and weakness merge, keeping every source, and a VEX statement of not affected closes its match. A reachable finding and an underlying one in the same application form an exposure path. Each run is compared with the last, and Splunk receives every finding and a summary.

## Artifacts

| Artifact | Kind |
|---|---|
| [The findings run](https://github.com/jessestarkey/Kestrel/blob/main/infra/findings/aggregate.py) | Real, in this repository |
| [The store reads](https://github.com/jessestarkey/Kestrel/blob/main/infra/findings/collect.py) | Real, in this repository |
| [The findings jobs](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/findings.gitlab-ci.yml) | Real, in this repository |
| [The Splunk source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) | Real, in this repository |
| [The findings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/findings/test_findings.py) and [its fixtures](https://github.com/jessestarkey/Kestrel/blob/main/infra/findings/fixtures) | Real, in this repository |
| The findings reader account in Dependency-Track | Notional |

## How It Was Verified

- The findings test confirms a scanner finding and its ticket merge, a VEX statement closes its match, and dismissed findings stay out.
- It confirms an exposure path forms and then ends when its reachable half is fixed, and the next run marks a fixed finding resolved.
- The Splunk checks confirm the source and its timestamps are registered, and the rendered apps match the YAML.
