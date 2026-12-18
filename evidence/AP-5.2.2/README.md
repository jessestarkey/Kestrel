# AP-5.2.2: STIG Risk Trend Reporting and Escalation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-7(3) (partial) |

## What Was Done

A monthly job now rebuilds the STIG finding register and reports the change since the last one to the Security Team and the PMO ISSE. The report gives each category's count, what is new and closed, and the age of what stays open.

The job escalates two conditions to the PMO ISSE and the ISSM: a POA&M milestone that has passed, and a category above its tolerance. The tolerance is none for CAT I and CAT II and ten for CAT III. An escalation fails the job, and Splunk raises it for the Security Team.

Items to confirm on a live system:
- The infrastructure project may read each fielded project's scan job artifacts under its CI/CD job token allowlist, owned by the Security Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The tracking job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/asd-stig.gitlab-ci.yml) and [the trend report](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/stig_tracking.py) | Real, in this repository |
| [The tracking rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/tracking.yaml) | Real, in this repository |
| [The Splunk detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/runtime-audit.yaml) | Real, in this repository |
| The monthly trend reports | Notional, would exist in a live system |

## How It Was Verified

- The tracking test confirms the report counts each category, that a missed milestone and an open CAT II finding are escalated, and that only fielded first-party releases are read.
