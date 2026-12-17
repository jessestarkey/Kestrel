# CO-4.2.1: PIA Trigger Criteria and Intake Process

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-4.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Privacy officer, with the PMO ISSE, Jordan Ellery, for the intake wiring |
| Approved by | The DoD component privacy office, recorded in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-8 (partial) |

## What Was Done

The privacy officer set seven trigger criteria in Section 1 of the Privacy Impact Assessment. They are written against the collection rather than the system, so a new data element, source, or recipient on a fielded system triggers an assessment as a new system does. Retrieval by person and a change of purpose or retention are triggers of their own.

No criterion relies on a team reporting itself. Application Intake now routes any request that handles personal information to the privacy officer's intake. The AI review already opens Privacy Requirements Definition for a machine learning use case. The Security Impact Analysis intake's privacy element now covers the CCSD, the retention schedule, and the assessment itself, as well as the identity code it already covered. A system that starts processing personal information is tagged in Jira Service Management Assets. The component privacy office's review terms are recorded in the delivery record beside this file.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Privacy Impact Assessment](https://github.com/jessestarkey/Kestrel/wiki/Privacy-Impact-Assessment), Section 1, generated from [`pia.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/pia.yaml) | Real, in this repository |
| [The Application Intake routing](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.yaml) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/test_check.py) | Real, in this repository |
| [The Security Impact Analysis classification](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/sia_classification.yaml) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_sia_intake.py) | Real, in this repository |
| [The assessment check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/test_check.py) | Real, in this repository |
| [The component privacy office delivery record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/CO-4.2.1/delivery-component-privacy-office.md) | Notional, labelled as such |
| The Assets tags on each system that processes personal information | Notional, would exist in a live system |

## How It Was Verified

- The check fails if any of the seven criteria is missing, or if Application Intake stops routing personal information to the intake.
- It fails if an AI use case no longer goes to Privacy Requirements Definition, or if the Security Impact Analysis intake's privacy element misses a path the reassessment names.
- The intake tests route a request answering Personal information to the intake and keep one answering None away from it, and classify a retention schedule change as touching privacy.
