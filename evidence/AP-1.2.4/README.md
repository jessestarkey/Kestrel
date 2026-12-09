# AP-1.2.4: Routing and Handoff to Downstream Security Work

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-26, on the demo clock |
| Story | [AP-1.2](https://github.com/jessestarkey/Kestrel/issues/484) |
| Issue | [#488](https://github.com/jessestarkey/Kestrel/issues/488) |
| Performed by | PMO ISSE, with the Platform Team for the automation rule |
| Approved by | Configuration Control Board |
| Controls supported | None of its own, since it opens the work that carries the controls |

## What Was Done

On approval, an Automation for Jira rule opens linked items for the downstream work, each assigned to the product owner with the request's answers as input. Every request opens its security impact analysis and registers the application in the asset inventory. Software the team builds also opens Security Requirements Definition and Application Threat Modeling. A COTS product opens Vendor Security Risk Assessment, COTS boundary threat modeling, Secure Application Baselines, and Vulnerability and Patch Management instead.

A vendor-hosted part opens Vendor Security Risk Assessment as well. An answer showing AI use opens AI Use Case Intake and Onboarding. The routing is data in the request type's definition, and the rule follows the same logic the tested module holds. GitLab and Artifactory each route as COTS products.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Application Intake request type](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.yaml) and [its logic](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.py) | Real, in this repository |
| [The intake check](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/test_check.py) | Real, in this repository |
| The backfilled intake records for [GitLab](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/records/gitlab.yaml) and [Artifactory](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/records/artifactory.yaml) | Real, in this repository, standing in for their Jira Service Management requests |
| The automation rule in Jira Service Management, and the linked items it opened | Notional, would exist in a live system |

## How It Was Verified

- The intake test routes five sample requests, among them a built service, a COTS product, and an agent, and refuses six requests with bad answers. It also proves the check rejects eleven broken settings. Both run in the Validate infrastructure workflow on every change. The built service opens no vendor assessment, and the COTS product opens no requirements item.
- The check confirms every request opens the impact analysis and inventory registration, built software opens its threat model, and COTS opens its vendor assessment. It also confirms every routed item is a SABER outcome or activity in the plan.
