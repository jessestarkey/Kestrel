# AI-6.3.1: Red-Team Finding Remediation Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-6.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(5) (partial) |

## What Was Done

At Certification to Field, every finding in the [red team record](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/red-team.yaml) on the candidate's use cases now enters the record's population. The certification gate derives that population itself, including findings inherited from earlier exercises, and fails a record that leaves one out.

A closure counts only when the red team re-ran the original path and a variant on the candidate's own version, and both failed. A finding closed on an earlier version is therefore rechecked against a retrained model. The red team record's retest now carries the version it ran on. A closure that rests on a compensating control must record what the control was measured to block, and a description of the change made closes nothing.

Every High or Critical finding still open or deferred at the gate then goes to the sign-off. Lower findings stay in the population and count toward the release score in AISP Section 7.

The first exercise, RT-2029-01, has not run, so the record holds no findings and nothing has been verified.

## Artifacts

| Artifact | Kind |
|---|---|
| [The certification register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/certification.yaml), red team rules | Real, in this repository |
| [The certification gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/certification_gate.py), red team step | Real, in this repository |
| [The red team record](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/red-team.yaml), retest version | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), red team findings at the gate | Real, in this repository |
| Each candidate's verification against the delivered report | Notional, after RT-2029-01 reports |

## How It Was Verified

- The test adds a notional High finding dated in 2099 and fails a record whose population leaves it out.
- It fails a closure on a description rather than a failed reproduction, a retest on an earlier version, and a compensating closure with no measurement.
- The check holds the closure rule to the red team record's own retest of the original path and a variant, and the blocking severities to AISP Section 7.
