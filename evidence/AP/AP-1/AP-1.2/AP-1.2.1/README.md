# AP-1.2.1: Intake Request Submission and Initial Project Registration

**Amended 2028-01-30.** Under CCB-2027-084, intake also takes an add-on installed into a product KESTREL already runs, such as a Splunk add-on or a Confluence app. The request gains an eighth field naming the product the add-on extends, and every filed record answers it. Splunk's twelve vendor add-ons, fielded with it, are listed under its Assets record.

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-26, on the demo clock |
| Story | [AP-1.2](https://github.com/jessestarkey/Kestrel/issues/484) |
| Issue | [#485](https://github.com/jessestarkey/Kestrel/issues/485) |
| Performed by | PMO ISSE |
| Approved by | Configuration Control Board |
| Controls supported | SA-3 (partial) |

## What Was Done

Every new application, service, agent, or COTS product, and every major addition to one, enters through one path, the Application Intake request type in Jira Service Management. The request records what the software is for, the owning team, the product owner, the spoke or host, any payload vendor terms, and the expected delivery date. Naming the owner and the program's accountable team fills the security roles for that project. ASP version 1.3 lists the fields in Section 1, and the request type's definition holds the same list.

The program moved intake from Jira Software to Jira Service Management in SIP version 0.18, for its approval step and request portal. It also keeps intake in the same tool as the SIA records and the asset inventory. GitLab and Artifactory, built in Phase 1 before intake existed, have intake records written after the fact and approved by the PMO ISSE.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Application Intake request type](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.yaml) and [its logic](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.py) | Real, in this repository |
| [ASP version 1.3](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#1-application-intake-and-onboarding), Section 1 | Real, in this repository |
| The backfilled intake records for [GitLab](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/records/gitlab.yaml) and [Artifactory](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/records/artifactory.yaml) | Real, in this repository, standing in for their Jira Service Management requests |
| [Decision CCB-2027-047](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The request type built in Jira Service Management | Notional, would exist in a live system |

## How It Was Verified

- The intake test routes five sample requests, among them a built service, a COTS product, and an agent, and refuses six requests with bad answers. It also proves the check rejects eleven broken settings. Both run in the Validate infrastructure workflow on every change.
- The check confirms the request records the same fields ASP Section 1 lists, in its order, and that every filed record fills each one.
- Jira Service Management Data Center's approval step, which blocks a request when the step has only its approve and decline transitions, and Automation for Jira's inclusion from Data Center 5.0 were read from Atlassian's documentation. The request type has not been built on a live instance.
