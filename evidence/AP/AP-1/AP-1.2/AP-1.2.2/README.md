# AP-1.2.2: Self-Reported Data Sensitivity, Exposure, and Regulatory Scope Questionnaire

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-26, on the demo clock |
| Story | [AP-1.2](https://github.com/jessestarkey/Kestrel/issues/484) |
| Issue | [#486](https://github.com/jessestarkey/Kestrel/issues/486) |
| Performed by | PMO ISSE, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | None. RA-2 and RA-3 stay with Security Categorization and Deployment Risk Threshold Evaluation, since a self-reported answer is neither. |

## What Was Done

The intake form asks thirteen fixed questions, each with fixed options. Ten are the threat modeling methodology's feature checklist items, pinned to the methodology's commit and copied word for word. They cover exposure, boundary crossings, cross domain roles, sensitive data, three on AI, development and delivery, vendor-hosted parts, and administrative access. Three cover what the generic checklist cannot ask, namely KESTREL's data and contractual scope, reach into the fleet, and calls from AI agents.

The answers are self-reported and unverified. The checklist answers carry into the threat model's 01-metadata.yml marked [ANSWER REQUIRED], and the threat model confirms or corrects each one. The other fifteen checklist items, such as OAuth roles and deserialization, wait for the threat model, since a team cannot answer them before design. ASP version 1.3 lists the questions in Section 1.

**Amended 2028-01-02.** Under CCB-2027-072, intake added two questions on the APIs an application exposes and calls, and a field for each exposed API's schema. That makes fifteen questions, eleven from the checklist and four KESTREL's own. The library item gained an internal or service-to-service API option upstream, and the pin moved to its commit. All eleven filed records were backfilled, and ASP version 1.7 lists the questions.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Application Intake request type](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.yaml) and [its logic](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.py) | Real, in this repository |
| [ASP version 1.3](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#1-application-intake-and-onboarding), Section 1 | Real, in this repository |
| The backfilled intake records for [GitLab](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/records/gitlab.yaml) and [Artifactory](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/records/artifactory.yaml) | Real, in this repository, standing in for their Jira Service Management requests |
| [Decision CCB-2027-047](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The intake test routes five sample requests, among them a built service, a COTS product, and an agent, and refuses six requests with bad answers. It also proves the check rejects eleven broken settings. Both run in the Validate infrastructure workflow on every change. The test also confirms every carried answer is marked unconfirmed, and that no KESTREL question is carried.
- The check confirms the questions match ASP Section 1 in its order, and that no option holds a comma, which the answer format cannot carry. Run with the methodology's library file, it confirmed all ten pinned items match the checklist at the pinned commit.
