# DE-1.6.3: Insider Threat Indicator Correlation and Investigation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [DE-1.6](https://github.com/jessestarkey/Kestrel/issues/1109) |
| Issue | [#1112](https://github.com/jessestarkey/Kestrel/issues/1112) |
| Performed by | Security Team, with the PSO's insider threat program |
| Approved by | Configuration Control Board, [CCB-2027-174](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-12 (partial) |

## What Was Done

A nightly report now joins each person's behavior tier with three other indicator classes over 30 days. The classes are DLP decisions and refused data lake reads from the Data focus area's insider risk scoring, account compromise findings, and badge mismatch findings. A person at the review tier or above with two or more classes becomes a case, and the reviewers receive a mail that names no one.

Each case follows the workflow in the behavior register. The Security Team lead triages it within one business day and refers it through the restricted Insider Threat Referral request, which carries no record content. The PSO convenes the insider threat hub with program counsel, the privacy officer, and the ISSM within five business days. A case the PSO finds to be a security incident returns to the ISSM, who declares it under IRP Section 2.

The PSO's own indicators, such as personnel security reports, never enter KESTREL. The PSO correlates them inside its program, as its delivery records.

## Artifacts

| Artifact | Kind |
|---|---|
| [The behavior register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/behavior.yaml), correlation and investigation | Real, in this repository |
| [The correlation report](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/reports/behavior.yaml) and the cases in [the behavior view](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/behavior-analytics.yaml) | Real, in this repository |
| [The referral intake delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/DE/DE-1/DE-1.6/DE-1.6.3/delivery-pso-referral-intake.md) | Notional, a record of an outside delivery |
| [IRP Section 2](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#2-incident-classification-severity-and-escalation-triggers), insider threat cases | Real, in this repository |
| Each referral request and the records supplied to the hub | Notional, would exist in a live system |

## How It Was Verified

- The check confirms the correlation report reads every class from its record, starts at the review tier, and opens a case at two classes over 30 days.
- It confirms the workflow runs triage, referral, the hub, the decision, and the incident in order, with the PSO, program counsel, and the privacy officer in the hub.
- Its test proves a missing class detection, a hub without the privacy officer, and an incident outside the IRP are each rejected.
