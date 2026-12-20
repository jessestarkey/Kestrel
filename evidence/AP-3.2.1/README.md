# AP-3.2.1: DAST Tool Integration Into CD Pipeline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with each mission team (Priya Raman, ISSO) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11 (partial), SA-11(8) (partial), RA-5 (partial) |

## What Was Done

Every application the edge publishes now has a target in the DAST register, or a stated reason it has none. The register lists the analyst portal, the signals workbench, the LLM analyst assistant, and the service desk, each scanned in its own team's stage from its own team's runner. The partner API is covered by API security testing instead, and the access proxy and Confluence are not crawled, with their reasons recorded.

The shared DAST template pulls GitLab's analyzer through Artifactory and scans every candidate build passively, on a crawl bounded to 15 minutes. Each release tag and a weekly schedule run the full active scan. Sign-out paths are excluded so a scan never ends its own session.

## Artifacts

| Artifact | Kind |
|---|---|
| [The DAST register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/dast.yaml) | Real, in this repository |
| [The DAST template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/dast.gitlab-ci.yml) | Real, in this repository |
| [The scan profile script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/dast_profile.py) | Real, in this repository |
| [The testing check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_app_testing.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_app_testing.py) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5, dynamic scanning | Real, in this repository |
| Each team's DAST jobs and their first reports | Notional |

## How It Was Verified

- The testing check confirms every edge application in the WAF register has a target or a reason, each scanned in its team's stage by its team's runner, with a passive candidate depth and active release and scheduled depths.
- Its test rejects 30 broken copies, among them a target in production, an active scan on every candidate, and DAST pulled from GitLab's own registry.
- The script test confirms a release scan runs active checks, a candidate scan is passive, and sign-out paths are excluded.
