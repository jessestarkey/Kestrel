# AI-6.1.2: Validation Report Sign-Off and Gate Decision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-6.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(3) (partial) |

## What Was Done

Each certification record now carries the reviewer's gate decision: certify, certify with conditions, or reject. The decision names the report version examined by its digest. It also states the reviewer's independence from the ML Team, the mission teams, the Platform Team, and the Data Team, with its limits rather than a bare assertion.

Conditions limit the candidate's uses and travel into the registration record, which register_model.py copies onto the inventory entry. A rejection states its reasons and returns the candidate to testing, and it never opens a risk acceptance. A report with any fault from the review step cannot be certified.

The certification-record job holds promotion until the record exists and allows it. It runs certification_gate.py's certifiable step, which needs the gate decision, the red team sign-off, and the rollback readiness sign-off. It then writes the certification ID and the conditions into certification.json, which the register-model job reads.

No candidate has entered the gate, so no decision is recorded.

## Artifacts

| Artifact | Kind |
|---|---|
| [The certification register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/certification.yaml), gate decision and record format | Real, in this repository |
| [The certification gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/certification_gate.py), certifiable step | Real, in this repository |
| [The certification template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/certification.gitlab-ci.yml), certification-record job | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), gate decision | Real, in this repository |
| Each candidate's signed decision | Notional, after the first candidate |

## How It Was Verified

- The test passes two notional records dated in 2099 as certified, and confirms the certifiable step carries the conditions through.
- The check fails a certification with no decision, a decision on another report version, and independence asserted without limits. It also fails a decision by someone who is not a certifying reviewer, a conditional certification with no conditions, and a faulted report recorded as certified.
- It fails a rejected candidate recorded as certified, a rejected status with no rejection, and a gate job that skips the gate. A candidate with no record is never promoted.
