# AP-1.2.3: Intake Review and Onboarding Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-26, on the demo clock |
| Story | [AP-1.2](https://github.com/jessestarkey/Kestrel/issues/484) |
| Issue | [#487](https://github.com/jessestarkey/Kestrel/issues/487) |
| Performed by | PMO ISSE |
| Approved by | Configuration Control Board |
| Controls supported | SA-3 (partial) |

## What Was Done

The PMO ISSE reviews each request, and sends it back to the team when an answer is missing or implausible. The PMO ISSE then approves or declines it in the workflow's approval step. The step has only its approve and decline transitions, so no one can move a request past it without the PMO ISSE's decision. Approval admits the work into the secure development lifecycle and is not an authorization decision, which stays with the AO.

The PMO ISSE approved the backfilled GitLab and Artifactory records on 2027-11-26. Answers the records could not settle from the built configuration, such as whether GitLab can reach the fleet through the release runner, carry [ANSWER REQUIRED] for their threat models.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Application Intake request type](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.yaml) and [its logic](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.py) | Real, in this repository |
| The backfilled intake records for [GitLab](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/records/gitlab.yaml) and [Artifactory](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/records/artifactory.yaml) | Real, in this repository, standing in for their Jira Service Management requests |
| [ASP version 1.3](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#1-application-intake-and-onboarding), Section 1 | Real, in this repository |
| [Decision CCB-2027-047](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each request's approval history in Jira Service Management | Notional, would exist in a live system |

## How It Was Verified

- The check confirms the approval step sits on a workflow status, has only Approve and Decline, and requires the PMO ISSE alone. Its test rejects a third transition and another approver.
- Jira Service Management Data Center's approval step, which blocks a request when the step has only its approve and decline transitions, and Automation for Jira's inclusion from Data Center 5.0 were read from Atlassian's documentation. The request type has not been built on a live instance.
