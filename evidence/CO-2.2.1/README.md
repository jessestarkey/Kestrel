# CO-2.2.1: Control Assessment Calendar/Cadence Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-2.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM), Marcus Oyelaran |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The ISSM placed every control in the SCTM in one tier. The 368 controls KESTREL implements in whole or in part sit in four yearly tiers by family, and the 49 inherited controls sit in the inherited tier. Three quarterly tiers take a further pass over the key, signing, and datalink controls, the privileged access controls, and the configuration and flaw remediation controls.

Each tier takes its frequency from a row of the Continuous Monitoring Plan, so the calendar chooses no frequency of its own. The SCA assesses every implemented control for the ATO by 2029-05-31. The three-year cycle starts on 2029-07-01, the day after the ATO decision, and its 41 dated cycles run to 2032-06-30. No cycle falls due before the ATO assessment.

## Artifacts

| Artifact | Kind |
|---|---|
| [The assessment calendar](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/assessments.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_assessments.py) and its test | Real, in this repository |
| [The Compliance Program Plan, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Compliance-Program-Plan#2-control-assessment-scheduling-and-assessor-coordination), whose calendar table the check writes | Real, in this repository |
| [The Continuous Monitoring Plan, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Continuous-Monitoring-Plan#2-monitoring-and-assessment-frequencies) | Real, in this repository |

## How It Was Verified

- The check reads the SCTM and fails if an implemented control sits in no yearly tier or in two, or if a quarterly tier names a control KESTREL does not implement.
- It fails if a tier uses a row the Continuous Monitoring Plan lacks or a frequency its row does not give, or if a plan row has no tier.
- It fails if the ATO assessment is due after the decision or the cycle runs longer than three years.
