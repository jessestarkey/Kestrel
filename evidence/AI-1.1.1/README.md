# AI-1.1.1: Intake Request Submission and Initial Use-Case Registration

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-16, on the demo clock |
| Story | [AI-1.1](https://github.com/jessestarkey/Kestrel/issues/691) |
| Issue | [#692](https://github.com/jessestarkey/Kestrel/issues/692) |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | Jordan Ellery, PMO ISSE |
| Controls supported | SA-3 (partial) |

## What Was Done

The application intake request gained an AI section, which every request with an AI answer completes. It names the decision the model supports, the sponsor, the model owner in the ML Team, the data the use case needs, and any action it can take. The request itself records the expected delivery date. AISP Section 1 lists the same fields, and the check fails if the two differ.

The seven use cases in the inventory each went through intake on 2027-12-16, and the PMO ISSE approved each request. Each record names its use case, and the inventory now links each use case to its record. Ingrid Solberg is the model owner for all seven.

## Artifacts

| Artifact | Kind |
|---|---|
| [The application intake request type](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.yaml), with its AI section, and [its logic](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.py) | Real, in this repository. The Jira request type is Notional. |
| [AI/ML Security Plan Section 1](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#1-use-case-intake-and-privacy-requirements), version 0.3 | Real, in this repository |
| [The seven AI intake records](https://github.com/jessestarkey/Kestrel/tree/main/infra/jira/records), one per use case | Real, in this repository. The service desk requests are Notional. |
| [The intake check](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/test_check.py) | Real, in this repository |
| [Decision CCB-2027-060](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The intake check passes on all ten filed records, and runs in the Validate infrastructure workflow on every change. Its test routes sample requests, proposes three AI tiers, judges six AI sections, and rejects sixteen broken settings.
- The check fails if an AI request leaves an AI field empty or names no use case, or if a use case names an intake record that is not filed or submits another use case.
